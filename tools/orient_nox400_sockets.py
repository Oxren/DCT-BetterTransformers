#!/usr/bin/env python3
"""Orient the NOX400 OBJ to match the game's MV/LV socket sides.

The supplied model's LV and MV surrounds are at +Z and -Z. First rotate the
Y-up model -90 degrees about Y, then reflect only the labeled LV/MV socket
assemblies across the model's X=0 plane. The transformer body and service
panel retain their orientation. Only vertex/normal coordinates are edited;
OBJ groups, materials, comments, face records, indices, and floor origin stay
unchanged. The source OBJ is never overwritten.
"""

from __future__ import annotations

import argparse
from pathlib import Path

SOCKET_GROUPS = {"lv_surround", "mv_surround", "lv_bushings", "mv_bushings"}


def _rotate_y_minus_90(lines: list[str]) -> list[str]:
    out: list[str] = []
    for line in lines:
        parts = line.split()
        if parts and parts[0] in {"v", "vn"} and len(parts) >= 4:
            x, y, z = map(float, parts[1:4])
            out.append(
                parts[0]
                + " "
                + " ".join(f"{value:.7f}" for value in (-z, y, x))
                + ((" " + " ".join(parts[4:])) if len(parts) > 4 else "")
                + ("\n" if line.endswith("\n") else "")
            )
        else:
            out.append(line)
    return out


def _reflect_labeled_sockets(lines: list[str]) -> list[str]:
    vertex_indices: set[int] = set()
    normal_indices: set[int] = set()
    vertex_count = 0
    normal_count = 0
    group: str | None = None

    for line in lines:
        parts = line.split()
        if not parts:
            continue
        if parts[0] in {"o", "g"}:
            group = " ".join(parts[1:])
        elif parts[0] == "v":
            vertex_count += 1
        elif parts[0] == "vn":
            normal_count += 1
        elif parts[0] == "f" and group in SOCKET_GROUPS:
            for token in parts[1:]:
                indices = token.split("/")
                if indices[0]:
                    index = int(indices[0])
                    vertex_indices.add(index if index > 0 else vertex_count + index + 1)
                if len(indices) >= 3 and indices[2]:
                    index = int(indices[2])
                    normal_indices.add(index if index > 0 else normal_count + index + 1)

    out: list[str] = []
    vertex_count = normal_count = 0
    for line in lines:
        parts = line.split()
        if parts and parts[0] == "v":
            vertex_count += 1
            if vertex_count in vertex_indices:
                x, y, z = map(float, parts[1:4])
                out.append(
                    f"v {-x:.7f} {y:.7f} {z:.7f}"
                    + ((" " + " ".join(parts[4:])) if len(parts) > 4 else "")
                    + ("\n" if line.endswith("\n") else "")
                )
                continue
        elif parts and parts[0] == "vn":
            normal_count += 1
            if normal_count in normal_indices:
                x, y, z = map(float, parts[1:4])
                out.append(
                    f"vn {-x:.7f} {y:.7f} {z:.7f}"
                    + ((" " + " ".join(parts[4:])) if len(parts) > 4 else "")
                    + ("\n" if line.endswith("\n") else "")
                )
                continue
        out.append(line)
    return out


def orient_obj(source: Path, destination: Path) -> None:
    lines = source.read_text(encoding="utf-8").splitlines(keepends=True)
    lines = _rotate_y_minus_90(lines)
    lines = _reflect_labeled_sockets(lines)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text("".join(lines), encoding="utf-8", newline="")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="?", type=Path, default=Path("models/NOX400.obj"))
    parser.add_argument(
        "destination",
        nargs="?",
        type=Path,
        default=Path("models/NOX400_SocketMapTest.obj"),
    )
    args = parser.parse_args()
    orient_obj(args.source, args.destination)
    print(f"Wrote oriented model: {args.destination}")


if __name__ == "__main__":
    main()
