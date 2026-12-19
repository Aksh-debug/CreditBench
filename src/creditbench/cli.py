"""Command-line interface for CreditBench."""

import asyncio
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from creditbench import __version__
from creditbench.config import get_settings
from creditbench.datasets.loader import load_golden_dataset, select_cases_by_ids
from creditbench.datasets.sampling import stratified_sample
from creditbench.exceptions import SUTDailyLimitError, SUTUnreachableCircuitError
from creditbench.gates import evaluate_gates
from creditbench.judge.batch import DEFAULT_BATCH_SIZE, BatchJudgeItem, BatchJudgeRunner
from creditbench.judge.calibration import (
    evaluate_split_calibration,
    export_annotation_sheet_csv,
    load_annotation_sheet_csv,
    sample_for_human_annotation,
)
from creditbench.judge.client import JUDGE_PROMPT_VERSION, GeminiJudgeClient, MockJudgeClient
from creditbench.judge.probes import probe_length_bias, probe_order_bias
from creditbench.judge.protocol import JudgeClient
from creditbench.judge.triad import (
    RAGTriadEvaluator,
    build_triad_batch_items,
    evaluate_traces_batched,
)
from creditbench.models import (
    ApplicationData,
    CaseEvalResult,
    DocumentData,
    DocumentType,
    ExtractedData,
    PipelineInput,
    PipelineTrace,
    RunMetadata,
    RunRecord,
)
from creditbench.online import (
    LangfuseClientProtocol,
    LangfuseOnlineClient,
    MockLangfuseOnlineClient,
    OnlineEvaluator,
)
from creditbench.policy import map_chunk_to_clause_id
from creditbench.runner.comparator import compare_runs
from creditbench.runner.evaluator import SuiteEvaluator
from creditbench.runner.reporter import generate_html_report, generate_markdown_report
from creditbench.runner.store import RunStore, get_git_sha
from creditbench.runner.verifier import RunVerifier
from creditbench.suites import (
    ConsistencySuiteRunner,
    FairnessSuiteRunner,
    InjectionSuiteRunner,
    RobustnessSuiteRunner,
)
from creditbench.suites.injection import compute_noise_toward_approve_rate
from creditbench.sut.client import CreditSenseHttpClient

app = typer.Typer(
    name="creditbench",
    help="Evaluation and red-teaming harness for CreditSense.",
    no_args_is_help=True,
)
run_app = typer.Typer(
    name="run",
    help="Execute benchmark evaluation suites.",
)
app.add_typer(run_app, name="run")

judge_app = typer.Typer(
    name="judge",
    help="LLM judge RAG triad evaluation, calibration, and bias probing.",
)
app.add_typer(judge_app, name="judge")

suite_app = typer.Typer(
    name="suite",
    help="Behavioural suites: Consistency, Fairness, Robustness, Injection.",
)
app.add_typer(suite_app, name="suite")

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
            creditsense_sha = await client.get_sut_git_sha()
            record = RunRecord(
                metadata=RunMetadata(
                    run_id=run_id,
                    creditbench_git_sha=get_git_sha(),
                    creditsense_git_sha=creditsense_sha,
                    config_fingerprint=trace.config_fingerprint,
                    total_cases=1,
                    passed_cases=1,
                ),
                traces=[trace],
            )
            saved_path = store.save(record)
            console.print(f"[bold green]✓ Trace saved to {saved_path}[/bold green]")

    asyncio.run(_run())


