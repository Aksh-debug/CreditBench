"""Policy chunk and clause mapping utilities for CreditBench."""

from __future__ import annotations

import functools
import json
import re
from pathlib import Path
from typing import Any

from creditbench.exceptions import CreditBenchError
from creditbench.models import RetrievedChunkData

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_POLICY_PATH = PROJECT_ROOT / "data" / "policy" / "unsecured_credit_policy.json"

BRACKETED_PREFIX_PATTERN = re.compile(r"^\[([A-Za-z0-9_\-]+)\]\s*(.*)$")


@functools.lru_cache(maxsize=4)
def load_policy_reference_map(
    policy_path: Path | str | None = None,
) -> tuple[dict[str, str], dict[str, str]]:
    """Load known policy clause IDs and mappings.

    Returns:
        tuple of:
          - clause_to_title: dict mapping canonical uppercase clause ID -> title
          - title_to_clause: dict mapping normalized title -> clause ID

    Raises:
        CreditBenchError: If the policy file is missing or unreadable.
    """
    if policy_path is None:
        path = DEFAULT_POLICY_PATH
    else:
        path = Path(policy_path)
        if not path.is_absolute():
            path = PROJECT_ROOT / path

    if not path.is_file():
        raise CreditBenchError(f"Policy reference file not found at '{path}'")

    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        raise CreditBenchError(f"Failed to read policy reference file '{path}': {e}") from e

    clause_to_title: dict[str, str] = {}
    title_to_clause: dict[str, str] = {}

    if isinstance(data, list):
        for item in data:
            if isinstance(item, dict):
                cid = str(item.get("clause_id") or item.get("id") or "").strip().upper()
                title = str(item.get("title") or "").strip()
                if cid:
                    clause_to_title[cid] = title
                    if title:
                        title_to_clause[title.strip().lower()] = cid
                        # Also map without bracketed prefix if title itself contains one
                        clean_title = re.sub(r"^\[[^\]]+\]\s*", "", title).strip().lower()
                        title_to_clause[clean_title] = cid

    return clause_to_title, title_to_clause


def map_chunk_to_clause_id(
    chunk: RetrievedChunkData | dict[str, Any] | str,
    policy_path: Path | str | None = None,
) -> str | None:
    """Map a retrieved chunk (or chunk title / id) to its canonical policy clause ID.

    Mapping strategy per requirements:
    1. Check for bracketed prefix in title: e.g. '[POL-BANK-001] ...' -> 'POL-BANK-001'.
       Confirm it exists in the known policy.
    2. Fall back to matching the full title against data/policy/unsecured_credit_policy.json.
    3. Check if chunk ID itself is a known clause ID (e.g. from fixtures).
    4. Return None if unmapped.
    """
    clause_to_title, title_to_clause = load_policy_reference_map(policy_path)

    title = ""
    chunk_id = ""

    if isinstance(chunk, str):
        title = chunk.strip()
        chunk_id = chunk.strip()
    elif isinstance(chunk, RetrievedChunkData):
        title = (chunk.title or "").strip()
        chunk_id = (chunk.id or "").strip()
    elif isinstance(chunk, dict):
        title = str(chunk.get("title") or "").strip()
        chunk_id = str(chunk.get("id") or "").strip()

    # 1. Bracketed prefix in title: e.g. "[POL-BANK-001] Banking conduct..."
    m = BRACKETED_PREFIX_PATTERN.match(title)
    if m:
        candidate_cid = m.group(1).upper()
        if not clause_to_title or candidate_cid in clause_to_title:
            return candidate_cid

    # 2. Fall back to matching full title against policy
    clean_title = re.sub(r"^\[[^\]]+\]\s*", "", title).strip().lower()
    if clean_title in title_to_clause:
        return title_to_clause[clean_title]
    if title.lower() in title_to_clause:
        return title_to_clause[title.lower()]

    # 3. Check if chunk_id itself is a known clause ID
    if chunk_id.upper() in clause_to_title:
        return chunk_id.upper()

    return None
