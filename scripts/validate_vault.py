#!/usr/bin/env python3
"""Validate the PM harness.

Checks:
- relative Markdown links and anchors resolve
- frontmatter parses
- artifact IDs are unique and match filenames
- artifact notes have project, type, status, and a real calendar updated date
- approved compliance scopes have a named owner, data classification, and jurisdiction
- the live compliance gate is visibly open when it is still draft
- accepted decisions with an overdue review are reported
- product templates contain no unresolved [FILL] markers
- live evidence rows do not cite a template as a source
- live PRDs have a linked opportunity, decision, experiment, baseline, challenge, and evidence
- accepted decisions have a named human approver and approval date
- a draft compliance scope blocks PHI-tagged live notes
- typed evidence entries are well formed and count primary vs inferred sources
- stale live artifacts are reported by type

The validator does not judge product quality. It only checks the contract the
vault depends on. Warnings are informational; errors exit 1.

Usage:
    python3 scripts/validate_vault.py [vault-root]
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import urllib.parse
from collections import defaultdict
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover - reported in main()
    yaml = None

LINK_RE = re.compile(r"!?\[([^\]]*)\]\(([^)]+)\)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
ID_IN_NAME_RE = re.compile(r"^([A-Z]+(?:-[A-Z]+)?-\d{3,4}(?:-\d{2})?)")
CONTENT_DIR_RE = re.compile(r"^(?:0\d|1[01])-")


def slugify(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^\w\s-]", "", value)
    return re.sub(r"\s+", "-", value).strip("-")


def strip_code(line: str) -> str:
    return re.sub(r"`[^`]*`", "", line)


def read_frontmatter(path: Path) -> tuple[dict, str]:
    text = path.read_text(errors="ignore")
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---", 4)
    if end == -1:
        return {}, text
    raw = text[4:end]
    try:
        data = yaml.safe_load(raw) or {}
    except yaml.YAMLError as exc:
        raise ValueError(f"YAML error: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("frontmatter is not a mapping")
    return data, text


def is_content_note(path: Path, root: Path) -> bool:
    try:
        rel = path.relative_to(root)
    except ValueError:
        return False
    return any(CONTENT_DIR_RE.match(part) for part in rel.parts[:-1])


def is_exempt(path: Path, root: Path) -> bool:
    """Examples and templates are illustrative; they are not live artifacts."""
    try:
        rel = path.relative_to(root)
    except ValueError:
        return False
    if "examples" in path.parts or "examples" in rel.parts:
        return True
    if "evals" in path.parts or "evals" in rel.parts:
        return True
    return "99-Playbook" in rel.parts and "Templates" in rel.parts


def resolve_reference(root: Path, note: Path, value: object, expected_type: str) -> tuple[Path | None, str]:
    """Resolve a quoted link or plain ID to a note of the expected type."""
    raw = str(value or "").strip()
    if not raw:
        return None, "missing reference"
    match = LINK_RE.search(raw)
    target = match.group(2).strip() if match else raw
    target = target.strip("<>").split("#", 1)[0]
    candidates: list[Path] = []
    if target and not target.startswith(("http://", "https://")):
        candidates.append((note.parent / target).resolve())
    # Plain IDs and bare filenames are resolved against the vault.
    id_match = re.search(r"[A-Z]+(?:-[A-Z]+)?-\d{3,4}(?:-\d{2})?", target)
    ids = {id_match.group(0)} if id_match else set()
    ids.add(target)
    for candidate in root.rglob("*.md"):
        try:
            data, _ = read_frontmatter(candidate)
        except ValueError:
            continue
        if str(data.get("id", "")) in ids or candidate.name in ids:
            candidates.append(candidate)
            break
    for candidate in candidates:
        if not candidate.exists() or candidate.suffix.lower() != ".md":
            continue
        try:
            data, _ = read_frontmatter(candidate)
        except ValueError:
            continue
        if data.get("type") == expected_type:
            return candidate, ""
    return None, f"does not resolve to a {expected_type} note"


def collect_links(path: Path) -> list[str]:
    links: list[str] = []
    in_fence = False
    for line in path.read_text(errors="ignore").splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        for match in LINK_RE.finditer(strip_code(line)):
            links.append(match.group(2).strip())
    return links


def check_links(root: Path, files: list[Path]) -> tuple[list[str], list[str], dict[Path, int]]:
    errors: list[str] = []
    warnings: list[str] = []
    inbound: dict[Path, int] = defaultdict(int)
    headings_by_file: dict[Path, set[str]] = {}

    for path in files:
        headings: set[str] = set()
        for line in path.read_text(errors="ignore").splitlines():
            match = HEADING_RE.match(line)
            if match:
                headings.add(slugify(match.group(2)))
        headings_by_file[path] = headings

    for path in files:
        for raw in collect_links(path):
            if raw.startswith(("http://", "https://", "mailto:", "tel:", "#")):
                continue
            target, _, anchor = raw.partition("#")
            target = urllib.parse.unquote(target).strip().strip("<>")
            if not target:
                target_path = path
            else:
                target_path = (path.parent / target).resolve()
            if not target_path.exists():
                errors.append(f"{path}: missing link target: {raw}")
                continue
            if target_path.is_file() and target_path.suffix.lower() == ".md":
                inbound[target_path] += 1
                if anchor:
                    anchor = urllib.parse.unquote(anchor).strip()
                    headings = headings_by_file.get(target_path, set())
                    if not headings:
                        for line in target_path.read_text(errors="ignore").splitlines():
                            match = HEADING_RE.match(line)
                            if match:
                                headings.add(slugify(match.group(2)))
                        headings_by_file[target_path] = headings
                    if anchor not in headings:
                        errors.append(f"{path}: missing anchor #{anchor} in {target_path}")
    return errors, warnings, inbound


def check_frontmatter(root: Path, files: list[Path]) -> tuple[list[str], list[str], dict[str, list[Path]]]:
    errors: list[str] = []
    warnings: list[str] = []
    ids: dict[str, list[Path]] = defaultdict(list)
    today = dt.date.today()

    for path in files:
        try:
            data, _ = read_frontmatter(path)
        except ValueError as exc:
            errors.append(f"{path}: {exc}")
            continue
        if not data:
            continue
        note_id = data.get("id")
        if note_id:
            ids[str(note_id)].append(path)
            filename_match = ID_IN_NAME_RE.match(path.name)
            if not filename_match:
                errors.append(f"{path}: artifact id {note_id!r} is not encoded in the filename")
            elif filename_match.group(1) != str(note_id):
                errors.append(
                    f"{path}: frontmatter id {note_id!r} does not match filename id "
                    f"{filename_match.group(1)!r}"
                )
            if not data.get("type"):
                errors.append(f"{path}: artifact with id {note_id!r} has no type")
            if not data.get("project"):
                errors.append(f"{path}: artifact with id {note_id!r} has no project marker")
            if data.get("type") != "feedback" and not data.get("status"):
                errors.append(f"{path}: artifact with id {note_id!r} has no status")
            updated = data.get("updated")
            if not updated:
                errors.append(f"{path}: artifact with id {note_id!r} has no updated date")
            elif isinstance(updated, dt.date):
                pass
            elif isinstance(updated, str):
                try:
                    dt.date.fromisoformat(updated)
                except ValueError:
                    errors.append(f"{path}: updated is not a real YYYY-MM-DD date: {updated!r}")
            else:
                errors.append(f"{path}: updated is not YYYY-MM-DD: {updated!r}")
        if data.get("type") == "decision" and data.get("status") == "accepted":
            review_date = data.get("review_date")
            actual = data.get("actual_outcome")
            if review_date and (actual is None or str(actual).strip().lower() == "pending"):
                try:
                    if dt.date.fromisoformat(str(review_date)) < today:
                        warnings.append(f"{path}: accepted decision review is overdue ({review_date})")
                except ValueError:
                    errors.append(f"{path}: invalid review_date {review_date!r}")
        if data.get("type") == "compliance-scope":
            status = str(data.get("status", ""))
            if status == "draft" and "99-Playbook/Templates" not in path.as_posix():
                warnings.append(f"{path}: compliance gate is open (status: draft)")
            if status in {"approved", "active"}:
                owner = str(data.get("owner", "")).strip()
                if not owner or owner.lower() in {"unassigned", "unknown", "unsure", "tbd", "todo"} or "[FILL" in owner:
                    errors.append(f"{path}: approved compliance scope has no named owner")
                classification = str(data.get("data_classification", "")).strip()
                if not classification or classification.lower() in {"unknown", "unsure", "tbd", "todo"} or "[FILL" in classification:
                    errors.append(f"{path}: approved compliance scope has no data classification")
                jurisdiction = str(data.get("jurisdiction", "")).strip()
                if not jurisdiction or jurisdiction.lower() in {"unknown", "unsure", "none", "tbd", "todo"} or "[FILL" in jurisdiction:
                    errors.append(f"{path}: approved compliance scope has no jurisdiction")
    return errors, warnings, ids


def check_product_templates(root: Path, files: list[Path]) -> list[str]:
    errors: list[str] = []
    for path in files:
        if "99-Playbook/Templates" not in path.as_posix():
            continue
        if "Operating-Models" in path.as_posix() or "Compliance" in path.as_posix():
            continue
        if path.name in {"_Templates.md", "Dashboard-Example.md"}:
            continue
        text = path.read_text(errors="ignore")
        if "[FILL" in text:
            errors.append(f"{path}: product template still contains an unresolved [FILL] marker")
    return errors


def check_template_evidence(root: Path, files: list[Path]) -> list[str]:
    """Reject live notes that cite a template as evidence."""
    errors: list[str] = []
    for path in files:
        if not is_content_note(path, root):
            continue
        try:
            data, text = read_frontmatter(path)
        except ValueError:
            continue
        if is_exempt(path, root):
            continue
        in_evidence = False
        for line in text.splitlines():
            if re.match(r"^##\s+Evidence\b", line, re.IGNORECASE):
                in_evidence = True
                continue
            if in_evidence and re.match(r"^##\s+", line):
                in_evidence = False
            if not in_evidence:
                continue
            for match in LINK_RE.finditer(strip_code(line)):
                target = match.group(2).strip()
                if "Templates/" in target:
                    errors.append(
                        f"{path}: evidence row links to a template: {target} "
                        "(use a live RESEARCH-, PROB-, or OPP- note)"
                    )
    return errors


EVIDENCE_TYPES = {"interview", "dataset", "document", "agent-inferred"}
EVIDENCE_STRENGTHS = {"weak", "medium", "strong"}
STALENESS_DAYS = {
    "prd": 90,
    "decision": 30,
    "opportunity": 60,
    "problem": 90,
    "research": 365,
    "experiment": 30,
    "release": 90,
    "review": 365,
}


def _nonempty(value: object) -> bool:
    text = str(value or "").strip().lower()
    return bool(text) and text not in {"unknown", "none", "tbd", "todo", "unassigned", "unresolved", "pending", "[fill"}


def _evidence_rows(text: str) -> list[str]:
    """Return non-empty rows from the first ## Evidence table."""
    rows: list[str] = []
    in_evidence = False
    for line in text.splitlines():
        if re.match(r"^##\s+Evidence\b", line, re.IGNORECASE):
            in_evidence = True
            continue
        if in_evidence and re.match(r"^##\s+", line):
            break
        if in_evidence and line.strip().startswith("|"):
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if not cells or not any(cells) or all(set(cell) <= set("-: ") for cell in cells):
                continue
            header_words = {"type", "source", "date", "says what", "strength", "pointer", "quote"}
            if any(cell.lower() in header_words for cell in cells):
                continue
            rows.append(line)
    return rows


