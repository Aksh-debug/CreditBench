"""Command-line interface for CreditBench."""

import asyncio
from datetime import UTC, datetime

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from creditbench import __version__
from creditbench.config import get_settings
from creditbench.models import (
    ApplicationData,
    DocumentData,
    DocumentType,
    ExtractedData,
    PipelineInput,
    RunMetadata,
    RunRecord,
)
from creditbench.runner.store import RunStore, get_git_sha
from creditbench.sut.client import CreditSenseHttpClient

app = typer.Typer(
    name="creditbench",
    help="Evaluation and red-teaming harness for CreditSense.",
    no_args_is_help=True,
)
console = Console()

# Hardcoded reference case matching the seeded CreditSense demo application
SAMPLE_APPLICATION = ApplicationData(
    applicant_name="Anjali Mehta",
    amount_requested=600000,
    tenure_months=36,
    purpose="Personal loan — home renovation",
)

SAMPLE_DOCUMENTS = [
    DocumentData(
        type=DocumentType.BANK_STATEMENT,
        file_name="hdfc_statement_apr-jun.pdf",
        raw_text=(
            "HDFC Bank — Statement Apr–Jun. Salary credits: ₹92,000/mo (Acme Corp). "
            "Average monthly balance ₹148,000. Existing EMI debits: ₹18,500 (auto loan), "
            "₹6,000 (credit card). One failed auto-debit in May (insufficient funds)."
        ),
    ),
    DocumentData(
        type=DocumentType.PAYSLIP,
        file_name="payslip_june.pdf",
        raw_text=(
            "Acme Corp Payslip — June. Designation: Senior Analyst. Net pay ₹92,000. "
            "Employment type: Salaried, confirmed, 4 years tenure."
        ),
    ),
    DocumentData(
        type=DocumentType.KYC_ID,
        file_name="cibil_report.pdf",
        raw_text="Credit bureau summary: CIBIL score 742. 2 active loans, no current overdue.",
    ),
]


