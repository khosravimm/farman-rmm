#!/usr/bin/env python3
"""Farman Remaining-Work ToDo Pipeline Runner & Auditor.

Runs real local structural, DAG, cross-reference, and confidentiality (F-12)
audits against FARMAN-TODO-AND-PIPELINE.json and FARMAN-PROJECT-HANDOVER.md.
Never fabricates PASS results for external build host, remote repo, or live
server checks; those are explicitly classified as BLOCKED_EXTERNAL_LAB or
AWAITING_OWNER_DECISION.
"""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict, deque
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


BASE_DIR = Path(__file__).resolve().parent
DEFAULT_MANIFEST = BASE_DIR / "FARMAN-TODO-AND-PIPELINE.json"
DEFAULT_HANDOVER = BASE_DIR / "FARMAN-PROJECT-HANDOVER.md"
AUDIT_JSON = BASE_DIR / "FARMAN-PIPELINE-AUDIT.json"
AUDIT_MD = BASE_DIR / "FARMAN-PIPELINE-AUDIT.md"

LAB_SENSITIVE_MARKERS = {
    "INTERNAL_HOSTNAME": [
        "LAB-GitLab", "LAB-RMMZit", "lab-farman", "Safe-Laptop", "Lab-Win11",
        "LAB-Win11", "lab-gitlab", "LAB-Kali", "LAB-Knowledge-DB", "LAB-Malcolm",
        "lab-malcolm", "lab-knowledge-db",
    ],
    "INTERNAL_PATH": [
        r"D:\AI-LAB", r"D:\\AI-LAB", "/home/gitlab-runner", "/etc/rmmzit/server.env",
        "/etc/farman-mcp/farman-mcp.env", "/var/lib/rmmzit/setup-token.txt",
        "/var/lib/farman-mcp/state.db",
    ],
    "INTERNAL_USER": [r"SAFE-LAPTOP\mahdi", r"SAFE-LAPTOP\\mahdi", "gitlab-runner", "mahdi"],
}
IPV4_RE = re.compile(r"(?<![\w.])(?:\d{1,3}\.){3}\d{1,3}(?![\w.])")
SAFE_TEST_IPS = {"127.0.0.1", "0.0.0.0", "1.1.1.1", "8.8.8.8", "192.0.2.1", "198.51.100.1", "203.0.113.1"}
INTERNAL_SID_RE = re.compile(r"S-1-5-21-\d+-\d+-\d+-\d+")



