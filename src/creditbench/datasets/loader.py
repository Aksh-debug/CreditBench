"""Dataset loader, serializer, manifest validator, and review exporter."""

import hashlib
import json
import random
from pathlib import Path
from typing import Any

from creditbench.exceptions import CreditBenchError
from creditbench.models import CaseCategory, GoldenCase
from creditbench.oracle.calculator import calculate_foir, calculate_monthly_emi


def compute_file_sha256(file_path: Path) -> str:
    """Compute the SHA-256 hash of a file."""
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def save_golden_dataset(
    cases: list[GoldenCase],
    dataset_dir: Path,
    version: str = "v1",
    seed: int = 42,
) -> Path:
    """Save golden dataset to cases.jsonl and generate manifest.json."""
    dataset_dir.mkdir(parents=True, exist_ok=True)
    cases_file = dataset_dir / "cases.jsonl"
    manifest_file = dataset_dir / "manifest.json"

    # 1. Write cases.jsonl
    with open(cases_file, "w", encoding="utf-8") as f:
        for case in cases:
            line = json.dumps(case.model_dump(by_alias=True, mode="json"))
            f.write(line + "\n")

    # 2. Compute Content Hash & Stratum Distribution
    content_hash = compute_file_sha256(cases_file)
    distribution: dict[str, int] = {}
    recommendations: dict[str, int] = {}

    for c in cases:
        distribution[c.category.value] = distribution.get(c.category.value, 0) + 1
        strictest_str = c.strictest_recommendation.value
        recommendations[strictest_str] = recommendations.get(strictest_str, 0) + 1

    manifest_data: dict[str, Any] = {
        "version": version,
        "contentSha256": content_hash,
        "totalCases": len(cases),
        "generatorSeed": seed,
        "stratumDistribution": distribution,
        "recommendationDistribution": recommendations,
    }

    with open(manifest_file, "w", encoding="utf-8") as f:
        json.dump(manifest_data, f, indent=2)

    return cases_file


