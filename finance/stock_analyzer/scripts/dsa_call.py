#!/usr/bin/env python3
"""Local Hermes adapter for daily_stock_analysis.

Run this script with the DSA virtual-environment Python, not Hermes' Python:

  "$DSA_PYTHON" ~/.hermes/skills/finance/stock_analyzer/scripts/dsa_call.py stocks 600519
  "$DSA_PYTHON" ~/.hermes/skills/finance/stock_analyzer/scripts/dsa_call.py market
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any


DEFAULT_REPO_ROOT = Path.home() / ".hermes" / "external-repos" / "daily_stock_analysis"


def resolve_repo_root() -> Path:
    configured = os.environ.get("DSA_REPO_ROOT")
    root = Path(configured).expanduser() if configured else DEFAULT_REPO_ROOT
    if not (root / "src").is_dir() or not (root / ".env").is_file():
        raise SystemExit(
            f"DSA repository is not ready at {root}; expected src/ and .env."
        )
    return root.resolve()


def to_jsonable(value: Any) -> Any:
    if hasattr(value, "__dict__") and not isinstance(value, (dict, list, tuple, str, int, float, bool)):
        return {k: to_jsonable(v) for k, v in vars(value).items() if not k.startswith("_")}
    if isinstance(value, dict):
        return {str(k): to_jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [to_jsonable(v) for v in value]
    return value


def result_payload(result: Any) -> dict[str, Any]:
    return {
        "code": getattr(result, "code", None),
        "name": getattr(result, "name", None),
        "sentiment_score": getattr(result, "sentiment_score", None),
        "operation_advice": getattr(result, "operation_advice", None),
        "dashboard": to_jsonable(getattr(result, "dashboard", None)),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Call the locally installed DSA runtime.")
    sub = parser.add_subparsers(dest="action", required=True)

    stock_parser = sub.add_parser("stocks", aliases=["stock"])
    stock_parser.add_argument("codes", nargs="+", help="Stock codes, e.g. 600519 hk00700 AAPL")
    stock_parser.add_argument("--full", action="store_true", help="Generate full reports")

    sub.add_parser("market", aliases=["review"], help="Run an in-conversation market review")

    args = parser.parse_args()
    repo_root = resolve_repo_root()

    # DSA resolves relative DATABASE_PATH and review locks from the process CWD.
    os.chdir(repo_root)
    if str(repo_root) not in sys.path:
        sys.path.insert(0, str(repo_root))

    from src.services.analyzer_service import analyze_stocks, perform_market_review

    if args.action in {"stocks", "stock"}:
        results = analyze_stocks(args.codes, full_report=args.full, notifier=None)
        failed = [code for code, result in zip(args.codes, results) if result is None]
        payload = {
            "ok": bool(results) and not failed,
            "failed_codes": failed,
            "results": [result_payload(r) for r in results if r is not None],
        }
    else:
        report = perform_market_review(send_notification=False)
        payload = {"ok": bool(report), "report": report}
        if not report:
            payload["message"] = (
                "Market review returned no result; another review may be running or analysis failed."
            )

    print(json.dumps(payload, ensure_ascii=False, indent=2, default=str))
    return 0 if payload["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