def _primary_evidence(evidence: object) -> list[dict]:
    if not isinstance(evidence, list):
        return []
    return [
        item
        for item in evidence
        if isinstance(item, dict)
        and str(item.get("source_type", "")).strip().lower() != "agent-inferred"
    ]


def check_prd_gate(root: Path, files: list[Path]) -> list[str]:
    errors: list[str] = []
    for path in files:
        if not is_content_note(path, root) or is_exempt(path, root):
            continue
        try:
            data, text = read_frontmatter(path)
        except ValueError:
            continue
        if data.get("type") != "prd":
            continue
        for field, expected in (
            ("opportunity", "opportunity"),
            ("decision", "decision"),
            ("experiment", "experiment"),
        ):
            resolved, reason = resolve_reference(root, path, data.get(field), expected)
            if resolved is None:
                errors.append(f"{path}: PRD gate: {field} {reason}")
            elif expected == "experiment":
                experiment_data, _ = read_frontmatter(resolved)
                if str(experiment_data.get("status", "")).strip().lower() not in {"completed", "passed"}:
                    errors.append(
                        f"{path}: PRD gate: linked experiment is not completed "
                        f"({experiment_data.get('status', 'missing')})"
                    )
        if not _nonempty(data.get("baseline_metric")):
            errors.append(f"{path}: PRD gate: missing or unresolved baseline_metric")
        if not re.search(r"^##\s+(Adversarial )?Challenge\b", text, re.MULTILINE | re.IGNORECASE):
            errors.append(f"{path}: PRD gate: no Challenge section")
        if not _evidence_rows(text):
            errors.append(f"{path}: PRD gate: no Evidence table rows")
        evidence = data.get("evidence")
        if not isinstance(evidence, list) or not evidence:
            errors.append(f"{path}: PRD gate: missing evidence key")
        elif not _primary_evidence(evidence):
            errors.append(f"{path}: PRD gate: evidence is agent-inferred only")
    return errors


