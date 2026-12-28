#!/usr/bin/env python3
"""Zero-dependency Python AST comparison-operator mutation smoke runner."""

from __future__ import annotations

import argparse
import ast
import pathlib
import shutil
import subprocess
import sys
import tempfile

SWAP: dict[type[ast.cmpop], type[ast.cmpop]] = {
    ast.Eq: ast.NotEq,
    ast.NotEq: ast.Eq,
    ast.Lt: ast.LtE,
    ast.LtE: ast.Lt,
    ast.Gt: ast.GtE,
    ast.GtE: ast.Gt,
}


def find_compare_sites(tree: ast.AST) -> list[tuple[ast.Compare, int]]:
    sites: list[tuple[ast.Compare, int]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Compare):
            for idx, op in enumerate(node.ops):
                if type(op) in SWAP:
                    sites.append((node, idx))
    return sites


def run_mutations(
    target: pathlib.Path, test_dir: pathlib.Path, *, max_mutants: int = 12
) -> tuple[int, int]:
    """Mutate a temporary copy of target inside a copied workspace and return (killed, total)."""
    src_text = target.read_text(encoding="utf-8")
    tree = ast.parse(src_text)
    total_sites = min(len(find_compare_sites(tree)), max_mutants)
    repo_root = pathlib.Path.cwd()
    rel_target = target.resolve().relative_to(repo_root.resolve())
    rel_test = test_dir.resolve().relative_to(repo_root.resolve())

    killed = 0
    with tempfile.TemporaryDirectory() as td:
        tmp_root = pathlib.Path(td) / "ws"
        tmp_root.mkdir()
        shutil.copytree(repo_root / rel_test, tmp_root / rel_test)
        tmp_target = tmp_root / rel_target
        tmp_target.parent.mkdir(parents=True, exist_ok=True)

        for site_idx in range(total_sites):
            mut_tree = ast.parse(src_text)
            sites = find_compare_sites(mut_tree)
            cmp_node, op_idx = sites[site_idx]
            new_op = SWAP[type(cmp_node.ops[op_idx])]()
            cmp_node.ops[op_idx] = new_op
            ast.fix_missing_locations(mut_tree)
            tmp_target.write_text(ast.unparse(mut_tree) + "\n", encoding="utf-8")
            proc = subprocess.run(  # noqa: S603
                [sys.executable, "-m", "unittest", "discover", "-s", str(rel_test)],
                cwd=tmp_root,
                check=False,
                capture_output=True,
                timeout=30,
            )
            if proc.returncode != 0:
                killed += 1
    return killed, total_sites


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="AST comparison mutation smoke runner")
    parser.add_argument("--target", required=True, help="Target Python file")
    parser.add_argument("--test-dir", required=True, help="unittest discover directory")
    parser.add_argument("--max-mutants", type=int, default=12)
    parser.add_argument("--min-kill-pct", type=float, default=70.0)
    args = parser.parse_args(argv)

    killed, total = run_mutations(
        pathlib.Path(args.target),
        pathlib.Path(args.test_dir),
        max_mutants=args.max_mutants,
    )
    pct = (killed / total * 100.0) if total else 100.0
    print(f"py_mutants: {args.target}: {killed}/{total} killed ({pct:.1f}%)")
    return 0 if pct >= args.min_kill_pct else 1


if __name__ == "__main__":
    sys.exit(main())