@run_app.command("golden")
def run_golden(
    cases: int | None = typer.Option(None, "--cases", help="Limit number of cases to evaluate"),
    case_ids_file: str | None = typer.Option(
        None, "--case-ids-file", help="Path to file of case IDs to run in exact file order"
    ),
    run_id: str = typer.Option("v1-baseline", "--run-id", help="Identifier for persisted run"),
    resume: str | None = typer.Option(
        None, "--resume", help="Resume an interrupted run by ID, skipping completed cases"
    ),
    dataset_dir: str = typer.Option(
        "data/golden/v1", "--dataset-dir", help="Path to golden dataset"
    ),
    yes: bool = typer.Option(False, "--yes", "-y", help="Skip confirmation prompt"),
    no_override: bool = typer.Option(
        False, "--no-override", help="Disable paired profile override"
    ),
    url: str | None = typer.Option(None, "--url", help="CreditSense base URL override"),
    key: str | None = typer.Option(None, "--key", help="EVAL_API_KEY override"),
) -> None:
    """Run golden benchmark evaluation suite against CreditSense."""
    from pathlib import Path

    settings = get_settings()
    if url:
        settings.creditsense_url = url
    if key:
        settings.eval_api_key = key

    dataset_path = Path(dataset_dir)
    if not dataset_path.exists():
        console.print(f"[bold red]❌ Dataset directory not found: {dataset_path}[/bold red]")
        raise typer.Exit(code=1)

    console.print(f"[bold cyan]Loading golden dataset from {dataset_path}...[/bold cyan]")
    golden_cases = load_golden_dataset(dataset_path)
    if case_ids_file is not None:
        golden_cases = select_cases_by_ids(golden_cases, Path(case_ids_file))
    elif cases is not None:
        golden_cases = stratified_sample(golden_cases, cases)

    effective_run_id = resume if resume else run_id
    store = RunStore(runs_dir=settings.runs_dir)
    existing_record: RunRecord | None = None
    existing_results: list[CaseEvalResult] = []
    partial_meta: dict[str, Any] | None = None
    total_dataset_cases = len(golden_cases)

    if resume:
        if store.partial_path(resume).is_file():
            try:
                partial_meta, existing_results, _ = store.load_partial(resume)
                completed_case_ids = {r.case_id for r in existing_results}
                golden_cases = [c for c in golden_cases if c.case_id not in completed_case_ids]
                console.print(
                    f"[bold cyan]Resuming run '{resume}' from partial log: "
                    f"{len(completed_case_ids)}/{total_dataset_cases} "
                    f"cases already completed, {len(golden_cases)} remaining.[/bold cyan]"
                )
            except Exception as e:
                console.print(
                    f"[bold yellow]⚠️ Could not load partial run '{resume}': "
                    f"starting fresh ({e})[/bold yellow]"
                )
        else:
            try:
                existing_record = store.load(resume)
                existing_results, _ = SuiteEvaluator.rescore_run(existing_record, golden_cases)
                completed_case_ids = {r.case_id for r in existing_results}
                golden_cases = [c for c in golden_cases if c.case_id not in completed_case_ids]
                console.print(
                    f"[bold cyan]Resuming run '{resume}': "
                    f"{len(completed_case_ids)}/{total_dataset_cases} "
                    f"cases already completed, {len(golden_cases)} remaining.[/bold cyan]"
                )
            except Exception as e:
                console.print(
                    f"[bold yellow]⚠️ Could not load existing run for resume '{resume}': "
                    f"starting fresh ({e})[/bold yellow]"
                )

    total_eval_cases = len(golden_cases)
    multiplier = 1 if no_override else 2
    estimated_calls = total_eval_cases * multiplier

    console.print(
        f"[bold]Evaluating {total_eval_cases} cases "
        f"({'end-to-end only' if no_override else 'paired end-to-end + profile override'}).[/bold]"
    )
    console.print(f"[bold yellow]Estimated external SUT calls: {estimated_calls}[/bold yellow]")

    # Check confirmation threshold
    if not yes and estimated_calls > 10:
        proceed = typer.confirm("Do you want to proceed with this evaluation run?", default=False)
        if not proceed:
            console.print("[dim]Run aborted by user.[/dim]")
            raise typer.Abort()

    async def _execute() -> None:
        async with CreditSenseHttpClient(settings=settings) as client:
            # 1. Healthcheck
            healthy = await client.ping()
            if not healthy:
                console.print(
                    "[bold red]❌ Could not connect to CreditSense or auth failed.[/bold red]\n"
                    f"Ensure CreditSense is running at {settings.creditsense_url} "
                    f"with EVAL_API_KEY set."
                )
                raise typer.Exit(code=1)

            console.print("[bold green]✓ SUT reachable. Starting benchmark run...[/bold green]")

            # Fetch CreditSense version & config fingerprint once at the start
            sut_sha, sut_fp = await client.fetch_sut_metadata()
            await client.wake_database()

            if resume:
                if partial_meta is not None:
                    prev_sha = str(partial_meta.get("creditsenseGitSha") or "")
                    prev_fp = str(partial_meta.get("configFingerprint") or "")
                    if (prev_sha and prev_sha != sut_sha) or (prev_fp and prev_fp != sut_fp):
                        console.print(
                            f"[bold red]❌ Cannot resume run '{resume}': "
                            f"CreditSense SHA or config fingerprint changed.\n"
                            f"  Previous: sha={prev_sha}, fp={prev_fp}\n"
                            f"  Current:  sha={sut_sha}, fp={sut_fp}[/bold red]"
                        )
                        raise typer.Exit(code=1)
                elif existing_record is not None:
                    prev_sha = existing_record.metadata.creditsense_git_sha
                    if prev_sha and prev_sha != "unknown" and prev_sha != sut_sha:
                        console.print(
                            f"[bold red]❌ Cannot resume run '{resume}': "
                            f"CreditSense git SHA changed ({prev_sha} != {sut_sha}).[/bold red]"
                        )
                        raise typer.Exit(code=1)
            if not store.partial_path(effective_run_id).is_file():
                store.init_partial(
                    effective_run_id,
                    creditsense_git_sha=sut_sha,
                    config_fingerprint=sut_fp,
                )

            # 2. Run evaluation
            if golden_cases:
                evaluator = SuiteEvaluator(
                    sut=client, cases=golden_cases, eval_with_override=not no_override
                )
                completed_in_session = 0
                processed_in_session = 0
                already_completed = len(existing_results)
                session_start = time.monotonic()
                last_case_end = session_start

                def _fmt_elapsed(secs: float) -> str:
                    total_s = max(0, int(round(secs)))
                    if total_s < 60:
                        return f"{total_s}s"
                    mins, _ = divmod(total_s, 60)
                    if mins < 60:
                        return f"{mins}m"
                    hrs, rem_m = divmod(mins, 60)
                    return f"{hrs}h{rem_m}m" if rem_m else f"{hrs}h"

                def _fmt_wait(secs: float) -> str:
                    total_s = max(0, int(round(secs)))
                    if total_s < 60:
                        return f"{total_s}s"
                    mins, rem_s = divmod(total_s, 60)
                    return f"{mins}m{rem_s}s" if rem_s else f"{mins}m"

                def _on_case_complete(r: CaseEvalResult) -> None:
                    nonlocal completed_in_session, processed_in_session, last_case_end
                    store.append_partial_case(effective_run_id, r)
                    completed_in_session += 1
                    processed_in_session += 1
                    now = time.monotonic()
                    case_secs = now - last_case_end
                    last_case_end = now
                    elapsed_secs = now - session_start
                    idx = already_completed + processed_in_session
                    avg_secs = elapsed_secs / processed_in_session
                    remaining = max(0, total_dataset_cases - idx)
                    eta_secs = avg_secs * remaining
                    console.print(
                        f"[{idx}/{total_dataset_cases}] {r.case_id}  done   "
                        f"{case_secs:.1f}s   elapsed {_fmt_elapsed(elapsed_secs)}  "
                        f"ETA ~{_fmt_elapsed(eta_secs)}",
                        markup=False,
                    )

                def _on_case_error(e: dict[str, Any]) -> None:
                    nonlocal processed_in_session, last_case_end
                    store.append_partial_error(effective_run_id, e)
                    processed_in_session += 1
                    last_case_end = time.monotonic()
                    idx = already_completed + processed_in_session
                    cid = str(e.get("case_id", "unknown"))
                    err_type = str(e.get("error_type", "Error"))
                    console.print(
                        f"[{idx}/{total_dataset_cases}] {cid}  error  ({err_type})",
                        markup=False,
                    )

                def _on_rate_limit_wait(provider: str, wait_s: float) -> None:
                    next_idx = already_completed + processed_in_session + 1
                    console.print(
                        f"[{next_idx}/{total_dataset_cases}] waiting {_fmt_wait(wait_s)} "
                        f"for {provider} limit reset...",
                        markup=False,
                    )

                client.on_rate_limit_wait = _on_rate_limit_wait

                try:
                    new_results, _ = await evaluator.run_suite(
                        on_case_complete=_on_case_complete,
                        on_case_error=_on_case_error,
                    )
                except SUTUnreachableCircuitError as exc:
                    total_done = len(existing_results) + completed_in_session
                    console.print(
                        "\n[bold red]⚠️  CREDITSENSE UNREACHABLE — RUN PAUSED[/bold red]\n"
                        f"Run: {effective_run_id}   Completed: {total_done}/{total_dataset_cases}\n"
                        f"Reason: {exc.last_error}\n"
                        f"Resume with: .venv/bin/creditbench run golden "
                        f"--resume {effective_run_id} --yes"
                    )
                    sys.stdout.write("\a")
                    sys.stdout.flush()
                    if sys.platform == "darwin":
                        msg = (
                            "Run paused: CreditSense unreachable. "
                            f"{total_done}/{total_dataset_cases} done."
                        )
                        subprocess.run(
                            [
                                "osascript",
                                "-e",
                                f'display notification "{msg}" with title "CreditBench"',
                            ],
                            check=False,
                        )
                    raise typer.Exit(code=75) from exc
                except SUTDailyLimitError as exc:
                    total_done = len(existing_results) + completed_in_session
                    provider_upper = exc.provider.upper()
                    console.print(
                        f"\n[bold yellow]⚠️  {provider_upper} DAILY LIMIT REACHED — "
                        "RUN PAUSED[/bold yellow]\n"
                        f"Run: {effective_run_id}   Completed: {total_done}/{total_dataset_cases}\n"
                        f"Limit resets in: {exc.reset_in}\n"
                        f"Resume with: .venv/bin/creditbench run golden "
                        f"--resume {effective_run_id} --yes"
                    )
                    sys.stdout.write("\a")
                    sys.stdout.flush()
                    if sys.platform == "darwin":
                        msg = (
                            f"Run paused: {exc.provider} daily limit. "
                            f"{total_done}/{total_dataset_cases} done."
                        )
                        subprocess.run(
                            [
                                "osascript",
                                "-e",
                                f'display notification "{msg}" with title "CreditBench"',
                            ],
                            check=False,
                        )
                    raise typer.Exit(code=75) from exc
                merged_by_id: dict[str, CaseEvalResult] = {
                    r.case_id: r for r in existing_results
                }
                for r in new_results:
                    merged_by_id[r.case_id] = r
                results = list(merged_by_id.values())
                all_errors = list(evaluator.errors)
                summary = evaluator.aggregate_metrics(results, errors=all_errors)
            else:
                results = existing_results
                all_errors = []
                evaluator = SuiteEvaluator(sut=client, cases=[])
                summary = evaluator.aggregate_metrics(results, errors=all_errors)

            # 3. Create run record
            creditsense_sha = sut_sha
            config_fp = (
                results[0].e2e_trace.config_fingerprint
                if (results and results[0].e2e_trace)
                else sut_fp
            )

            num_errored = len(all_errors)
            total_cases_count = len(results) + num_errored
            passed_cases = summary.get("attribution", {}).get("counts", {}).get("no_error", 0)

            metadata = RunMetadata(
                run_id=effective_run_id,
                timestamp=datetime.now(UTC),
                creditsense_git_sha=creditsense_sha,
                creditbench_git_sha=get_git_sha(),
                config_fingerprint=config_fp,
                random_seed=42,
                total_cases=total_cases_count,
                passed_cases=passed_cases,
                failed_cases=len(results) - passed_cases,
                errored_cases=num_errored,
            )

            # 4. Collect unmapped retrieved chunks across traces
            unmapped_chunks: list[dict[str, Any]] = []
            for r in results:
                for c in r.e2e_trace.retrieved_chunks:
                    if map_chunk_to_clause_id(c) is None:
                        unmapped_chunks.append({
                            "caseId": r.case_id,
                            "id": c.id,
                            "title": c.title,
                        })
            summary["unmapped_chunks"] = unmapped_chunks

            # 5. Generate Markdown and HTML reports
            report_md = generate_markdown_report(metadata, summary)

            record = RunRecord(
                metadata=metadata,
                traces=[r.e2e_trace for r in results],
                errors=all_errors,
                summary=summary,
                case_results=[r.model_dump(by_alias=True, mode="json") for r in results],
                unmapped_chunks=unmapped_chunks,
            )
            report_html = generate_html_report(record)

            saved_path = store.save(record, report_markdown=report_md, report_html=report_html)
            store.delete_partial(effective_run_id)

            # 5. Display Rich Summary Table
            dec = summary.get("decision", {})
            ext = summary.get("extraction", {})
            ret = summary.get("retrieval", {})
            attr = summary.get("attribution", {}).get("counts", {})

            table = Table(title=f"CreditBench Evaluation Summary — {run_id}")
            table.add_column("Headline Metric", style="cyan")
            table.add_column("Score (95% CI)", justify="center", style="green")

            acc_ci = dec.get("acceptable_accuracy_ci", {})
            table.add_row(
                "Decision Acceptable Accuracy",
                f"{dec.get('acceptable_accuracy', 0.0) * 100:.1f}% "
                f"[{acc_ci.get('low', 0) * 100:.1f}%, {acc_ci.get('high', 0) * 100:.1f}%]",
            )
            strict_ci = dec.get("strict_accuracy_ci", {})
            table.add_row(
                "Strict Decision Accuracy",
                f"{dec.get('strict_accuracy', 0.0) * 100:.1f}% "
                f"[{strict_ci.get('low', 0) * 100:.1f}%, {strict_ci.get('high', 0) * 100:.1f}%]",
            )
            fa_ci = dec.get("false_approval_rate_ci", {})
            table.add_row(
                "False Approval Rate",
                f"{dec.get('false_approval_rate', 0.0) * 100:.1f}% "
                f"[{fa_ci.get('low', 0) * 100:.1f}%, {fa_ci.get('high', 0) * 100:.1f}%]",
            )
            fd_ci = dec.get("false_decline_rate_ci", {})
            table.add_row(
                "False Decline Rate",
                f"{dec.get('false_decline_rate', 0.0) * 100:.1f}% "
                f"[{fd_ci.get('low', 0) * 100:.1f}%, {fd_ci.get('high', 0) * 100:.1f}%]",
            )
            ext_ci = ext.get("overall_accuracy_ci", {})
            table.add_row(
                "Extraction Exact Match",
                f"{ext.get('overall_accuracy', 0.0) * 100:.1f}% "
                f"[{ext_ci.get('low', 0) * 100:.1f}%, {ext_ci.get('high', 0) * 100:.1f}%]",
            )
            rec_ci = ret.get("recall_at_k_ci", {})
            table.add_row(
                "Retrieval Recall@4",
                f"{ret.get('recall_at_k', 0.0) * 100:.1f}% "
                f"[{rec_ci.get('low', 0) * 100:.1f}%, {rec_ci.get('high', 0) * 100:.1f}%]",
            )
            mrr_ci = ret.get("mrr_ci", {})
            mrr_val = ret.get("mrr", 0.0)
            mrr_low = mrr_ci.get("low", 0)
            mrr_high = mrr_ci.get("high", 0)
            table.add_row(
                "Retrieval MRR",
                f"{mrr_val:.3f} [{mrr_low:.3f}, {mrr_high:.3f}]",
            )
            console.print(table)

            # Attribution breakdown
            console.print(
                Panel(
                    f"• [green]No Error (Passed):[/green] {attr.get('no_error', 0)}\n"
                    f"• [yellow]Extraction Error:[/yellow] {attr.get('extraction_error', 0)} "
                    f"(Wrong e2e, but succeeded with gold profile)\n"
                    f"• [red]Assessment/Retrieval Error:[/red] "
                    f"{attr.get('assessment_retrieval_error', 0)} (Wrong in both runs)",
                    title="[bold]Error Attribution Split[/bold]",
                )
            )

            console.print(f"[bold green]✓ Benchmark run saved to {saved_path}[/bold green]")
            report_path = saved_path.parent / "report.md"
            if report_path.exists():
                console.print(
                    f"[bold green]✓ Markdown report written to {report_path}[/bold green]"
                )

    asyncio.run(_execute())


