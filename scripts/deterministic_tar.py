#!/usr/bin/env python3
"""Create bit-for-bit reproducible .tar.gz archives across Linux and macOS (stdlib only)."""

from __future__ import annotations

import argparse
import gzip
import os
import pathlib
import sys
import tarfile


def build_deterministic_tar_gz(
    src_dir: pathlib.Path,
    files: list[str],
    out_path: pathlib.Path,
    *,
    mtime: int = 1700000000,
) -> None:
    """Write a gzip-compressed tarball with normalized metadata and sorted entries."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with (
        out_path.open("wb") as raw_file,
        gzip.GzipFile(filename="", mode="wb", fileobj=raw_file, mtime=0) as gz,
        tarfile.open(fileobj=gz, mode="w", format=tarfile.USTAR_FORMAT) as tf,
    ):
        for rel in sorted(files):
            full = src_dir / rel
            info = tf.gettarinfo(str(full), arcname=rel)
            info.uid = 0
            info.gid = 0
            info.uname = ""
            info.gname = ""
            info.mtime = mtime
            with full.open("rb") as fh:
                tf.addfile(info, fh)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build deterministic .tar.gz archive")
    parser.add_argument("--dir", required=True, help="Source directory")
    parser.add_argument("--out", required=True, help="Output .tar.gz path")
    parser.add_argument(
        "--mtime",
        type=int,
        default=int(os.environ.get("SOURCE_DATE_EPOCH", "1700000000")),
    )
    parser.add_argument("files", nargs="+", help="Relative file names inside --dir")
    args = parser.parse_args(argv)
    build_deterministic_tar_gz(
        pathlib.Path(args.dir),
        args.files,
        pathlib.Path(args.out),
        mtime=args.mtime,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