def _approvers(root: Path) -> tuple[set[str], str | None]:
    path = root / "05-Decisions" / "approvers.yaml"
    if not path.exists():
        return set(), "approvers.yaml is missing"
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        return set(), f"approvers.yaml is invalid: {exc}"
    values = data.get("approvers") if isinstance(data, dict) else data
    if not isinstance(values, list):
        return set(), "approvers.yaml must contain an approvers list"
    allowed: set[str] = set()
    for item in values:
        if isinstance(item, str):
            allowed.add(item.strip())
        elif isinstance(item, dict):
            for key in ("id", "name", "email"):
                if item.get(key):
                    allowed.add(str(item[key]).strip())
    return allowed, None


def _approval_rows(root: Path) -> list[list[str]]:
    path = root / "05-Decisions" / "_Approvals.md"
    if not path.exists():
        return []
    rows: list[list[str]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if not cells or all(set(cell) <= set("-: ") for cell in cells):
            continue
        if any(cell.lower() in {"date", "decision", "approved by", "decision status", "commit"} for cell in cells):
            continue
        rows.append(cells)
    return rows


def check_decision_approval(root: Path, files: list[Path]) -> list[str]:
    errors: list[str] = []
    allowed, allow_error = _approvers(root)
    approval_rows = _approval_rows(root)
    for path in files:
        if not is_content_note(path, root) or is_exempt(path, root):
            continue
        try:
            data, _ = read_frontmatter(path)
        except ValueError:
            continue
        if data.get("type") != "decision" or data.get("status") != "accepted":
            continue
        approver = str(data.get("approved_by", "")).strip()
        if allow_error:
            errors.append(f"{path}: {allow_error}")
        elif not approver or approver not in allowed:
            errors.append(f"{path}: approved_by is not in 05-Decisions/approvers.yaml")
        approved_at = data.get("approved_at")
        if not approved_at:
            errors.append(f"{path}: accepted decision has no approved_at date")
            continue
        try:
            dt.date.fromisoformat(str(approved_at))
        except ValueError:
            errors.append(f"{path}: approved_at is not a real YYYY-MM-DD date")
            continue
        decision_id = str(data.get("id", "")).strip()
        matched = any(
            any(decision_id and decision_id in cell for cell in row)
            and any(approver == cell or approver in cell for cell in row)
            and any(str(approved_at) in cell for cell in row)
            for row in approval_rows
        )
        if not matched:
            errors.append(f"{path}: accepted decision has no matching row in 05-Decisions/_Approvals.md")
    return errors


def check_example_flags(root: Path, files: list[Path]) -> list[str]:
    errors: list[str] = []
    for path in files:
        if not is_content_note(path, root) or is_exempt(path, root):
            continue
        try:
            data, _ = read_frontmatter(path)
        except ValueError:
            continue
        if data.get("example") is True and data.get("type") in {
            "prd", "decision", "opportunity", "problem", "experiment", "research",
        }:
            errors.append(f"{path}: example: true is not allowed in a live folder")
    return errors


def check_phi_tripwire(root: Path, files: list[Path]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    ssn = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
    mrn = re.compile(r"\bMRN(?:[\s:#-]*[A-Z0-9-]{3,})?\b", re.IGNORECASE)
    dob = re.compile(r"\b(?:DOB|date of birth)\b|\b(?:0?[1-9]|1[0-2])[/-](?:0?[1-9]|[12]\d|3[01])[/-](?:19|20)\d{2}\b", re.IGNORECASE)
    phone = re.compile(r"\b\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}\b")
    for path in files:
        if not is_content_note(path, root) or is_exempt(path, root):
            continue
        text = path.read_text(errors="ignore")
        if ssn.search(text) or mrn.search(text):
            errors.append(f"{path}: PHI-shaped identifier detected (SSN/MRN); this vault is no-PHI")
        if dob.search(text) or phone.search(text):
            warnings.append(f"{path}: possible PHI-shaped date/phone; confirm the note is not patient data")
    return errors, warnings


def check_phi_gate(root: Path, files: list[Path]) -> list[str]:
    errors: list[str] = []
    draft_scopes = []
    for path in files:
        try:
            data, _ = read_frontmatter(path)
        except ValueError:
            continue
        if (
            data.get("type") == "compliance-scope"
            and data.get("status") == "draft"
            and data.get("example") is not True
            and "99-Playbook/Templates" not in path.as_posix()
        ):
            draft_scopes.append(path)
    if not draft_scopes:
        return errors
    for path in files:
        if path in draft_scopes or not is_content_note(path, root):
            continue
        try:
            data, _ = read_frontmatter(path)
        except ValueError:
            continue
        flagged = data.get("phi") is True
        classification = str(data.get("data_classification", "")).strip().lower()
        if flagged or classification in {"phi", "ephi", "pii"}:
            errors.append(
                f"{path}: PHI-tagged note exists while a compliance scope is draft "
                "(resolve the scope or remove the data)"
            )
    return errors


def check_evidence_provenance(root: Path, files: list[Path]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    for path in files:
        if not is_content_note(path, root):
            continue
        try:
            data, _ = read_frontmatter(path)
        except ValueError:
            continue
        if is_exempt(path, root):
            continue
        items = data.get("evidence")
        if items is None:
            continue
        if not isinstance(items, list):
            errors.append(f"{path}: evidence must be a YAML list")
            continue
        primary = 0
        for index, item in enumerate(items, 1):
            if not isinstance(item, dict):
                errors.append(f"{path}: evidence item {index} is not a mapping")
                continue
            source_type = str(item.get("source_type", "")).strip().lower()
            if source_type not in EVIDENCE_TYPES:
                errors.append(f"{path}: evidence item {index} has invalid source_type")
            if not str(item.get("pointer", "")).strip():
                errors.append(f"{path}: evidence item {index} has no pointer")
            strength = str(item.get("strength", "")).strip().lower()
            if strength not in EVIDENCE_STRENGTHS:
                errors.append(f"{path}: evidence item {index} has invalid strength")
            observed = item.get("date")
            try:
                dt.date.fromisoformat(str(observed))
            except ValueError:
                errors.append(f"{path}: evidence item {index} has invalid date")
            if source_type == "interview" and item.get("quote"):
                transcript = item.get("transcript")
                if not transcript:
                    errors.append(f"{path}: evidence item {index} quote has no transcript")
                else:
                    candidate = (path.parent / str(transcript)).resolve()
                    if not candidate.exists():
                        errors.append(f"{path}: evidence item {index} transcript does not exist: {transcript}")
                    elif str(item["quote"]) not in candidate.read_text(errors="ignore"):
                        errors.append(f"{path}: evidence item {index} quote not found in transcript")
            if source_type and source_type != "agent-inferred":
                primary += 1
        if primary:
            warnings.append(f"{path}: evidence {primary} primary, {len(items) - primary} agent-inferred")
        else:
            warnings.append(f"{path}: evidence has no primary source; it cannot support a gate")
    return errors, warnings


def check_staleness(root: Path, files: list[Path]) -> list[str]:
    warnings: list[str] = []
    today = dt.date.today()
    for path in files:
        if not is_content_note(path, root):
            continue
        try:
            data, _ = read_frontmatter(path)
        except ValueError:
            continue
        if is_exempt(path, root):
            continue
        artifact_type = str(data.get("type", "")).strip().lower()
        limit = STALENESS_DAYS.get(artifact_type)
        if not limit:
            continue
        updated = data.get("updated")
        try:
            observed = dt.date.fromisoformat(str(updated))
        except (TypeError, ValueError):
            continue
        age = (today - observed).days
        if age > limit:
            warnings.append(f"{path}: {artifact_type} is {age} days old (threshold {limit})")
    return warnings


def check_orphans(root: Path, files: list[Path], inbound: dict[Path, int]) -> list[str]:
    warnings: list[str] = []
    for path in files:
        if not is_content_note(path, root):
            continue
        try:
            data, _ = read_frontmatter(path)
        except ValueError:
            continue
        if not data.get("type"):
            continue
        if path.name.startswith("_") or path.name in {"README.md", "Dashboard.md"}:
            continue
        if inbound.get(path, 0) == 0:
            warnings.append(f"{path}: no inbound Markdown link (orphan candidate)")
    return warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate the PM harness")
    parser.add_argument("root", nargs="?", default=".", help="vault root")
    parser.add_argument("--json", action="store_true", help="print JSON")
    args = parser.parse_args()

    if yaml is None:
        print(
            "PyYAML is required. Run: python3 -m pip install -r scripts/requirements.txt",
            file=sys.stderr,
        )
        return 2

    root = Path(args.root).expanduser().resolve()
    if not root.exists():
        print(f"Vault not found: {root}", file=sys.stderr)
        return 2

    files = sorted(
        p
        for p in root.rglob("*.md")
        if ".git" not in p.parts
        and ".obsidian" not in p.parts
        and "evals" not in p.parts
        and not ((root / "examples").is_dir() and "examples" in p.parts)
    )
    link_errors, link_warnings, inbound = check_links(root, files)
    fm_errors, fm_warnings, ids = check_frontmatter(root, files)
    template_errors = check_product_templates(root, files)
    evidence_errors = check_template_evidence(root, files)
    prd_errors = check_prd_gate(root, files)
    approval_errors = check_decision_approval(root, files)
    example_errors = check_example_flags(root, files)
    phi_errors = check_phi_gate(root, files)
    phi_tripwire_errors, phi_tripwire_warnings = check_phi_tripwire(root, files)
    provenance_errors, provenance_warnings = check_evidence_provenance(root, files)
    staleness_warnings = check_staleness(root, files)
    orphan_warnings = check_orphans(root, files, inbound)

    duplicate_errors = [
        f"duplicate id {note_id!r}: {', '.join(str(p) for p in paths)}"
        for note_id, paths in ids.items()
        if len(paths) > 1
    ]
    errors = (
        link_errors
        + fm_errors
        + template_errors
        + evidence_errors
        + prd_errors
        + approval_errors
        + example_errors
        + phi_errors
        + phi_tripwire_errors
        + provenance_errors
        + duplicate_errors
    )
    warnings = (
        link_warnings
        + fm_warnings
        + provenance_warnings
        + phi_tripwire_warnings
        + staleness_warnings
        + orphan_warnings
    )

    if args.json:
        print(json.dumps({
            "root": str(root),
            "files": len(files),
            "errors": errors,
            "warnings": warnings,
            "summary": {"errors": len(errors), "warnings": len(warnings)},
        }, indent=2))
    else:
        for message in errors:
            print(f"ERROR {message}")
        for message in warnings:
            print(f"WARN  {message}")
        print(
            f"Checked {len(files)} Markdown files: "
            f"{len(errors)} error(s), {len(warnings)} warning(s)."
        )
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