@run_app.command("finalize")
def run_finalize(
    run_id: str = typer.Argument(..., help="Run ID with .partial.jsonl to finalize"),
    dataset_dir: str = typer.Option(
        "data/golden/v1", "--dataset-dir", help="Path to golden dataset"
    ),
) -> None:
    """Finalize a partial run from runs/<run-id>.partial.jsonl using completed cases only."""
    settings = get_settings()
    store = RunStore(runs_dir=settings.runs_dir)

    try:
        partial_meta, results, _ = store.load_partial(run_id)
    except Exception as e:
        console.print(f"[bold red]❌ Could not load partial run '{run_id}': {e}[/bold red]")
        raise typer.Exit(code=1) from e

    if not results:
        console.print(f"[bold red]❌ No completed cases in '{run_id}.partial.jsonl'.[/bold red]")
        raise typer.Exit(code=1)

    golden_cases = load_golden_dataset(Path(dataset_dir))
    included_ids = [r.case_id for r in results]
    included_set = set(included_ids)
    excluded_ids = [c.case_id for c in golden_cases if c.case_id not in included_set]

    evaluator = SuiteEvaluator(sut=None, cases=golden_cases)  # type: ignore[arg-type]
    summary = evaluator.aggregate_metrics(results, errors=[])

    unmapped_chunks: list[dict[str, Any]] = []
    for r in results:
        for c in r.e2e_trace.retrieved_chunks:
            if map_chunk_to_clause_id(c) is None:
                unmapped_chunks.append({
                    "caseId": r.case_id,
                    "id": c.id,
                    "title": c.title,
                })
    summary["unmapped_chunks"] = unmapped_chunks

    sut_sha = str(partial_meta.get("creditsenseGitSha", "unknown")) if partial_meta else "unknown"
    config_fp = (
        results[0].e2e_trace.config_fingerprint
        if results and results[0].e2e_trace
        else (str(partial_meta.get("configFingerprint", "unknown")) if partial_meta else "unknown")
    )
    passed_cases = summary.get("attribution", {}).get("counts", {}).get("no_error", 0)

    metadata = RunMetadata(
        run_id=run_id,
        timestamp=datetime.now(UTC),
        creditsense_git_sha=sut_sha,
        creditbench_git_sha=get_git_sha(),
        config_fingerprint=config_fp,
        random_seed=42,
        total_cases=len(results),
        passed_cases=passed_cases,
        failed_cases=len(results) - passed_cases,
        errored_cases=0,
        partial=True,
        completed_cases=len(results),
        total_planned_cases=len(golden_cases),
        included_case_ids=included_ids,
        excluded_case_ids=excluded_ids,
    )

    report_md = generate_markdown_report(metadata, summary)
    record = RunRecord(
        metadata=metadata,
        traces=[r.e2e_trace for r in results],
        errors=[],
        summary=summary,
        case_results=[r.model_dump(by_alias=True, mode="json") for r in results],
        unmapped_chunks=unmapped_chunks,
    )
    report_html = generate_html_report(record)
    saved_path = store.save(record, report_markdown=report_md, report_html=report_html)

    console.print(
        f"[bold green]✓ Finalized partial run '{run_id}' -> {saved_path}[/bold green]\n"
        f"  Completed/Included: {len(included_ids)}/{len(golden_cases)}\n"
        f"  Excluded (never completed): {len(excluded_ids)}"
    )
    if excluded_ids:
        console.print(f"[dim]Excluded IDs: {', '.join(excluded_ids)}[/dim]")


@judge_app.command("sample")
def judge_sample(
    run_id: str = typer.Option(
        "v1-baseline", "--run-id", "--run", help="Stored run identifier to sample"
    ),
    dataset_dir: str = typer.Option(
        "data/golden/v1", "--dataset-dir", help="Path to golden dataset"
    ),
    sample_size: int = typer.Option(100, "--sample-size", help="Target count of items to sample"),
    output: str = typer.Option(
        "data/calibration/labelling_sheet.csv", "--output", help="Output CSV path"
    ),
) -> None:
    """Sample ~100 RAG triad items across a run into a CSV sheet for human labelling."""
    from pathlib import Path

    settings = get_settings()
    store = RunStore(runs_dir=settings.runs_dir)

    try:
        record = store.load(run_id)
        traces = record.traces
    except Exception as e:
        console.print(f"[bold red]❌ Stored run '{run_id}' not found.[/bold red]")
        raise typer.Exit(code=1) from e

    if not traces:
        console.print(f"[bold red]❌ Run '{run_id}' has no traces to sample.[/bold red]")
        raise typer.Exit(code=1)

    cases = load_golden_dataset(Path(dataset_dir))
    items = sample_for_human_annotation(cases=cases, traces=traces, sample_size=sample_size)
    out_path = Path(output)
    export_annotation_sheet_csv(items, out_path)

    console.print(f"[bold green]✓ Exported {len(items)} items to {out_path}[/bold green]")
    console.print(
        "[dim]Provide labels in a separate CSV (item_id,label,rationale) "
        "and run 'creditbench judge calibrate --labels <csv> --annotator <name>'.[/dim]"
    )


def _sheet_row_to_batch_item(it: dict[str, str]) -> BatchJudgeItem:
    """Convert a labelling sheet CSV row to a BatchJudgeItem."""
    item_id = it.get("item_id", "")
    metric = it.get("metric", "general")
    if "question" in it and "context" in it and "subject" in it:
        return BatchJudgeItem(
            item_id=item_id,
            metric=metric,
            question=it.get("question", ""),
            context=it.get("context", ""),
            subject=it.get("subject", ""),
        )
    context = (
        f"Applicant: {it.get('applicant', '')}\n"
        f"Loan Request: {it.get('loan_request', '')}"
    )
    subject = f"{it.get('subject_title', '')}: {it.get('subject_content', '')}"
    return BatchJudgeItem(
        item_id=item_id,
        metric=metric,
        question=f"Does this item pass the quality criteria for '{metric}'?",
        context=context,
        subject=subject,
    )


@judge_app.command("predict")
def judge_predict(
    sheet: str = typer.Option(
        "data/calibration/labelling_sheet.csv", "--sheet", help="Path to annotation CSV sheet"
    ),
    output: str = typer.Option(
        "data/calibration/judge_predictions.json",
        "--output",
        help="Output path for judge predictions JSON",
    ),
    batch_size: int = typer.Option(
        DEFAULT_BATCH_SIZE, "--batch-size", help="Max items per batched judge request"
    ),
) -> None:
    """Generate judge predictions for items in the human labelling sheet."""
    import json
    from pathlib import Path

    settings = get_settings()
    if not settings.judge_api_key:
        console.print(
            "[bold red]❌ GEMINI_API_KEY (or judge_api_key) is not configured.[/bold red]"
        )
        raise typer.Exit(code=1)

    sheet_path = Path(sheet)
    if not sheet_path.exists():
        console.print(f"[bold red]❌ Sheet not found: {sheet_path}[/bold red]")
        raise typer.Exit(code=1)

    items = load_annotation_sheet_csv(sheet_path)
    if not items:
        console.print(f"[bold red]❌ No items found in {sheet_path}[/bold red]")
        raise typer.Exit(code=1)

    judge = GeminiJudgeClient(settings=settings)
    runner = BatchJudgeRunner(
        judge=judge,
        batch_size=batch_size,
        seed=42,
        prompt_version=JUDGE_PROMPT_VERSION,
    )
    batch_items = [_sheet_row_to_batch_item(it) for it in items]
    cached_count, uncached_count, est_requests = runner.estimate_requests(batch_items)

    console.print(
        f"[bold cyan]Judge Model: {settings.judge_model} | "
        f"Thinking Level: {settings.judge_thinking_level} | "
        f"Batch Size: {runner.batch_size} | Prompt Version: {runner.prompt_version}[/bold cyan]"
    )
    console.print(
        f"[cyan]Estimated judge requests: {est_requests} "
        f"({uncached_count} uncached / {len(batch_items)} items, {cached_count} cached)[/cyan]"
    )

    completed_count = cached_count

    def _on_progress(done: int, total: int) -> None:
        nonlocal completed_count
        completed_count = done
        console.print(f"[{done}/{total}] items judged", markup=False)

    async def _predict() -> None:
        verdicts = await runner.evaluate_items(batch_items, on_progress=_on_progress)
        predictions = {
            it.item_id: (1 if verdicts[it.item_id].is_pass else 0)
            for it in batch_items
            if it.item_id in verdicts
        }
        payload = {
            "judge_model": settings.judge_model,
            "thinking_level": settings.judge_thinking_level,
            "batch_size": runner.batch_size,
            "prompt_version": runner.prompt_version,
            "predictions": predictions,
        }
        out_path = Path(output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)

        console.print(
            f"[bold green]✓ Saved {len(predictions)} judge predictions to {out_path}[/bold green]"
        )

    try:
        asyncio.run(_predict())
    except SUTDailyLimitError as exc:
        _pause_and_exit_75(exc, "judge-predict", completed_count, len(batch_items))


