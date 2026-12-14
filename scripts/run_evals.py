#!/usr/bin/env python3
"""Lightweight evals runner (v1).

Full tier filtering / baseline compare: docs/设计文件/52 (or phase-52 notes).
v1: --tier is a display label only; always runs `python -m pytest tests/ -v`.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALID_TIERS = frozenset({"l1", "l2", "l3", "all"})


def parse_tiers(raw: str) -> list[str]:
    parts = [p.strip().lower() for p in raw.split(",") if p.strip()]
    if not parts:
        raise argparse.ArgumentTypeError("至少指定一个 tier，例如 l1 或 l1,l2")
    bad = [p for p in parts if p not in VALID_TIERS]
    if bad:
        raise argparse.ArgumentTypeError(
            f"无效 tier: {', '.join(bad)}（允许: l1, l2, l3, all）"
        )
    # preserve order, drop duplicates
    seen: set[str] = set()
    out: list[str] = []
    for p in parts:
        if p not in seen:
            seen.add(p)
            out.append(p)
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ChemAI evals runner (v1 轻量版)")
    parser.add_argument(
        "--tier",
        type=parse_tiers,
        required=True,
        help="评估层级：l1|l2|l3|all，可用逗号组合如 l1,l2",
    )
    parser.add_argument(
        "--compare",
        action="store_true",
        help="与基线对比（v1 未实现）",
    )
    parser.add_argument(
        "--save-baseline",
        action="store_true",
        help="保存基线（v1 未实现）",
    )
    args = parser.parse_args(argv)

    if args.compare or args.save_baseline:
        print("完整版见文档52", file=sys.stderr)
        return 2

    label = ",".join(args.tier)
    print(f"run_evals v1: 运行 [{label}] 层", flush=True)

    cmd = [sys.executable, "-m", "pytest", "tests/", "-v"]
    result = subprocess.run(cmd, cwd=ROOT)
    return int(result.returncode)


if __name__ == "__main__":
    raise SystemExit(main())
