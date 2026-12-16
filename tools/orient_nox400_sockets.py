#!/usr/bin/env python3
"""Orient NOX400 and exchange its labeled LV/MV socket-side assemblies.

The source model's LV and MV surrounds are at +Z and -Z. Rotate the Y-up
model -90 degrees about Y; then translate the labeled LV/MV surrounds and
bushing assemblies to the opposite X-side. Translation (not reflection) keeps
their face winding and normals valid. The cabinet/service panel is unchanged.
Only vertex coordinates are edited; groups, materials, normals, comments,
faces, indices, and floor-centered origin are preserved. Source is untouched.
"""

from __future__ import annotations

import argparse
from pathlib import Path

PAIRS = (
    ("lv_surround", "mv_surround"),
    ("lv_bushings", "mv_bushings"),
)


def rotate_y_minus_90(line: str) -> str:
    parts = line.split()
    if parts and parts[0] in {"v", "vn"} and len(parts) >= 4:
        x, y, z = map(float, parts[1:4])
        return (
            parts[0]
            + " "
            + " ".join(f"{value:.7f}" for value in (-z, y, x))
            + ((" " + " ".join(parts[4:])) if len(parts) > 4 else "")
            + ("\n" if line.endswith("\n") else "")
        )
    return line


def vertex_sets_by_object(lines: list[str]) -> tuple[dict[str, set[int]], dict[int, set[str]]]:
    refs: dict[str, set[int]] = {}
    owners: dict[int, set[str]] = {}
    current_obj: str | None = None
    vertex_count = 0
    for line in lines:
        parts = line.split()
        if not parts:
            continue
        if parts[0] in {"o", "g"}:
            current_obj = " ".join(parts[1:])
        elif parts[0] == "v":
            vertex_count += 1
        elif parts[0] == "f" and current_obj is not None:
            vertices = refs.setdefault(current_obj, set())
            for token in parts[1:]:
                raw = int(token.split("/")[0])
                index = raw if raw > 0 else vertex_count + raw + 1
                vertices.add(index)
                owners.setdefault(index, set()).add(current_obj)
    return refs, owners


def translate_socket_pairs(lines: list[str]) -> list[str]:
    refs, owners = vertex_sets_by_object(lines)
    shifts: dict[str, float] = {}
    for lv_name, mv_name in PAIRS:
        lv_indices = refs.get(lv_name, set())
        mv_indices = refs.get(mv_name, set())
        if not lv_indices or not mv_indices:
            raise ValueError(f"Missing OBJ faces for socket groups {lv_name!r}/{mv_name!r}")
        if any(owners[index] - {lv_name} for index in lv_indices):
            raise ValueError(f"{lv_name} shares vertex indices with other OBJ objects")
        if any(owners[index] - {mv_name} for index in mv_indices):
            raise ValueError(f"{mv_name} shares vertex indices with other OBJ objects")

        xs: dict[str, list[float]] = {lv_name: [], mv_name: []}
        vertex_count = 0
        for line in lines:
            parts = line.split()
            if parts and parts[0] == "v":
                vertex_count += 1
                if vertex_count in lv_indices:
                    xs[lv_name].append(float(parts[1]))
                elif vertex_count in mv_indices:
                    xs[mv_name].append(float(parts[1]))
        centers = {
            name: (min(values) + max(values)) / 2
            for name, values in xs.items()
        }
        shifts[lv_name] = centers[mv_name] - centers[lv_name]
        shifts[mv_name] = centers[lv_name] - centers[mv_name]

    out: list[str] = []
    current_obj: str | None = None
    vertex_count = 0
    for line in lines:
        parts = line.split()
        if parts and parts[0] in {"o", "g"}:
            current_obj = " ".join(parts[1:])
        if parts and parts[0] == "v":
            vertex_count += 1
            shift = shifts.get(current_obj or "", 0.0)
            if shift:
                x, y, z = map(float, parts[1:4])
                out.append(
                    f"v {x + shift:.7f} {y:.7f} {z:.7f}"
                    + ((" " + " ".join(parts[4:])) if len(parts) > 4 else "")
                    + ("\n" if line.endswith("\n") else "")
                )
                continue
        out.append(line)
    return out


def orient_obj(source: Path, destination: Path) -> None:
    lines = source.read_text(encoding="utf-8").splitlines(keepends=True)
    lines = [rotate_y_minus_90(line) for line in lines]
    lines = translate_socket_pairs(lines)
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