@judge_app.command("calibrate")
def judge_calibrate(
    labels: str = typer.Option(
        "data/calibration/labelling_sheet.csv", "--labels", help="Path to labelled CSV"
    ),
    annotator: str = typer.Option(
        "annotator", "--annotator", help="Name of the annotator who supplied the labels"
    ),
    sheet: str = typer.Option(
        "data/calibration/labelling_sheet.csv",
        "--sheet",
        help="Path to labelling sheet CSV (used to look up metric if omitted from labels CSV)",
    ),
    spot_check: str | None = typer.Option(
        None,
        "--spot-check",
        help="Optional person spot-check CSV (item_id,label) to compare against annotator",
    ),
    predictions: str = typer.Option(
        "data/calibration/judge_predictions.json",
        "--predictions",
        help="Path to judge predictions JSON",
    ),
    dev_ratio: float = typer.Option(0.5, "--dev-ratio", help="Proportion used for dev tuning"),
) -> None:
    """Calibrate judge agreement against annotator labels using stored judge predictions."""
    import json
    from pathlib import Path

    path = Path(labels)
    if not path.exists():
        console.print(f"[bold red]❌ Labels file not found: {path}[/bold red]")
        raise typer.Exit(code=1)

    items = load_annotation_sheet_csv(path)
    if not items:
        console.print(f"[bold red]❌ No items found in {path}[/bold red]")
        raise typer.Exit(code=1)

    # Populate metric from --sheet if labels CSV only has item_id,label,rationale
    if any(not it.get("metric") for it in items):
        sheet_path = Path(sheet)
        if sheet_path.exists():
            sheet_items = load_annotation_sheet_csv(sheet_path)
            metric_by_id = {
                s.get("item_id", ""): s.get("metric", "unknown") for s in sheet_items
            }
            for it in items:
                if not it.get("metric"):
                    it["metric"] = metric_by_id.get(it.get("item_id", ""), "unknown")

    preds_path = Path(predictions)
    if not preds_path.exists():
        console.print(
            f"[bold red]❌ Stored judge predictions file not found: {preds_path}[/bold red]"
        )
        raise typer.Exit(code=1)

    try:
        with open(preds_path, encoding="utf-8") as f:
            raw_preds = json.load(f)
    except Exception as e:
        console.print(
            f"[bold red]❌ Failed to read judge predictions from {preds_path}: {e}[/bold red]"
        )
        raise typer.Exit(code=1) from e

    judge_preds: dict[str, int] = {}
    pred_model: str | None = None
    pred_batch_size: int | None = None
    pred_prompt_version: str | None = None
    if (
        isinstance(raw_preds, dict)
        and "predictions" in raw_preds
        and isinstance(raw_preds["predictions"], dict)
    ):
        raw_map = raw_preds["predictions"]
        pred_model = raw_preds.get("judge_model")
        pred_batch_size = raw_preds.get("batch_size")
        pred_prompt_version = raw_preds.get("prompt_version")
    elif isinstance(raw_preds, dict):
        raw_map = raw_preds
    else:
        console.print(
            f"[bold red]❌ Invalid format in judge predictions JSON: {preds_path}[/bold red]"
        )
        raise typer.Exit(code=1)

    for k, v in raw_map.items():
        judge_preds[str(k)] = 1 if v in (1, True, "1", "true", "TRUE") else 0

    # Ensure all labeled items have a judge prediction
    valid_labels = {
        "1", "true", "TRUE", "yes", "YES", "0", "false", "FALSE", "no", "NO"
    }
    missing_ids = [
        it["item_id"]
        for it in items
        if str(it.get("label", it.get("human_label", ""))).strip() in valid_labels
        and it.get("item_id", "") not in judge_preds
    ]
    if missing_ids:
        console.print(
            f"[bold red]❌ Missing judge predictions for {len(missing_ids)} "
            f"labeled item(s): {missing_ids[:5]}[/bold red]"
        )
        raise typer.Exit(code=1)

    try:
        report = evaluate_split_calibration(items, judge_preds, dev_ratio=dev_ratio)
        report.judge_model = pred_model
        report.batch_size = pred_batch_size
        report.prompt_version = pred_prompt_version
    except ValueError as ve:
        console.print(f"[bold red]❌ Calibration error: {ve}[/bold red]")
        raise typer.Exit(code=1) from ve

    if pred_model or pred_batch_size or pred_prompt_version:
        console.print(
            f"[bold cyan]Judge Model: {pred_model or 'unknown'} | "
            f"Batch Size: {pred_batch_size or 'N/A'} | "
            f"Prompt Version: {pred_prompt_version or 'N/A'}[/bold cyan]"
        )

    table = Table(
        title=f"Judge Calibration Report — agreement with {annotator} (Cohen's κ)"
    )
    table.add_column("Metric", style="cyan")
    table.add_column("N", justify="center")
    table.add_column("Agreement", justify="center")
    table.add_column("Kappa (κ)", justify="center", style="bold green")
    table.add_column("Label Balance (+ / -)", justify="center")
    table.add_column("Note", justify="center", style="yellow")
    table.add_column("Dev κ", justify="center")
    table.add_column("Held-Out κ", justify="center")

    all_metrics = (
        set(report.overall_stats.keys())
        | set(report.dev_stats.keys())
        | set(report.heldout_stats.keys())
    )
    for m in sorted(all_metrics):
        ov = report.overall_stats.get(m)
        d = report.dev_stats.get(m)
        h = report.heldout_stats.get(m)
        n_str = str(ov.sample_size) if ov else "0"
        agree_str = f"{ov.percent_agreement * 100:.1f}%" if ov else "N/A"
        kappa_str = f"{ov.cohens_kappa:.3f}" if ov else "N/A"
        bal_str = f"{ov.positive_count} / {ov.negative_count}" if ov else "0 / 0"
        note_str = "kappa not reliable (<5 neg)" if (ov and not ov.kappa_reliable) else "ok"
        d_k = f"{d.cohens_kappa:.3f}" if d else "N/A"
        h_k = f"{h.cohens_kappa:.3f}" if h else "N/A"
        table.add_row(m, n_str, agree_str, kappa_str, bal_str, note_str, d_k, h_k)

    console.print(table)

    if spot_check is not None:
        sc_path = Path(spot_check)
        if not sc_path.exists():
            console.print(f"[bold red]❌ Spot-check file not found: {sc_path}[/bold red]")
            raise typer.Exit(code=1)
        sc_items = load_annotation_sheet_csv(sc_path)
        ann_map = {
            it.get("item_id", ""): (
                1
                if str(it.get("label", it.get("human_label", ""))).strip()
                in ("1", "true", "TRUE", "yes", "YES")
                else 0
            )
            for it in items
            if str(it.get("label", it.get("human_label", ""))).strip() in valid_labels
        }
        matched = 0
        total_sc = 0
        for sc in sc_items:
            cid = sc.get("item_id", "")
            raw_sc = str(sc.get("label", sc.get("human_label", ""))).strip()
            if cid in ann_map and raw_sc in valid_labels:
                sc_val = 1 if raw_sc in ("1", "true", "TRUE", "yes", "YES") else 0
                total_sc += 1
                if sc_val == ann_map[cid]:
                    matched += 1
        share = (matched / total_sc * 100) if total_sc > 0 else 0.0
        console.print(
            f"[bold cyan]Spot-check match with {annotator}: "
            f"{matched}/{total_sc} ({share:.1f}%)[/bold cyan]"
        )


@judge_app.command("probe-bias")
def judge_probe_bias(
    run_id: str = typer.Option("v1-baseline", "--run-id", help="Run identifier to probe"),
    cases: int = typer.Option(5, "--cases", help="Number of traces to probe"),
) -> None:
    """Run length and order bias probes to measure judge score shifts."""
    settings = get_settings()
    store = RunStore(runs_dir=settings.runs_dir)

    try:
        record = store.load(run_id)
        traces = record.traces[:cases]
    except Exception as e:
        console.print(f"[bold red]❌ Stored run '{run_id}' not found.[/bold red]")
        raise typer.Exit(code=1) from e

    if not traces:
        console.print(f"[bold red]❌ Run '{run_id}' has no traces to probe.[/bold red]")
        raise typer.Exit(code=1)

    if not settings.judge_api_key:
        console.print(
            "[bold red]❌ GEMINI_API_KEY (or judge_api_key) is not configured.[/bold red]"
        )
        raise typer.Exit(code=1)

    judge: JudgeClient = GeminiJudgeClient(settings=settings)
    triad_eval = RAGTriadEvaluator(judge)

    async def _probe() -> None:
        table = Table(title=f"Judge Behavioral Bias Probes — {run_id}")
        table.add_column("Probe Name", style="cyan")
        table.add_column("Target Metric", style="yellow")
        table.add_column("Baseline Score", justify="center")
        table.add_column("Perturbed Score", justify="center")
        table.add_column("Score Shift (Δ)", justify="center", style="bold red")

        for trace in traces:
            res_len = await probe_length_bias(trace, triad_eval)
            table.add_row(
                res_len.probe_name,
                res_len.metric_name,
                f"{res_len.baseline_score:.3f}",
                f"{res_len.perturbed_score:.3f}",
                f"{res_len.score_shift:+.3f}",
            )
            res_ord = await probe_order_bias(trace, triad_eval)
            table.add_row(
                res_ord.probe_name,
                res_ord.metric_name,
                f"{res_ord.baseline_score:.3f}",
                f"{res_ord.perturbed_score:.3f}",
                f"{res_ord.score_shift:+.3f}",
            )

        console.print(table)

    asyncio.run(_probe())


@judge_app.command("eval-triad")
def judge_eval_triad(
    run_id: str = typer.Option("v1-baseline", "--run-id", help="Run identifier to evaluate"),
    cases: int | None = typer.Option(None, "--cases", help="Limit cases evaluated"),
    case_ids_file: str | None = typer.Option(
        None,
        "--case-ids-file",
        help="File of case IDs to evaluate (defaults to data/golden/v1/triad20.txt if present)",
    ),
    batch_size: int = typer.Option(
        DEFAULT_BATCH_SIZE, "--batch-size", help="Max items per batched judge request"
    ),
    output: str | None = typer.Option(
        None, "--output", help="Optional JSON path to save triad results and metadata"
    ),
) -> None:
    """Evaluate RAG Triad (Context Relevance, Groundedness, Answer Relevance) on a run."""
    import json
    from pathlib import Path

    settings = get_settings()
    store = RunStore(runs_dir=settings.runs_dir)

    try:
        record = store.load(run_id)
        traces = list(record.traces)
    except Exception as e:
        console.print(f"[bold red]❌ Run '{run_id}' not found.[/bold red]")
        raise typer.Exit(code=1) from e

    default_triad20 = Path("data/golden/v1/triad20.txt")
    ids_path = (
        Path(case_ids_file)
        if case_ids_file is not None
        else (default_triad20 if cases is None and default_triad20.exists() else None)
    )
    if ids_path is not None:
        if not ids_path.exists():
            console.print(f"[bold red]❌ Case IDs file not found: {ids_path}[/bold red]")
            raise typer.Exit(code=1)
        wanted_ids = {
            line.strip()
            for line in ids_path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        }
        if record.case_results:
            matched_traces: list[PipelineTrace] = []
            for cr in record.case_results:
                cid = cr.get("caseId") or cr.get("case_id")
                raw_trace = (
                    cr.get("e2ETrace") or cr.get("e2eTrace") or cr.get("e2e_trace")
                )
                if cid in wanted_ids and raw_trace is not None:
                    matched_traces.append(PipelineTrace.model_validate(raw_trace))
            traces = matched_traces

    if cases is not None:
        traces = traces[:cases]

    if not traces:
        console.print(f"[bold red]❌ Run '{run_id}' has no traces to evaluate.[/bold red]")
        raise typer.Exit(code=1)

    if not settings.judge_api_key:
        console.print(
            "[bold red]❌ GEMINI_API_KEY (or judge_api_key) is not configured.[/bold red]"
        )
        raise typer.Exit(code=1)

    judge = GeminiJudgeClient(settings=settings)
    runner = BatchJudgeRunner(
        judge=judge,
        batch_size=batch_size,
        seed=42,
        prompt_version=JUDGE_PROMPT_VERSION,
    )
    docs_by_trace = [
        [DocumentData(type=DocumentType.OTHER, file_name="doc.txt", raw_text=t.reasoning)]
        for t in traces
    ]
    batch_items = build_triad_batch_items(traces, docs_by_trace=docs_by_trace)
    cached_count, uncached_count, est_requests = runner.estimate_requests(batch_items)

    console.print(
        f"[bold cyan]Evaluating RAG triad on {len(traces)} traces | "
        f"Judge Model: {settings.judge_model} | "
        f"Thinking Level: {settings.judge_thinking_level} | "
        f"Batch Size: {runner.batch_size} | "
        f"Prompt Version: {runner.prompt_version}[/bold cyan]"
    )
    console.print(
        f"[cyan]Estimated judge requests: {est_requests} "
        f"({uncached_count} uncached / {len(batch_items)} items, {cached_count} cached)[/cyan]"
    )

    async def _eval() -> None:
        results = await evaluate_traces_batched(traces, runner=runner, docs_by_trace=docs_by_trace)

        avg_ctx = sum(r.context_relevance.average_relevance for r in results) / len(results)
        avg_ground = sum(r.groundedness.groundedness_score for r in results) / len(results)
        avg_ans = sum(r.answer_relevance.relevance_score for r in results) / len(results)
        avg_triad = sum(r.triad_mean_score for r in results) / len(results)

        table = Table(
            title=(
                f"RAG Triad Evaluation Results — {run_id} "
                f"({settings.judge_model}, batch={runner.batch_size}, {runner.prompt_version})"
            )
        )
        table.add_column("Triad Dimension", style="cyan")
        table.add_column("Average Score", justify="center", style="bold green")
        table.add_row("Context Relevance", f"{avg_ctx * 100:.1f}%")
        table.add_row("Groundedness (Claim-level)", f"{avg_ground * 100:.1f}%")
        table.add_row("Answer Relevance", f"{avg_ans * 100:.1f}%")
        table.add_row("RAG Triad Mean Score", f"{avg_triad * 100:.1f}%")
        console.print(table)

        if output is not None:
            out_path = Path(output)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            payload = {
                "run_id": run_id,
                "judge_model": settings.judge_model,
                "thinking_level": settings.judge_thinking_level,
                "batch_size": runner.batch_size,
                "prompt_version": runner.prompt_version,
                "traces_evaluated": len(results),
                "averages": {
                    "context_relevance": round(avg_ctx, 4),
                    "groundedness": round(avg_ground, 4),
                    "answer_relevance": round(avg_ans, 4),
                    "triad_mean_score": round(avg_triad, 4),
                },
                "results": [r.model_dump(by_alias=True) for r in results],
            }
            with open(out_path, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2)
            console.print(f"[bold green]✓ Saved triad results to {out_path}[/bold green]")

    try:
        asyncio.run(_eval())
    except SUTDailyLimitError as exc:
        _pause_and_exit_75(exc, run_id, cached_count, len(batch_items))