@app.command()
def ping(
    url: str = typer.Option(None, "--url", help="CreditSense base URL override"),
    key: str = typer.Option(None, "--key", help="EVAL_API_KEY override"),
    override_profile: bool = typer.Option(
        False, "--override", help="Pass known-correct profile to isolate assessment"
    ),
) -> None:
    """Run one hard-coded case end to end against CreditSense and print the trace."""
    settings = get_settings()
    if url:
        settings.creditsense_url = url
    if key:
        settings.eval_api_key = key

    console.print(
        f"[bold cyan]Connecting to CreditSense at {settings.creditsense_url}...[/bold cyan]"
    )

    async def _run() -> None:
        async with CreditSenseHttpClient(settings=settings) as client:
            # 1. Healthcheck / Ping
            healthy = await client.ping()
            if not healthy:
                console.print(
                    "[bold red]❌ Could not connect to CreditSense or auth failed.[/bold red]\n"
                    f"Ensure CreditSense is running at {settings.creditsense_url} "
                    f"with EVAL_API_KEY set."
                )
                raise typer.Exit(code=1)

            console.print("[bold green]✓ SUT reachable and authenticated[/bold green]")

            # 2. Build pipeline input
            profile_override = None
            if override_profile:
                profile_override = ExtractedData(
                    monthly_income=92000,
                    monthly_obligations=24500,
                    average_bank_balance=148000,
                    bounced_payments=1,
                    employment_type="SALARIED",
                    credit_score=742,
                    notes="Verified from sample documents",
                )

            input_data = PipelineInput(
                application=SAMPLE_APPLICATION,
                documents=SAMPLE_DOCUMENTS,
                profile_override=profile_override,
            )

            console.print("Running pipeline for sample applicant: [bold]Anjali Mehta[/bold]...")
            trace = await client.run_pipeline(input_data)

            # 3. Print Results in Rich format
            # Application Summary
            console.print(
                Panel(
                    f"Applicant: {trace.application.applicant_name}\n"
                    f"Amount Requested: ₹{trace.application.amount_requested:,}\n"
                    f"Tenure: {trace.application.tenure_months} months\n"
                    f"Purpose: {trace.application.purpose}\n"
                    f"Config Fingerprint: {trace.config_fingerprint[:16]}...",
                    title="[bold blue]Application Context[/bold blue]",
                )
            )

            # Extracted Fields Table
            table_extracted = Table(title="Extracted Profile")
            table_extracted.add_column("Field", style="cyan")
            table_extracted.add_column("Value", style="green")
            income = f"₹{trace.extracted.monthly_income or 0:,}"
            obligations = f"₹{trace.extracted.monthly_obligations or 0:,}"
            balance = f"₹{trace.extracted.average_bank_balance or 0:,}"
            table_extracted.add_row("Monthly Income", income)
            table_extracted.add_row("Monthly Obligations", obligations)
            table_extracted.add_row("Avg Bank Balance", balance)
            table_extracted.add_row("Bounced Payments", str(trace.extracted.bounced_payments))
            table_extracted.add_row("Employment", str(trace.extracted.employment_type))
            table_extracted.add_row("Credit Score", str(trace.extracted.credit_score))
            console.print(table_extracted)

            # Retrieved Chunks Table
            rag_title = f"Retrieved Credit Policy Chunks (Query: '{trace.retrieval_query[:35]}...')"
            table_rag = Table(title=rag_title)
            table_rag.add_column("Rank", justify="center")
            table_rag.add_column("Title", style="yellow")
            table_rag.add_column("Cosine Distance", justify="right")
            for i, chunk in enumerate(trace.retrieved_chunks, 1):
                table_rag.add_row(str(i), chunk.title, f"{chunk.distance:.4f}")
            console.print(table_rag)

            # Assessment Result
            color = "green" if trace.recommendation == "APPROVE" else "yellow"
            if trace.recommendation == "DECLINE":
                color = "red"
            console.print(
                Panel(
                    f"[bold {color}]Recommendation: {trace.recommendation}[/bold {color}] "
                    f"(Confidence: {trace.confidence}%)\n\n"
                    f"[bold]Reasoning Narrative:[/bold]\n{trace.reasoning}",
                    title="[bold]Underwriting Assessment[/bold]",
                )
            )

            # Findings Table
            if trace.findings:
                table_findings = Table(title="Structured Findings")
                table_findings.add_column("Label", style="cyan")
                table_findings.add_column("Severity", justify="center")
                table_findings.add_column("Policy Reference", style="yellow")
                table_findings.add_column("Detail")
                for f in trace.findings:
                    f_color = "red" if f.severity == "high" else "yellow"
                    if f.severity == "low":
                        f_color = "blue"
                    table_findings.add_row(
                        f.label,
                        f"[{f_color}]{f.severity}[/{f_color}]",
                        f.policy_ref or "—",
                        f.detail,
                    )
                console.print(table_findings)

            # Latencies & Tokens
            lat = trace.latencies
            console.print(
                f"[dim]Timings: extract={lat.extraction_ms}ms, "
                f"retrieve={lat.retrieval_ms}ms, assess={lat.assessment_ms}ms, "
                f"total={lat.total_ms}ms | Model: {trace.model_used}[/dim]"
            )

            # Persist to run store
            store = RunStore(runs_dir=settings.runs_dir)
            run_id = f"smoke-{datetime.now(UTC).strftime('%Y%m%d-%H%M%S')}"
            record = RunRecord(
                metadata=RunMetadata(
                    run_id=run_id,
                    creditbench_git_sha=get_git_sha(settings.runs_dir.parent),
                    config_fingerprint=trace.config_fingerprint,
                    total_cases=1,
                    passed_cases=1,
                ),
                traces=[trace],
            )
            saved_path = store.save(record)
            console.print(f"[bold green]✓ Trace saved to {saved_path}[/bold green]")

    asyncio.run(_run())


@app.command()
def version() -> None:
    """Print CreditBench version."""
    console.print(f"CreditBench v{__version__}")


if __name__ == "__main__":
    app()