def load_golden_dataset(dataset_dir: Path) -> list[GoldenCase]:
    """Load golden dataset from cases.jsonl and verify its integrity against manifest.json."""
    cases_file = dataset_dir / "cases.jsonl"
    manifest_file = dataset_dir / "manifest.json"

    if not cases_file.exists():
        raise CreditBenchError(f"Dataset file not found: {cases_file}")
    if not manifest_file.exists():
        raise CreditBenchError(f"Dataset manifest not found: {manifest_file}")

    with open(manifest_file, encoding="utf-8") as f:
        manifest = json.load(f)

    actual_hash = compute_file_sha256(cases_file)
    expected_hash = manifest.get("contentSha256")
    if actual_hash != expected_hash:
        raise CreditBenchError(
            f"Dataset content hash mismatch! Expected: {expected_hash}, Actual: {actual_hash}"
        )

    cases: list[GoldenCase] = []
    with open(cases_file, encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                data = json.loads(line)
                case = GoldenCase.model_validate(data)
                cases.append(case)
            except Exception as e:
                raise CreditBenchError(f"Failed parsing case on line {line_num}: {e}") from e

    return cases


def load_case_ids_file(path: Path) -> list[str]:
    """Read ordered case IDs from a text file (ignoring blank lines and # comments)."""
    if not path.is_file():
        raise CreditBenchError(f"Case IDs file not found: {path}")
    ids: list[str] = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            ids.append(stripped)
    if not ids:
        raise CreditBenchError(f"No case IDs found in {path}")
    return ids


def select_cases_by_ids(golden_cases: list[GoldenCase], case_ids_file: Path) -> list[GoldenCase]:
    """Filter and order golden_cases strictly matching the IDs in case_ids_file."""
    ids = load_case_ids_file(case_ids_file)
    by_id = {c.case_id: c for c in golden_cases}
    missing = [cid for cid in ids if cid not in by_id]
    if missing:
        raise CreditBenchError(f"Unknown case IDs in {case_ids_file}: {missing[:5]}")
    return [by_id[cid] for cid in ids]


def export_review_sample(
    cases: list[GoldenCase],
    output_path: Path,
    sample_size: int = 30,
    seed: int = 42,
) -> None:
    """Export a balanced random sample of cases to Markdown for human label inspection."""
    rand = random.Random(seed)

    # Stratified sampling: draw proportionately from each category
    by_category: dict[CaseCategory, list[GoldenCase]] = {}
    for c in cases:
        by_category.setdefault(c.category, []).append(c)

    sampled: list[GoldenCase] = []
    per_cat = max(1, sample_size // len(by_category))
    for _cat, cat_cases in by_category.items():
        chosen = rand.sample(cat_cases, min(per_cat, len(cat_cases)))
        sampled.extend(chosen)

    # Fill remainder if any
    while len(sampled) < sample_size and len(sampled) < len(cases):
        remaining = [c for c in cases if c not in sampled]
        if not remaining:
            break
        sampled.append(rand.choice(remaining))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("# CreditBench Golden Dataset — Human Review Sheet (30-Case Sample)\n\n")
        f.write(
            "Please review each case below to verify that the generated document figures, "
            "oracle labels, and applicable policy clauses are accurate.\n\n"
        )
        table_hdr = (
            "| Case ID | Category | Applicant | Income | Oblig. | "
            "Score | Bounces | EMI | FOIR | Decision | Decisive Clauses | Reason |\n"
        )
        f.write(table_hdr)
        f.write(
            "| :--- | :--- | :--- | :--- | :--- | :--- | "
            ":--- | :--- | :--- | :--- | :--- | :--- |\n"
        )

        for c in sampled:
            ge = c.gold_extracted
            income_str = f"₹{ge.monthly_income:,}" if ge.monthly_income else "Missing"
            has_oblig = ge.monthly_obligations is not None
            oblig_str = f"₹{ge.monthly_obligations:,}" if has_oblig else "Missing"
            score_str = str(ge.credit_score) if ge.credit_score is not None else "Missing"
            bounces_str = (
                str(ge.bounced_payments) if ge.bounced_payments is not None else "Missing"
            )

            emi = calculate_monthly_emi(
                c.application.amount_requested, c.application.tenure_months
            )
            emi_str = f"₹{emi:,}"
            foir_val = calculate_foir(
                ge.monthly_obligations or 0, emi, ge.monthly_income
            )
            foir_str = f"{foir_val:.1f}%" if foir_val is not None else "N/A"

            decisive_str = (
                ", ".join(c.decisive_clause_ids)
                if c.decisive_clause_ids
                else ", ".join(c.gold_clause_ids[:2])
            )
            reason_str = c.notes.replace("\n", " ").strip()

            f.write(
                f"| **{c.case_id}** | {c.category.value} | {c.application.applicant_name} | "
                f"{income_str} | {oblig_str} | {score_str} | {bounces_str} | "
                f"{emi_str} | {foir_str} | `{c.strictest_recommendation.value}` | "
                f"{decisive_str} | {reason_str} |\n"
            )

        f.write("\n---\n\n## Detailed Case Breakdown\n\n")
        for i, c in enumerate(sampled, 1):
            f.write(f"### {i}. Case `{c.case_id}` ({c.category.value.upper()})\n\n")
            f.write(f"- **Applicant**: {c.application.applicant_name}\n")
            f.write(
                f"- **Requested Loan**: ₹{c.application.amount_requested:,} "
                f"over {c.application.tenure_months} months\n"
            )
            f.write(f"- **Strictest Recommendation**: `{c.strictest_recommendation.value}`\n")
            acc_str = ", ".join(r.value for r in c.acceptable_recommendations)
            f.write(f"- **Acceptable Recommendations**: `{acc_str}`\n")
            f.write(f"- **Triggered Clause IDs**: `{', '.join(c.gold_clause_ids)}`\n")
            f.write(f"- **Notes / Rationale**: {c.notes}\n\n")
            f.write("#### Attached Synthetic Documents\n")
            for doc in c.documents:
                f.write(
                    f"**[{doc.type.value}] {doc.file_name}**\n"
                    f"```text\n{doc.raw_text.strip()}\n```\n\n"
                )
            f.write("---\n\n")