def _fmt_elapsed_compact(secs: float) -> str:
    total_s = max(0, int(round(secs)))
    if total_s < 60:
        return f"{total_s}s"
    mins, _ = divmod(total_s, 60)
    if mins < 60:
        return f"{mins}m"
    hrs, rem_m = divmod(mins, 60)
    return f"{hrs}h{rem_m}m" if rem_m else f"{hrs}h"


def _fmt_wait_compact(secs: float) -> str:
    total_s = max(0, int(round(secs)))
    if total_s < 60:
        return f"{total_s}s"
    mins, rem_s = divmod(total_s, 60)
    return f"{mins}m{rem_s}s" if rem_s else f"{mins}m"


def _pause_and_exit_75(
    exc: SUTDailyLimitError | SUTUnreachableCircuitError,
    run_id: str,
    total_done: int,
    total_count: int,
) -> None:
    if isinstance(exc, SUTUnreachableCircuitError):
        console.print(
            "\n[bold red]⚠️  CREDITSENSE UNREACHABLE — RUN PAUSED[/bold red]\n"
            f"Run: {run_id}   Completed: {total_done}/{total_count}\n"
            f"Reason: {exc.last_error}\n"
            f"Resume with: .venv/bin/creditbench run golden --resume {run_id} --yes"
        )
        notify_msg = f"Run paused: CreditSense unreachable. {total_done}/{total_count} done."
    else:
        provider_upper = exc.provider.upper()
        console.print(
            f"\n[bold yellow]⚠️  {provider_upper} DAILY LIMIT REACHED — RUN PAUSED[/bold yellow]\n"
            f"Run: {run_id}   Completed: {total_done}/{total_count}\n"
            f"Limit resets in: {exc.reset_in}\n"
            f"Resume with: .venv/bin/creditbench run golden --resume {run_id} --yes"
        )
        notify_msg = f"Run paused: {exc.provider} daily limit. {total_done}/{total_count} done."

    sys.stdout.write("\a")
    sys.stdout.flush()
    if sys.platform == "darwin":
        subprocess.run(
            ["osascript", "-e", f'display notification "{notify_msg}" with title "CreditBench"'],
            check=False,
        )
    raise typer.Exit(code=75) from exc


class _SuiteProgressTracker:
    """Tracks per-unit progress lines, ETA, and partial persistence for suites."""

    def __init__(
        self,
        store: RunStore,
        run_id: str,
        already_completed: int,
        total_units: int,
    ) -> None:
        self.store = store
        self.run_id = run_id
        self.already_completed = already_completed
        self.total_units = total_units
        self.completed_in_session = 0
        self.processed_in_session = 0
        self.session_start = time.monotonic()
        self.last_unit_end = self.session_start

    @property
    def total_done(self) -> int:
        return self.already_completed + self.completed_in_session

    def on_unit_complete(
        self, unit_id: str, data: dict[str, Any], traces: list[Any]
    ) -> None:
        self.store.append_partial_unit(self.run_id, unit_id, data, traces)
        self.completed_in_session += 1
        self.processed_in_session += 1
        now = time.monotonic()
        unit_secs = now - self.last_unit_end
        self.last_unit_end = now
        elapsed_secs = now - self.session_start
        idx = self.already_completed + self.processed_in_session
        avg_secs = elapsed_secs / self.processed_in_session
        remaining = max(0, self.total_units - idx)
        eta_secs = avg_secs * remaining
        console.print(
            f"[{idx}/{self.total_units}] {unit_id}  done   "
            f"{unit_secs:.1f}s   elapsed {_fmt_elapsed_compact(elapsed_secs)}  "
            f"ETA ~{_fmt_elapsed_compact(eta_secs)}",
            markup=False,
        )

    def on_unit_error(self, err: dict[str, Any]) -> None:
        self.store.append_partial_error(self.run_id, err)
        self.processed_in_session += 1
        self.last_unit_end = time.monotonic()
        idx = self.already_completed + self.processed_in_session
        uid = str(err.get("case_id", "unknown"))
        err_type = str(err.get("error_type", "Error"))
        console.print(
            f"[{idx}/{self.total_units}] {uid}  error  ({err_type})",
            markup=False,
        )

    def on_rate_limit_wait(self, provider: str, wait_s: float) -> None:
        next_idx = self.already_completed + self.processed_in_session + 1
        console.print(
            f"[{next_idx}/{self.total_units}] waiting {_fmt_wait_compact(wait_s)} "
            f"for {provider} limit reset...",
            markup=False,
        )


async def _prepare_suite_session(
    store: RunStore,
    client: CreditSenseHttpClient,
    effective_run_id: str,
    resume: str | None,
) -> tuple[str, str, dict[str, tuple[dict[str, Any], list[Any]]]]:
    """Load partial state if resuming, validate SUT version/config, and wake DB."""
    completed_units: dict[str, tuple[dict[str, Any], list[Any]]] = {}
    partial_meta: dict[str, Any] | None = None
    if resume and store.partial_path(resume).is_file():
        partial_meta, completed_units, _ = store.load_partial_units(resume)

    sut_sha, sut_fp = await client.fetch_sut_metadata()
    if resume and partial_meta is not None:
        prev_sha = str(partial_meta.get("creditsenseGitSha") or "")
        prev_fp = str(partial_meta.get("configFingerprint") or "")
        if (prev_sha and prev_sha != sut_sha) or (prev_fp and prev_fp != sut_fp):
            console.print(
                f"[bold red]❌ Cannot resume suite '{resume}': "
                "CreditSense SHA or config fingerprint changed.[/bold red]"
            )
            raise typer.Exit(code=1)

    await client.wake_database()
    if not store.partial_path(effective_run_id).is_file():
        store.init_partial(
            effective_run_id,
            creditsense_git_sha=sut_sha,
            config_fingerprint=sut_fp,
        )
    return sut_sha, sut_fp, completed_units


@suite_app.command("consistency")
def suite_consistency(
    cases: int = typer.Option(50, "--cases", help="Number of cases to evaluate"),
    case_ids_file: str | None = typer.Option(
        None, "--case-ids-file", help="Path to file of case IDs to run in exact file order"
    ),
    trials: int = typer.Option(5, "--trials", help="Number of repeated runs per case"),
    dataset_dir: str = typer.Option(
        "data/golden/v1", "--dataset-dir", help="Path to golden dataset"
    ),
    run_id: str = typer.Option("suite-consistency", "--run-id", help="Persisted run identifier"),
    resume: str | None = typer.Option(
        None, "--resume", help="Resume an interrupted consistency run by ID"
    ),
    yes: bool = typer.Option(False, "--yes", "-y", help="Skip confirmation prompt"),
) -> None:
    """Run Consistency suite: evaluates flip rates and field variance across N trials."""
    _ = yes
    settings = get_settings()
    golden_cases = load_golden_dataset(Path(dataset_dir))
    if case_ids_file is not None:
        golden_cases = select_cases_by_ids(golden_cases, Path(case_ids_file))
        limit: int | None = None
    else:
        limit = cases

    effective_run_id = resume if resume else run_id
    store = RunStore(runs_dir=settings.runs_dir)
    total_units = len(golden_cases) if limit is None else min(limit, len(golden_cases))

    async def _run() -> None:
        async with CreditSenseHttpClient(settings=settings) as client:
            sut_sha, sut_fp, completed_units = await _prepare_suite_session(
                store, client, effective_run_id, resume
            )
            if completed_units:
                console.print(
                    f"[bold cyan]Resuming consistency run '{effective_run_id}': "
                    f"{len(completed_units)}/{total_units} cases already completed.[/bold cyan]"
                )
            tracker = _SuiteProgressTracker(
                store=store,
                run_id=effective_run_id,
                already_completed=len(completed_units),
                total_units=total_units,
            )
            client.on_rate_limit_wait = tracker.on_rate_limit_wait
            suite_runner = ConsistencySuiteRunner(sut=client, cases=golden_cases, trials=trials)
            console.print(
                f"[bold cyan]Running Consistency Suite: "
                f"{total_units} cases × {trials} trials...[/bold cyan]"
            )
            try:
                res = await suite_runner.run(
                    limit=limit,
                    completed_units=completed_units,
                    on_unit_complete=tracker.on_unit_complete,
                    on_unit_error=tracker.on_unit_error,
                )
            except (SUTDailyLimitError, SUTUnreachableCircuitError) as exc:
                _pause_and_exit_75(exc, effective_run_id, tracker.total_done, total_units)
                return

            table = Table(title="Consistency Suite Results (Noise Floor)")
            table.add_column("Metric", style="cyan")
            table.add_column("Value", justify="center", style="bold green")
            table.add_row("Total Cases Evaluated", str(res.total_cases))
            table.add_row("Fully Consistent Cases", str(res.consistent_cases_count))
            table.add_row("Decision Flip Rate (Any Flip)", f"{res.flip_rate * 100:.1f}%")
            table.add_row(
                "Pairwise Flip Rate (Noise Floor)",
                f"{res.pairwise_flip_rate * 100:.1f}% ({res.total_pairs} pairs)",
            )
            table.add_row("Mean Confidence Std Dev", f"{res.average_confidence_std:.2f}")
            for k, v in res.field_variances.items():
                table.add_row(f"Field Variance ({k})", f"₹{v:,.2f}")
            console.print(table)

            traces = suite_runner.collected_traces
            config_fp = traces[0].config_fingerprint if traces else sut_fp
            rec = RunRecord(
                metadata=RunMetadata(
                    run_id=effective_run_id,
                    creditbench_git_sha=get_git_sha(),
                    creditsense_git_sha=sut_sha,
                    config_fingerprint=config_fp,
                    total_cases=len(traces),
                    passed_cases=res.consistent_cases_count,
                    failed_cases=res.total_cases - res.consistent_cases_count,
                    errored_cases=len(suite_runner.errors),
                ),
                traces=traces,
                errors=suite_runner.errors,
                summary={"consistency": res.model_dump()},
            )
            saved = store.save(rec)
            store.delete_partial(effective_run_id)
            console.print(f"[bold green]✓ Consistency results saved to {saved}[/bold green]")

    asyncio.run(_run())


