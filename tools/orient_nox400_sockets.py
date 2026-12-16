#!/usr/bin/env python3
"""Rotate the NOX400 Y-up OBJ so MV is on the viewer's right, LV on the left.

The supplied model places LV at local +Z and MV at local -Z. The game exposes
those two sockets on the left/right axis. This applies a -90 degree rotation
around the model's Y-up axis: (x, y, z) -> (-z, y, x).

Only vertex (v) and vertex-normal (vn) coordinates are changed. Group names,
materials, comments, face records, indices, and the floor-centered origin are
preserved. The original source OBJ is never overwritten.
"""

from __future__ import annotations

import argparse
from pathlib import Path


def rotate_obj(source: Path, destination: Path) -> None:
    output: list[str] = []
    for line in source.read_text(encoding="utf-8").splitlines(keepends=True):
        parts = line.split()
        if parts and parts[0] in {"v", "vn"} and len(parts) >= 4:
            prefix = parts[0]
            x, y, z = map(float, parts[1:4])
            coordinates = (-z, y, x)
            suffix = parts[4:]
            output.append(
                prefix
                + " "
                + " ".join(f"{value:.7f}" for value in coordinates)
                + ((" " + " ".join(suffix)) if suffix else "")
                + ("\n" if line.endswith("\n") else "")
            )
        else:
            output.append(line)

    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text("".join(output), encoding="utf-8", newline="")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="?", type=Path, default=Path("models/NOX400.obj"))
    parser.add_argument(
        "destination",
        nargs="?",
        type=Path,
        default=Path("models/NOX400_LV-left_MV-right.obj"),
    )
    args = parser.parse_args()
    rotate_obj(args.source, args.destination)
    print(f"Wrote rotated model: {args.destination}")


if __name__ == "__main__":
    main()