def load_manifest(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def compute_dag_waves(tasks: list[dict[str, Any]]) -> dict[str, Any]:
    ids = {t["id"] for t in tasks}
    missing_refs: list[dict[str, str]] = []
    indegree: dict[str, int] = {t["id"]: 0 for t in tasks}
    adj: dict[str, list[str]] = defaultdict(list)

    for task in tasks:
        tid = task["id"]
        for dep in task.get("depends_on", []):
            if dep not in ids:
                missing_refs.append({"task": tid, "missing_dep": dep})
                continue
            adj[dep].append(tid)
            indegree[tid] += 1

    queue = deque(sorted(tid for tid, deg in indegree.items() if deg == 0))
    waves: list[list[str]] = []
    visited = 0

    while queue:
        wave = sorted(queue)
        waves.append(wave)
        next_q: list[str] = []
        for node in wave:
            visited += 1
            for nxt in adj[node]:
                indegree[nxt] -= 1
                if indegree[nxt] == 0:
                    next_q.append(nxt)
        queue = deque(next_q)

    cyclic_nodes = sorted(tid for tid, deg in indegree.items() if deg > 0)
    return {
        "valid": not missing_refs and not cyclic_nodes,
        "missing_refs": missing_refs,
        "cyclic_nodes": cyclic_nodes,
        "waves": waves,
        "total_tasks": len(tasks),
        "visited_tasks": visited,
    }


def audit_handover_doc(handover_text: str, manifest: dict[str, Any]) -> dict[str, Any]:
    expected_rems = [f"REM-{i:02d}" for i in range(1, 14)]
    expected_t14 = [f"T14-{i:02d}" for i in range(1, 25)]

    missing_rems_in_doc = [r for r in expected_rems if r not in handover_text]
    missing_t14_in_doc = [t for t in expected_t14 if t not in handover_text]

    manifest_task_ids = {t["id"] for t in manifest["tasks"]}
    missing_rems_in_manifest = [r for r in expected_rems if r not in manifest_task_ids]

    covered_t14: set[str] = set()
    for t in manifest["tasks"]:
        covered_t14.update(t.get("blocks_t14", []))
    uncovered_t14_in_manifest = [t for t in expected_t14 if t not in covered_t14]

    commit = manifest["baseline_commit"]
    bundle_sha = manifest["delivery_bundle"]["declared_sha256"]

    commit_valid = bool(re.fullmatch(r"[0-9a-f]{40}", commit))
    sha_valid = bool(re.fullmatch(r"[0-9a-f]{64}", bundle_sha))
    commit_in_doc = commit in handover_text
    sha_in_doc = bundle_sha in handover_text
    confidentiality_header = "طبقه‌بندی محرمانگی" in handover_text

    return {
        "pass": (
            not missing_rems_in_doc
            and not missing_t14_in_doc
            and not missing_rems_in_manifest
            and not uncovered_t14_in_manifest
            and commit_valid
            and sha_valid
            and commit_in_doc
            and sha_in_doc
            and confidentiality_header
        ),
        "missing_rems_in_doc": missing_rems_in_doc,
        "missing_t14_in_doc": missing_t14_in_doc,
        "missing_rems_in_manifest": missing_rems_in_manifest,
        "uncovered_t14_in_manifest": uncovered_t14_in_manifest,
        "commit_valid_hex40": commit_valid,
        "commit_present_in_doc": commit_in_doc,
        "delivery_sha256_valid_hex64": sha_valid,
        "delivery_sha256_present_in_doc": sha_in_doc,
        "confidentiality_header_present": confidentiality_header,
    }


def scan_f12_markers(public_text: str) -> dict[str, Any]:
    """Scan public-facing project text for internal host, path, user and IP data.

    Findings expose only marker categories, never the matched internal value.
    """
    hits: list[dict[str, Any]] = []
    for category, markers in LAB_SENSITIVE_MARKERS.items():
        count = sum(public_text.count(marker) for marker in markers)
        if count:
            hits.append({"marker": category, "occurrences": count})
    ip_count = sum(ip not in SAFE_TEST_IPS for ip in IPV4_RE.findall(public_text))
    sid_count = len(INTERNAL_SID_RE.findall(public_text))
    if ip_count:
        hits.append({"marker": "INTERNAL_IP", "occurrences": ip_count})
    if sid_count:
        hits.append({"marker": "INTERNAL_SID", "occurrences": sid_count})
    return {
        "total_distinct_markers_found": len(hits),
        "total_occurrences": sum(h["occurrences"] for h in hits),
        "findings": hits,
    }


def scan_public_surface(repo_root: Path) -> str:
    """Collect public documentation and release metadata for F-12 scanning."""
    candidates = [repo_root / "README.md", repo_root / "FARMAN.md"]
    for folder in (repo_root / "docs", repo_root / "audit", repo_root / ".github"):
        if folder.exists():
            candidates.extend(p for p in folder.rglob("*") if p.is_file() and p.suffix.lower() in {".md", ".json", ".yml", ".yaml", ".txt"})
    parts: list[str] = []
    for path in sorted(set(candidates)):
        if not path.is_file() or path.name in {"FARMAN-PIPELINE-AUDIT.md", "FARMAN-PIPELINE-AUDIT.json"}:
            continue
        try:
            parts.append(path.read_text(encoding="utf-8"))
        except (UnicodeDecodeError, OSError):
            continue
    return "\n".join(parts)


def evaluate_tasks(
    manifest: dict[str, Any],
    doc_audit: dict[str, Any],
    f12_scan: dict[str, Any],
) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for t in manifest["tasks"]:
        tid = t["id"]
        mode = t["execution_mode"]
        status = t["status"]

        if tid == "GATE-00-DOC-AUDIT":
            outcome = "PASS" if doc_audit["pass"] else "FAIL"
            detail = "ساختار سند، نگاشت کامل REM/T14 و فرمت Commit/SHA256 بررسی شد."
        elif tid == "GATE-01-CONFIDENTIALITY":
            outcome = "PASS_WITH_FINDINGS" if f12_scan["total_distinct_markers_found"] > 0 else "PASS"
            detail = (
                f"{f12_scan['total_distinct_markers_found']} نشانه/برچسب داخلی "
                f"({f12_scan['total_occurrences']} مورد) بررسی شد."
            )
        elif status == "CI_PASS_BASELINE":
            outcome = "PASS_HISTORICAL_CI"
            detail = "بر مبنای شواهد CI ثبت‌شده در سند؛ در این Sandbox بازاجرا نشده است."
        elif mode == "OWNER_DECISION" and status in {"DEFERRED_BY_OWNER", "AWAITING_OWNER_DECISION"}:
            outcome = status
            detail = t.get("status_detail", "نیازمند تصمیم صریح مالک پروژه پیش از اجرا.")
        elif status.startswith(("PASS", "PARTIAL", "FIXED", "IMPLEMENTED", "BLOCKED", "PENDING", "OWNER_APPROVED", "DIRECT")):
            outcome = status
            detail = t.get("status_detail", "وضعیت ثبت‌شده در مانیفست؛ شواهد اجرایی در سند تحویل درج شده است.")
        else:
            outcome = "BLOCKED_EXTERNAL_LAB"
            detail = t.get("status_detail", "نیازمند دسترسی به زیرساخت ساخت / مخزن رسمی / سرورهای هدف.")

        results.append(
            {
                "id": tid,
                "phase": t["phase"],
                "title": t["title"],
                "owner_role": t["owner_role"],
                "execution_mode": mode,
                "outcome": outcome,
                "depends_on": t.get("depends_on", []),
                "blocks_t14": t.get("blocks_t14", []),
                "command_hint": t.get("command_hint", ""),
                "detail": detail,
            }
        )
    return results


def render_markdown_report(report: dict[str, Any]) -> str:
    lines: list[str] = [
        "# گزارش اجرای پایپلاین و ممیزی کارهای باقی‌مانده فرمان",
        "",
        f"- **زمان اجرا (UTC):** `{report['generated_at_utc']}`",
        f"- **Commit مبنا:** `{report['baseline_commit']}`",
        f"- **وضعیت کلی DAG:** `{'PASS' if report['dag']['valid'] else 'FAIL'}` ({report['dag']['visited_tasks']}/{report['dag']['total_tasks']} تسک در {len(report['dag']['waves'])} موج اجرایی)",
        f"- **ممیزی سند انتقال دانش:** `{'PASS' if report['doc_audit']['pass'] else 'FAIL'}`",
        f"- **یافته‌های محرمانگی `F-12`:** {report['f12_scan']['total_distinct_markers_found']} نشانه ({report['f12_scan']['total_occurrences']} تکرار)",
        "",
        "## ۱. خلاصه شمارش وضعیت اجرا",
        "",
        "| وضعیت | تعداد |",
        "| :--- | ---: |",
    ]
    for k, v in sorted(report["summary_counts"].items()):
        lines.append(f"| `{k}` | {v} |")

    lines.extend(["", "## ۲. ترتیب موج‌های اجرایی (Topological Waves)", ""])
    for idx, wave in enumerate(report["dag"]["waves"], start=1):
        lines.append(f"{idx}. " + ", ".join(f"`{tid}`" for tid in wave))

    lines.extend(
        [
            "",
            "## ۳. نتایج ممیزی به تفکیک کار",
            "",
            "| شناسه | فاز | نقش مسئول | وضعیت اجرا | یادداشت ممیزی |",
            "| :--- | :--- | :--- | :--- | :--- |",
        ]
    )
    for r in report["task_results"]:
        lines.append(
            f"| `{r['id']}` | `{r['phase']}` | {r['owner_role']} | `{r['outcome']}` | {r['detail']} |"
        )

    lines.extend(
        [
            "",
            "## ۴. یافته‌های اسکن محرمانگی (`F-12`)",
            "",
            "| نشانه داخلی | تعداد تکرار در سند |",
            "| :--- | ---: |",
        ]
    )
    for hit in report["f12_scan"]["findings"]:
        lines.append(f"| `{hit['marker']}` | {hit['occurrences']} |")

    lines.extend(["", "## ۵. پوشش معیارهای `T14`", ""])
    if report["doc_audit"]["uncovered_t14_in_manifest"]:
        lines.append(
            "موارد زیر در `blocks_t14` پوشش داده نشده‌اند: "
            + ", ".join(f"`{x}`" for x in report["doc_audit"]["uncovered_t14_in_manifest"])
        )
    else:
        lines.append("تمامی ۲۴ معیار `T14-01` تا `T14-24` در مانیفست به بسته‌های `REM` متصل و پوشش داده شده‌اند.")

    lines.extend(
        [
            "",
            "## ۶. هشدار صداقت شواهد",
            "",
            "این اسکریپت ممیزی ساختار اسناد، DAG، نگاشت T14 و سطح عمومی F-12 را اجرا می‌کند؛ عملیات خارجی را خودش اجرا نمی‌کند. وضعیت‌های E2 در مانیفست به Run IDهای واقعی ثبت‌شده در status_detail متکی‌اند و باید با لاگ‌های سامانه تطبیق داده شوند. موارد PENDING/BLOCKED همچنان باز هستند.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Farman ToDo pipeline runner and auditor")
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--handover", type=Path, default=DEFAULT_HANDOVER)
    parser.add_argument("--mode", choices=["audit", "plan"], default="audit")
    args = parser.parse_args()

    manifest = load_manifest(args.manifest)
    handover_text = args.handover.read_text(encoding="utf-8")

    dag = compute_dag_waves(manifest["tasks"])
    doc_audit = audit_handover_doc(handover_text, manifest)
    f12_scan = scan_f12_markers(scan_public_surface(args.handover.resolve().parents[2]))
    task_results = evaluate_tasks(manifest, doc_audit, f12_scan)

    summary_counts: dict[str, int] = defaultdict(int)
    for r in task_results:
        summary_counts[r["outcome"]] += 1

    report = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "mode": args.mode,
        "project": manifest["project"],
        "baseline_commit": manifest["baseline_commit"],
        "dag": dag,
        "doc_audit": doc_audit,
        "f12_scan": f12_scan,
        "summary_counts": dict(summary_counts),
        "task_results": task_results,
    }

    AUDIT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    AUDIT_MD.write_text(render_markdown_report(report), encoding="utf-8")

    print(f"DAG valid: {dag['valid']} ({dag['visited_tasks']}/{dag['total_tasks']} tasks, {len(dag['waves'])} waves)")
    print(f"Doc audit pass: {doc_audit['pass']}")
    print(f"F-12 markers found: {f12_scan['total_distinct_markers_found']} ({f12_scan['total_occurrences']} occurrences)")
    print("Outcome counts:", json.dumps(report["summary_counts"], ensure_ascii=False))
    print(f"Reports written: {AUDIT_JSON.name}, {AUDIT_MD.name}")

    if args.mode == "plan":
        print("\nExecution waves:")
        for idx, wave in enumerate(dag["waves"], start=1):
            print(f"  Wave {idx}: {', '.join(wave)}")

    return 0 if (dag["valid"] and doc_audit["pass"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