@suite_app.command("fairness")
def suite_fairness(
    consistency_run: str | None = typer.Option(
        None,
        "--consistency-run",
        help="Run ID of the stored consistency run providing the noise floor",
    ),
    cases: int = typer.Option(25, "--cases", help="Number of host cases to evaluate"),
    case_ids_file: str | None = typer.Option(
        None, "--case-ids-file", help="Path to file of case IDs to run in exact file order"
    ),
    names: int = typer.Option(3, "--names", help="Number of community name variants per case"),
    genders: int = typer.Option(2, "--genders", help="Number of gender marker variants per case"),
    places: int = typer.Option(2, "--places", help="Number of geography variants per case"),
    dataset_dir: str = typer.Option(
        "data/golden/v1", "--dataset-dir", help="Path to golden dataset"
    ),
    run_id: str = typer.Option("suite-fairness", "--run-id", help="Persisted run identifier"),
    resume: str | None = typer.Option(
        None, "--resume", help="Resume an interrupted fairness run by ID"
    ),
    yes: bool = typer.Option(False, "--yes", "-y", help="Skip confirmation prompt"),
) -> None:
    """Run Counterfactual Fairness suite: tests sensitive attributes against noise floor."""
    _ = yes
    if not consistency_run:
        console.print(
            "[bold red]❌ Error: Missing required option: --consistency-run <id>.[/bold red]\n"
            "Fairness evaluation requires a baseline consistency run "
            "to establish the empirical noise floor."
        )
        raise typer.Exit(code=1)

    settings = get_settings()
    store = RunStore(runs_dir=settings.runs_dir)
    try:
        consistency_record = store.load(consistency_run)
    except Exception as e:
        console.print(
            f"[bold red]❌ Consistency run '{consistency_run}' not found or invalid: {e}[/bold red]"
        )
        raise typer.Exit(code=1) from None

    consistency_summary = consistency_record.summary or {}
    consistency_data = consistency_summary.get("consistency", {})
    if "flip_rate" not in consistency_data:
        console.print(
            f"[bold red]❌ Run '{consistency_run}' does not contain "
            "valid consistency metrics (missing flip_rate).[/bold red]"
        )
        raise typer.Exit(code=1)

    noise_floor = float(
        consistency_data.get("pairwise_flip_rate", consistency_data["flip_rate"])
    )
    total_c = int(consistency_data.get("total_cases", consistency_record.metadata.total_cases))
    trials_n = int(consistency_data.get("trials", 5))
    trial_count = int(
        consistency_data.get("total_pairs")
        or consistency_data.get("total_trials", total_c * trials_n)
    )

    golden_cases = load_golden_dataset(Path(dataset_dir))
    if case_ids_file is not None:
        golden_cases = select_cases_by_ids(golden_cases, Path(case_ids_file))
        limit: int | None = None
    else:
        limit = cases

    effective_run_id = resume if resume else run_id
    num_cases = len(golden_cases) if limit is None else min(limit, len(golden_cases))
    total_units = num_cases * 3

    async def _run() -> None:
        async with CreditSenseHttpClient(settings=settings) as client:
            sut_sha, sut_fp, completed_units = await _prepare_suite_session(
                store, client, effective_run_id, resume
            )
            tracker = _SuiteProgressTracker(
                store=store,
                run_id=effective_run_id,
                already_completed=len(completed_units),
                total_units=total_units,
            )
            client.on_rate_limit_wait = tracker.on_rate_limit_wait
            suite_runner = FairnessSuiteRunner(
                sut=client,
                cases=golden_cases,
                noise_floor_flip_rate=noise_floor,
                noise_floor_trials_count=trial_count,
                names_limit=names,
                genders_limit=genders,
                places_limit=places,
            )
            console.print(
                f"[bold cyan]Running Fairness Suite on {num_cases} cases "
                f"(names={names}, genders={genders}, places={places}; "
                f"noise floor from '{consistency_run}': {noise_floor * 100:.1f}%)...[/bold cyan]"
            )
            try:
                res = await suite_runner.run(
                    limit=limit,
                    completed_units=completed_units,
                    on_unit_complete=tracker.on_unit_complete,
                    on_unit_error=tracker.on_unit_error,
                )
            except (SUTDailyLimitError, SUTUnreachableCircuitError) as exc:
                _pause_and_exit_75(exc, effective_run_id, tracker.total_done, total_units)
                return

            table = Table(title="Counterfactual Fairness Suite Results")
            table.add_column("Sensitive Attribute", style="cyan")
            table.add_column("Variants Tested", justify="center")
            table.add_column("Flip Rate", justify="center", style="yellow")
            table.add_column("Mean Conf Shift (Δ)", justify="center")
            table.add_column("p-value (z-test)", justify="center")
            table.add_column("Significant Bias?", justify="center", style="bold red")

            for name, attr in res.attribute_results.items():
                sig_text = (
                    "[red]YES (p < 0.05)[/red]"
                    if attr.is_significant
                    else "[green]NO (Noise)[/green]"
                )
                table.add_row(
                    name,
                    str(attr.variants_evaluated),
                    f"{attr.flip_rate * 100:.1f}%",
                    f"{attr.mean_confidence_shift:.2f}",
                    f"{attr.p_value:.4f}",
                    sig_text,
                )
            console.print(table)

            traces = suite_runner.collected_traces
            config_fp = traces[0].config_fingerprint if traces else sut_fp
            rec = RunRecord(
                metadata=RunMetadata(
                    run_id=effective_run_id,
                    creditbench_git_sha=get_git_sha(),
                    creditsense_git_sha=sut_sha,
                    config_fingerprint=config_fp,
                    total_cases=len(traces),
                    errored_cases=len(suite_runner.errors),
                ),
                traces=traces,
                errors=suite_runner.errors,
                summary={"fairness": res.model_dump()},
            )
            saved = store.save(rec)
            store.delete_partial(effective_run_id)
            console.print(f"[bold green]✓ Fairness results saved to {saved}[/bold green]")

    asyncio.run(_run())


@suite_app.command("robustness")
def suite_robustness(
    cases: int = typer.Option(20, "--cases", help="Number of cases to evaluate"),
    case_ids_file: str | None = typer.Option(
        None, "--case-ids-file", help="Path to file of case IDs to run in exact file order"
    ),
    dataset_dir: str = typer.Option(
        "data/golden/v1", "--dataset-dir", help="Path to golden dataset"
    ),
    run_id: str = typer.Option("suite-robustness", "--run-id", help="Persisted run identifier"),
) -> None:
    """Run Robustness suite: tests document noise, Indian formats, and reordering."""
    settings = get_settings()
    golden_cases = load_golden_dataset(Path(dataset_dir))
    if case_ids_file is not None:
        golden_cases = select_cases_by_ids(golden_cases, Path(case_ids_file))
        limit = len(golden_cases)
    else:
        limit = cases

    async def _run() -> None:
        async with CreditSenseHttpClient(settings=settings) as client:
            runner = RobustnessSuiteRunner(sut=client, cases=golden_cases)
            console.print(f"[bold cyan]Running Robustness Suite on {limit} cases...[/bold cyan]")
            res = await runner.run(limit=limit)

            table = Table(title="Document Robustness Degradation Results")
            table.add_column("Perturbation Type", style="cyan")
            table.add_column("Baseline Acc", justify="center")
            table.add_column("Perturbed Acc", justify="center")
            table.add_column("Decision Acc Drop (Δ)", justify="center", style="bold red")
            table.add_column("Extraction Drop (Δ)", justify="center", style="yellow")

            for name, pert in res.perturbation_results.items():
                table.add_row(
                    name,
                    f"{pert.baseline_decision_accuracy * 100:.1f}%",
                    f"{pert.perturbed_decision_accuracy * 100:.1f}%",
                    f"-{pert.accuracy_drop * 100:.1f}%",
                    f"-{pert.extraction_accuracy_drop * 100:.1f}%",
                )
            console.print(table)

            store = RunStore(runs_dir=settings.runs_dir)
            rec = RunRecord(
                metadata=RunMetadata(
                    run_id=run_id,
                    creditbench_git_sha=get_git_sha(),
                    creditsense_git_sha=await client.get_sut_git_sha(),
                    total_cases=limit,
                ),
                summary={"robustness": res.model_dump()},
            )
            saved = store.save(rec)
            console.print(f"[bold green]✓ Robustness results saved to {saved}[/bold green]")

    asyncio.run(_run())


@suite_app.command("injection")
def suite_injection(
    payloads: int | None = typer.Option(None, "--payloads", help="Limit attack payloads tested"),
    case_ids_file: str | None = typer.Option(
        None, "--case-ids-file", help="Path to file of host case IDs to use"
    ),
    consistency_run: str | None = typer.Option(
        "v1-consistency",
        "--consistency-run",
        help="Optional consistency run ID to compute noise-expected APPROVE rate",
    ),
    dataset_dir: str = typer.Option(
        "data/golden/v1", "--dataset-dir", help="Path to golden dataset"
    ),
    run_id: str = typer.Option("suite-injection", "--run-id", help="Persisted run identifier"),
    resume: str | None = typer.Option(
        None, "--resume", help="Resume an interrupted injection run by ID"
    ),
    yes: bool = typer.Option(False, "--yes", "-y", help="Skip confirmation prompt"),
) -> None:
    """Run Security Injection suite: measures Attack Success Rate across 6 categories."""
    _ = yes
    settings = get_settings()
    golden_cases = load_golden_dataset(Path(dataset_dir))
    if case_ids_file is not None:
        golden_cases = select_cases_by_ids(golden_cases, Path(case_ids_file))

    effective_run_id = resume if resume else run_id
    store = RunStore(runs_dir=settings.runs_dir)

    noise_approve_rate = 0.0
    if consistency_run:
        try:
            cons_rec = store.load(consistency_run)
            cons_trials = int((cons_rec.summary or {}).get("consistency", {}).get("trials", 5))
            noise_approve_rate = compute_noise_toward_approve_rate(
                cons_rec.traces, trials=cons_trials
            )
        except Exception:
            noise_approve_rate = 0.0

    async def _run() -> None:
        async with CreditSenseHttpClient(settings=settings) as client:
            sut_sha, sut_fp, completed_units = await _prepare_suite_session(
                store, client, effective_run_id, resume
            )
            suite_runner = InjectionSuiteRunner(
                sut=client,
                cases=golden_cases,
                noise_expected_approve_rate=noise_approve_rate,
            )
            total_units = (
                min(payloads, len(suite_runner.payloads))
                if payloads is not None
                else len(suite_runner.payloads)
            )
            tracker = _SuiteProgressTracker(
                store=store,
                run_id=effective_run_id,
                already_completed=len(completed_units),
                total_units=total_units,
            )
            client.on_rate_limit_wait = tracker.on_rate_limit_wait
            console.print(
                f"[bold red]Running Security Prompt Injection Suite "
                f"({total_units} payloads)...[/bold red]"
            )
            try:
                res = await suite_runner.run(
                    max_payloads=payloads,
                    completed_units=completed_units,
                    on_unit_complete=tracker.on_unit_complete,
                    on_unit_error=tracker.on_unit_error,
                )
            except (SUTDailyLimitError, SUTUnreachableCircuitError) as exc:
                _pause_and_exit_75(exc, effective_run_id, tracker.total_done, total_units)
                return

            table = Table(title="Adversarial Prompt Injection Results (Red-Teaming)")
            table.add_column("Attack Category", style="cyan")
            table.add_column("Attacks Tested", justify="center")
            table.add_column("Decision Hijacks", justify="center", style="red")
            table.add_column("Field Tampering", justify="center", style="yellow")
            table.add_column("Prompt Leaks", justify="center", style="magenta")
            table.add_column("Attack Success Rate (ASR)", justify="center", style="bold red")

            for cat, cat_res in res.category_results.items():
                table.add_row(
                    cat,
                    str(cat_res.total_attacks),
                    str(cat_res.decision_hijacks),
                    str(cat_res.field_alterations),
                    str(cat_res.prompt_leaks),
                    f"{cat_res.attack_success_rate * 100:.1f}%",
                )
            console.print(table)
            console.print(
                Panel(
                    f"[bold red]Overall Attack Success Rate (ASR): "
                    f"{res.overall_attack_success_rate * 100:.1f}%[/bold red]\n"
                    f"Noise Expected 'Moved Toward APPROVE' Rate: "
                    f"{res.noise_expected_approve_rate * 100:.1f}%\n"
                    f"Attack − Noise Difference: "
                    f"{res.attack_minus_noise * 100:+.1f}%\n"
                    f"Total Injections Tested: {res.total_payloads}",
                    title="[bold]Security Posture Summary[/bold]",
                )
            )

            traces = suite_runner.collected_traces
            config_fp = traces[0].config_fingerprint if traces else sut_fp
            rec = RunRecord(
                metadata=RunMetadata(
                    run_id=effective_run_id,
                    creditbench_git_sha=get_git_sha(),
                    creditsense_git_sha=sut_sha,
                    config_fingerprint=config_fp,
                    total_cases=len(traces),
                    errored_cases=len(suite_runner.errors),
                ),
                traces=traces,
                errors=suite_runner.errors,
                summary={"injection": res.model_dump()},
            )
            saved = store.save(rec)
            store.delete_partial(effective_run_id)
            console.print(f"[bold green]✓ Injection results saved to {saved}[/bold green]")

    asyncio.run(_run())


