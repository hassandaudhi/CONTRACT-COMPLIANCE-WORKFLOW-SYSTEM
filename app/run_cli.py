"""
CLI entry point.

Usage:
  # First run (may require approval for high-risk contracts)
  python -m app.run_cli examples/sample_contract.txt

  # Resume with approval using a saved thread ID
  python -m app.run_cli examples/sample_contract.txt --thread-id <id> --approved
"""
from __future__ import annotations

import argparse
import sys
import uuid

from app.checkpoint import checkpoint_manager
from app.graph import graph


def _build_initial_state(raw_text: str, approved: bool, thread_id: str) -> dict:
    return {
        "raw_text": raw_text,
        "clauses": [],
        "entities": {},
        "risk_score": 0,
        "risks": [],
        "risk_raw_output": "",
        "redlines": [],
        "report_md": "",
        "needs_approval": False,
        "approved": approved,
        "validation_ok": False,
        "repair_attempts": 0,
        "errors": [],
        "thread_id": thread_id,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Contract Compliance CLI — analyze a contract for risk"
    )
    parser.add_argument("contract_file", help="Path to the contract .txt file")
    parser.add_argument(
        "--thread-id",
        default=None,
        help="Checkpoint thread ID to resume a previous run",
    )
    parser.add_argument(
        "--approved",
        action="store_true",
        help="Grant approval for a high-risk contract (triggers redlines + report)",
    )
    args = parser.parse_args()

    # ── Load contract text ─────────────────────────────────────────────────────
    try:
        with open(args.contract_file, "r", encoding="utf-8") as fh:
            raw_text = fh.read()
    except FileNotFoundError:
        print(f"Error: file not found — '{args.contract_file}'")
        sys.exit(1)

    thread_id: str = args.thread_id or str(uuid.uuid4())[:8]

    # ── Load or create state ───────────────────────────────────────────────────
    state: dict | None = None
    if args.thread_id:
        state = checkpoint_manager.load(args.thread_id)
        if state:
            print(f"[cli] Checkpoint loaded for thread '{args.thread_id}'")
        else:
            print(f"[cli] No checkpoint found for '{args.thread_id}' — starting fresh")

    if state is None:
        state = _build_initial_state(raw_text, args.approved, thread_id)
    else:
        # Carry forward the approval decision into the resumed state
        state["approved"] = args.approved

    print(f"[cli] Thread: {thread_id}")
    print(f"[cli] File:   {args.contract_file}  ({len(raw_text):,} chars)")
    print(f"[cli] Approved override: {args.approved}")
    print("─" * 60)

    # ── Execute graph ──────────────────────────────────────────────────────────
    result = graph.invoke(state)

    # ── Save checkpoint ────────────────────────────────────────────────────────
    checkpoint_manager.save(thread_id, dict(result))
    print(f"\n[cli] Checkpoint saved  →  thread-id: {thread_id}")
    print("─" * 60)

    # ── Output ─────────────────────────────────────────────────────────────────
    if result.get("needs_approval") and not result.get("approved"):
        print("\n⚠️  HIGH RISK — APPROVAL REQUIRED\n")
        print(f"   Risk Score : {result.get('risk_score', 0)}/100")
        print(f"   Thread ID  : {thread_id}\n")
        print("To generate redlines and the full report, run:")
        print(
            f"   python -m app.run_cli {args.contract_file} "
            f"--thread-id {thread_id} --approved\n"
        )

    report = result.get("report_md", "")
    if report:
        print("\n" + report + "\n")

    processing_errors = result.get("errors", [])
    if processing_errors:
        print("\n── Processing Notes ──")
        for err in processing_errors:
            print(f"  • {err}")


if __name__ == "__main__":
    main()