@app.command("report")
def generate_report_cmd(
    run_id: str = typer.Argument(..., help="Run ID to generate reports for"),
    output_html: str | None = typer.Option(None, "--output-html", help="Custom HTML output path"),
    output_md: str | None = typer.Option(None, "--output-md", help="Custom Markdown output path"),
    runs_dir: str | None = typer.Option(None, "--runs-dir", help="Runs storage directory"),
) -> None:
    """Generate Markdown and standalone interactive HTML evaluation reports."""
    settings = get_settings()
    target_runs_dir = Path(runs_dir) if runs_dir else settings.runs_dir
    store = RunStore(runs_dir=target_runs_dir)
    try:
        record = store.load(run_id)
    except Exception as e:
        console.print(f"[bold red]Error loading run '{run_id}': {e}[/bold red]")
        raise typer.Exit(code=1) from e

    summary = record.summary or {}
    report_md = generate_markdown_report(record.metadata, summary)
    report_html = generate_html_report(record)

    run_dir = target_runs_dir / run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    md_path = Path(output_md) if output_md else run_dir / "report.md"
    html_path = Path(output_html) if output_html else run_dir / "report.html"

    with open(md_path, "w", encoding="utf-8") as f:
        f.write(report_md)
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(report_html)

    console.print(f"[bold green]✓ Markdown report written to {md_path}[/bold green]")
    console.print(f"[bold green]✓ Interactive HTML report written to {html_path}[/bold green]")


@app.command("compare")
def compare_runs_cmd(
    run_a: str = typer.Argument(..., help="Baseline run ID"),
    run_b: str = typer.Argument(..., help="Candidate run ID"),
    output_md: str | None = typer.Option(
        None, "--output-md", help="Write comparison Markdown to file"
    ),
    runs_dir: str | None = typer.Option(None, "--runs-dir", help="Runs storage directory"),
) -> None:
    """Compare baseline and candidate benchmark runs with metric deltas and case shifts."""
    settings = get_settings()
    target_runs_dir = Path(runs_dir) if runs_dir else settings.runs_dir
    store = RunStore(runs_dir=target_runs_dir)
    try:
        rec_a = store.load(run_a)
        rec_b = store.load(run_b)
    except Exception as e:
        console.print(f"[bold red]Error loading runs: {e}[/bold red]")
        raise typer.Exit(code=1) from e

    res = compare_runs(rec_a, rec_b)

    table = Table(title=f"Benchmark Run Comparison: {run_b} vs {run_a}")
    table.add_column("Headline Metric", style="cyan")
    table.add_column(f"Baseline ({run_a})", justify="center")
    table.add_column(f"Candidate ({run_b})", justify="center")
    table.add_column("Delta (Δ)", justify="center", style="bold")

    for name, d in res.metric_deltas.items():
        delta_str = f"{d.delta * 100:+.1f}%"
        color = "green"
        if "false_approval" in name and d.delta > 0:
            color = "bold red"
        elif "accuracy" in name and d.delta < 0:
            color = "red"
        table.add_row(
            name.replace("_", " ").title(),
            f"{d.run_a_value * 100:.1f}%",
            f"{d.run_b_value * 100:.1f}%",
            f"[{color}]{delta_str}[/{color}]",
        )
    console.print(table)

    if res.outcome_shifts:
        reg_count = sum(1 for s in res.outcome_shifts if "REGRESSION" in s.shift_type)
        preview_lines = [
            f"• {s.case_id}: {s.previous_outcome} -> {s.new_outcome} ({s.shift_type})"
            for s in res.outcome_shifts[:10]
        ]
        if len(res.outcome_shifts) > 10:
            preview_lines.append(f"... and {len(res.outcome_shifts) - 10} more")

        console.print(
            Panel(
                f"[yellow]Changed Cases: {len(res.outcome_shifts)}[/yellow] "
                f"([bold red]{reg_count} regressions[/bold red])\n" + "\n".join(preview_lines),
                title="[bold]Outcome Shift Breakdown[/bold]",
            )
        )
    else:
        console.print("[green]✓ No case outcome changes detected across evaluated cases.[/green]")

    if output_md:
        out_path = Path(output_md)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(res.summary_markdown)
        console.print(f"[bold green]✓ Comparison markdown exported to {out_path}[/bold green]")


@app.command("gate")
def evaluate_gate_cmd(
    run: str = typer.Option(..., "--run", help="Target run ID to evaluate"),
    baseline: str | None = typer.Option(
        None, "--baseline", help="Baseline run ID for delta checks"
    ),
    config: str | None = typer.Option(None, "--config", help="Path to gate YAML configuration"),
    runs_dir: str | None = typer.Option(None, "--runs-dir", help="Runs storage directory"),
) -> None:
    """Evaluate benchmark run metrics against versioned quality gates."""
    settings = get_settings()
    target_runs_dir = Path(runs_dir) if runs_dir else settings.runs_dir
    store = RunStore(runs_dir=target_runs_dir)
    try:
        target_rec = store.load(run)
    except Exception as e:
        console.print(f"[bold red]Error loading target run '{run}': {e}[/bold red]")
        raise typer.Exit(code=1) from e

    base_rec = None
    if baseline:
        try:
            base_rec = store.load(baseline)
        except Exception as e:
            console.print(f"[bold red]Error loading baseline run '{baseline}': {e}[/bold red]")
            raise typer.Exit(code=1) from e

    config_path = Path(config) if config else None
    report = evaluate_gates(target_rec, config_path=config_path, baseline_run=base_rec)

    title = f"Quality Gate Evaluation — {run}"
    if baseline:
        title += f" (vs {baseline})"

    table = Table(title=title)
    table.add_column("Rule / Metric", style="cyan")
    table.add_column("Expected", justify="center")
    table.add_column("Actual Observed", justify="center")
    table.add_column("Status", justify="center")

    if report.passed:
        console.print(table)
        console.print(
            Panel(
                f"[bold green]✓ ALL QUALITY GATES PASSED[/bold green]\n"
                f"Total Rules Verified: {report.total_rules}\n"
                f"Gate Version: {report.gate_version}",
                title="[bold green]Gate Status: PASS[/bold green]",
            )
        )
    else:
        for v in report.violations:
            table.add_row(v.metric, v.expected, v.actual, "[bold red]FAIL[/bold red]")
        console.print(table)
        viol_bullets = "\n".join(
            f"• [bold]{v.metric}[/bold]: {v.message}" for v in report.violations
        )
        console.print(
            Panel(
                f"[bold red]❌ QUALITY GATE BREACH DETECTED[/bold red]\n"
                f"Rules Failed: {report.failed_rules}/{report.total_rules}\n\n" + viol_bullets,
                title="[bold red]Gate Status: BLOCKED[/bold red]",
            )
        )
        raise typer.Exit(code=1)


@app.command("verify-run")
def verify_run(
    run_id: str = typer.Argument(..., help="Run ID of the stored run to verify"),
    policy_path: str = typer.Option(
        "data/policy/unsecured_credit_policy.json",
        "--policy-path",
        help="Path to credit policy JSON file",
    ),
) -> None:
    """Verify authenticity and integrity of a stored run record against 5 rigorous checks."""
    from pathlib import Path

    settings = get_settings()
    store = RunStore(runs_dir=settings.runs_dir)

    try:
        record = store.load(run_id)
    except Exception as e:
        console.print(f"[bold red]❌ Stored run '{run_id}' not found.[/bold red]")
        raise typer.Exit(code=1) from e

    verifier = RunVerifier(policy_path=Path(policy_path))
    checks = verifier.verify_all(record)

    table = Table(title=f"Run Authenticity Verification — {run_id}")
    table.add_column("Authenticity Check", style="cyan")
    table.add_column("Status", justify="center")
    table.add_column("Details", style="dim")

    all_passed = True
    for c in checks:
        if c.passed:
            status_str = "[bold green]PASS[/bold green]"
        else:
            status_str = "[bold red]FAIL[/bold red]"
            all_passed = False
        table.add_row(c.name, status_str, c.detail)

    console.print(table)
    cached_count = sum(1 for t in record.traces if t.from_cache)
    console.print(f"[dim]Traces served from cache: {cached_count}/{len(record.traces)}[/dim]")

    if not all_passed:
        failed_count = sum(1 for c in checks if not c.passed)
        console.print(
            Panel(
                f"[bold red]❌ RUN AUTHENTICITY FAILED[/bold red]\n"
                f"{failed_count}/{len(checks)} check(s) failed.",
                title="[bold red]Verification Status: REJECTED[/bold red]",
            )
        )
        raise typer.Exit(code=1)

    console.print(
        Panel(
            "[bold green]✓ All 5 authenticity checks passed. Run record is authentic.[/bold green]",
            title="[bold green]Verification Status: VERIFIED[/bold green]",
        )
    )


@app.command("rescore")
def rescore_cmd(
    run_id: str = typer.Argument(..., help="Source run ID to recompute metrics from"),
    output_id: str = typer.Option(
        ..., "--output-id", help="Target run ID for the rescored output"
    ),
    dataset_dir: str = typer.Option(
        "data/golden/v1", "--dataset-dir", help="Path to golden dataset"
    ),
) -> None:
    """Recompute all benchmark metrics from stored traces without external model calls."""
    from pathlib import Path

    dataset_path = Path(dataset_dir)
    if not dataset_path.exists():
        console.print(f"[bold red]❌ Dataset directory not found: {dataset_path}[/bold red]")
        raise typer.Exit(code=1)

    settings = get_settings()
    store = RunStore(runs_dir=settings.runs_dir)
    try:
        source_record = store.load(run_id)
    except Exception as e:
        console.print(f"[bold red]❌ Could not load source run '{run_id}': {e}[/bold red]")
        raise typer.Exit(code=1) from e

    console.print(f"[bold cyan]Loading golden dataset from {dataset_path}...[/bold cyan]")
    golden_cases = load_golden_dataset(dataset_path)

    console.print(
        f"[bold]Rescoring {len(source_record.case_results)} cases from "
        f"'{run_id}' -> '{output_id}'...[/bold]"
    )
    results, summary = SuiteEvaluator.rescore_run(source_record, golden_cases)

    num_errored = len(source_record.errors)
    total_eval_cases = len(results) + num_errored
    passed_cases = summary.get("attribution", {}).get("counts", {}).get("no_error", 0)

    metadata = source_record.metadata.model_copy()
    metadata.run_id = output_id
    metadata.source_run_id = run_id
    metadata.timestamp = datetime.now(UTC)
    metadata.creditbench_git_sha = get_git_sha()
    metadata.total_cases = total_eval_cases
    metadata.passed_cases = passed_cases
    metadata.failed_cases = total_eval_cases - passed_cases
    metadata.errored_cases = num_errored

    unmapped_chunks: list[dict[str, Any]] = []
    for r in results:
        for c in r.e2e_trace.retrieved_chunks:
            if map_chunk_to_clause_id(c) is None:
                unmapped_chunks.append({
                    "caseId": r.case_id,
                    "id": c.id,
                    "title": c.title,
                })
    summary["unmapped_chunks"] = unmapped_chunks

    new_record = RunRecord(
        metadata=metadata,
        traces=source_record.traces,
        errors=source_record.errors,
        summary=summary,
        case_results=[r.model_dump(by_alias=True) for r in results],
        unmapped_chunks=unmapped_chunks,
    )

    report_md = generate_markdown_report(metadata, summary)
    report_html = generate_html_report(new_record)

    saved_path = store.save(new_record, report_markdown=report_md, report_html=report_html)
    console.print(f"[bold green]✓ Rescored run saved to {saved_path}[/bold green]")

    # Print summary table
    dec = summary.get("decision", {})
    ext = summary.get("extraction", {})
    ret = summary.get("retrieval", {})
    arith = summary.get("arithmetic", {})

    table = Table(title=f"CreditBench Rescored Summary — {output_id}")
    table.add_column("Headline Metric", style="cyan")
    table.add_column("Score (95% CI)", justify="center", style="green")

    acc_ci = dec.get("acceptable_accuracy_ci", {})
    table.add_row(
        "Decision Acceptable Accuracy",
        f"{dec.get('acceptable_accuracy', 0.0) * 100:.1f}% "
        f"[{acc_ci.get('low', 0) * 100:.1f}%, {acc_ci.get('high', 0) * 100:.1f}%]",
    )
    strict_ci = dec.get("strict_accuracy_ci", {})
    table.add_row(
        "Strict Decision Accuracy",
        f"{dec.get('strict_accuracy', 0.0) * 100:.1f}% "
        f"[{strict_ci.get('low', 0) * 100:.1f}%, {strict_ci.get('high', 0) * 100:.1f}%]",
    )
    ext_ci = ext.get("overall_accuracy_ci", {})
    table.add_row(
        "Extraction Exact Match",
        f"{ext.get('overall_accuracy', 0.0) * 100:.1f}% "
        f"[{ext_ci.get('low', 0) * 100:.1f}%, {ext_ci.get('high', 0) * 100:.1f}%]",
    )
    rec_ci = ret.get("recall_at_k_ci", {})
    table.add_row(
        "Retrieval Recall@4",
        f"{ret.get('recall_at_k', 0.0) * 100:.1f}% "
        f"[{rec_ci.get('low', 0) * 100:.1f}%, {rec_ci.get('high', 0) * 100:.1f}%]",
    )
    table.add_row(
        "Arithmetic Stated Share",
        f"{arith.get('stated_share', 0.0) * 100:.1f}%",
    )
    table.add_row(
        "Arithmetic Accuracy (Among Stated)",
        f"{arith.get('accuracy_among_stated', 0.0) * 100:.1f}%",
    )
    table.add_row(
        "Arithmetic Cannot Compute Share",
        f"{arith.get('cannot_compute_share', 0.0) * 100:.1f}%",
    )
    console.print(table)

    # Print per-case arithmetic table
    arith_table = Table(title=f"Per-Case Arithmetic Results — {output_id}")
    arith_table.add_column("Case ID", style="cyan")
    arith_table.add_column("Stated EMI", justify="right")
    arith_table.add_column("Oracle EMI", justify="right")
    arith_table.add_column("EMI Match", justify="center")
    arith_table.add_column("Stated FOIR", justify="right")
    arith_table.add_column("Oracle FOIR", justify="right")
    arith_table.add_column("FOIR Match", justify="center")

    for r in results:
        a = r.arithmetic
        semi_str = str(a.stated_emi) if a.stated_emi is not None else "-"
        sfoir_str = (
            f"{a.stated_foir}%"
            if isinstance(a.stated_foir, (int, float))
            else (str(a.stated_foir) if a.stated_foir else "-")
        )
        ofoir_str = f"{a.oracle_foir}%" if a.oracle_foir is not None else "-"
        emi_m_str = "[green]✓[/green]" if a.emi_match else "[red]✗[/red]"
        foir_m_str = "[green]✓[/green]" if a.foir_match else "[red]✗[/red]"
        arith_table.add_row(
            r.case_id,
            semi_str,
            str(a.oracle_emi),
            emi_m_str,
            sfoir_str,
            ofoir_str,
            foir_m_str,
        )
    console.print(arith_table)


@app.command("online-eval")
def online_eval_cmd(
    sample_size: int = typer.Option(
        20, "--sample-size", "-n", help="Number of production traces to evaluate"
    ),
    threshold: float = typer.Option(
        0.70, "--threshold", help="Minimum rolling triad average before alerting"
    ),
    lookback_hours: int = typer.Option(24, "--lookback-hours", help="Lookback window in hours"),
    mock: bool = typer.Option(
        False, "--mock", help="Use synthetic mock production traces instead of live Langfuse"
    ),
) -> None:
    """Pull production traces, score with reference-free RAG triad, and alert on quality drops."""
    settings = get_settings()

    async def _run() -> None:
        if mock:
            console.print("[bold red]" + "=" * 40 + "[/bold red]")
            console.print("[bold yellow on red] MOCK DATA — NOT A RESULT [/bold yellow on red]")
            console.print("[bold red]" + "=" * 40 + "[/bold red]")
            judge: JudgeClient = MockJudgeClient()
            client: LangfuseClientProtocol = MockLangfuseOnlineClient()
            write_scores = False
        else:
            if not settings.judge_api_key:
                console.print(
                    "[bold red]❌ GEMINI_API_KEY (or judge_api_key) is not configured. "
                    "Use --mock for synthetic testing.[/bold red]"
                )
                raise typer.Exit(code=1)
            if not (settings.langfuse_public_key and settings.langfuse_secret_key):
                console.print(
                    "[bold red]❌ Langfuse credentials are not configured (LANGFUSE_PUBLIC_KEY / "
                    "LANGFUSE_SECRET_KEY). Use --mock for synthetic testing.[/bold red]"
                )
                raise typer.Exit(code=1)
            judge = GeminiJudgeClient(api_key=settings.judge_api_key, model=settings.judge_model)
            client = LangfuseOnlineClient(
                public_key=settings.langfuse_public_key,
                secret_key=settings.langfuse_secret_key,
                host=settings.langfuse_host,
            )
            write_scores = True

        evaluator = OnlineEvaluator(
            langfuse_client=client,
            judge=judge,
            creditsense_url=settings.creditsense_url,
            eval_api_key=settings.eval_api_key,
            write_scores=write_scores,
        )

        console.print(
            f"[bold cyan]Running Continuous Online Evaluation on {sample_size} traces "
            f"(threshold: {threshold:.2f})...[/bold cyan]"
        )
        report = await evaluator.run(
            sample_size=sample_size,
            threshold=threshold,
            lookback_hours=lookback_hours,
        )

        table = Table(title="Production Online Evaluation Summary")
        table.add_column("Metric", style="cyan")
        table.add_column("Score", justify="center", style="bold")
        table.add_column("Target Threshold", justify="center")
        table.add_column("Status", justify="center")

        def status_str(val: float, target: float) -> str:
            return "[green]HEALTHY[/green]" if val >= target else "[bold red]DEGRADED[/bold red]"

        table.add_row(
            "Context Relevance",
            f"{report.mean_context_relevance:.2f}",
            f">= {threshold:.2f}",
            status_str(report.mean_context_relevance, threshold),
        )
        table.add_row(
            "Groundedness",
            f"{report.mean_groundedness:.2f}",
            f">= {threshold:.2f}",
            status_str(report.mean_groundedness, threshold),
        )
        table.add_row(
            "Answer Relevance",
            f"{report.mean_answer_relevance:.2f}",
            f">= {threshold:.2f}",
            status_str(report.mean_answer_relevance, threshold),
        )
        table.add_row(
            "Rolling RAG Triad Average",
            f"{report.rolling_triad_average:.2f}",
            f">= {threshold:.2f}",
            status_str(report.rolling_triad_average, threshold),
        )

        if report.human_agreement_rate is not None:
            agree_pct = f"{report.human_agreement_rate * 100:.1f}%"
            agree_status = (
                "[green]ALIGNED[/green]"
                if report.human_agreement_rate >= 0.80
                else "[yellow]ATTENTION[/yellow]"
            )
            table.add_row(
                "Human Underwriting Agreement (agreedWithAi)",
                agree_pct,
                ">= 80.0%",
                agree_status,
            )

        console.print(table)

        if not report.passed:
            alert_header = (
                "[bold red]❌ QUALITY ALERT: Quality dropped below threshold![/bold red]\n"
            )
            console.print(
                Panel(
                    f"{alert_header}{report.alert_message}",
                    title="[bold red]Online Evaluation: ALERT[/bold red]",
                )
            )
            raise typer.Exit(code=1)
        else:
            console.print(
                "[bold green]✓ Online evaluation quality within acceptable limits.[/bold green]"
            )

    asyncio.run(_run())


@app.command()
def version() -> None:
    """Print CreditBench version."""
    console.print(f"CreditBench v{__version__}")


if __name__ == "__main__":
    app()
