#!/usr/bin/env python3
"""Orient the NOX400 OBJ and cut clearance windows for the game cable nodes.

The model is rotated -90 degrees around its Y-up axis. The labeled LV/MV
surround and bushing assemblies are translated to their game-side positions.
Finally, small rectangular access windows are cut into the tank's side panels
behind the two cable surrounds so the vanilla socket nodes are not buried in
the visual mesh. The original source is never overwritten.

All unrelated geometry, groups, material names, normals, comments, and face
indices are retained. Only the four tank-panel triangles covering the ports
are replaced with local border faces; the source OBJ remains unchanged.
"""

from __future__ import annotations

import argparse
from pathlib import Path

PAIRS = (
    ("lv_surround", "mv_surround"),
    ("lv_bushings", "mv_bushings"),
)
TANK_X = (-0.476, 0.476)
PANEL_Y = (0.071, 1.881)
PANEL_Z = (-0.476, 0.476)
SOCKET_Y = (0.162, 0.308)  # center 0.235, clear opening ~14.6 cm high
SOCKET_Z = (-0.082, 0.082)  # clear opening ~16.4 cm wide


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


def vertex_sets_by_object(lines: list[str]) -> dict[str, set[int]]:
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

    for lv_name, mv_name in PAIRS:
        for name in (lv_name, mv_name):
            for index in refs.get(name, set()):
                if owners[index] != {name}:
                    raise ValueError(f"{name} shares vertex indices with another OBJ object")
    return refs


def translate_socket_pairs(lines: list[str]) -> list[str]:
    refs = vertex_sets_by_object(lines)
    shifts: dict[str, float] = {}
    for lv_name, mv_name in PAIRS:
        lv_indices = refs.get(lv_name, set())
        mv_indices = refs.get(mv_name, set())
        if not lv_indices or not mv_indices:
            raise ValueError(f"Missing OBJ faces for socket groups {lv_name!r}/{mv_name!r}")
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
        centers = {name: (min(values) + max(values)) / 2 for name, values in xs.items()}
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


def _is_socket_panel_triangle(points: list[tuple[float, float, float]]) -> bool:
    if len(points) != 3:
        return False
    x_values = [point[0] for point in points]
    y_values = [point[1] for point in points]
    z_values = [point[2] for point in points]
    side = next((x for x in TANK_X if all(abs(value - x) < 1e-6 for value in x_values)), None)
    if side is None:
        return False
    return (
        abs(min(y_values) - PANEL_Y[0]) < 1e-6
        and abs(max(y_values) - PANEL_Y[1]) < 1e-6
        and abs(min(z_values) - PANEL_Z[0]) < 1e-6
        and abs(max(z_values) - PANEL_Z[1]) < 1e-6
    )


def _window_faces(x: float, vertex_start: int) -> tuple[list[str], list[str]]:
    y0, y1 = PANEL_Y
    z0, z1 = PANEL_Z
    wy0, wy1 = SOCKET_Y
    wz0, wz1 = SOCKET_Z
    strips = (
        ((y0, z0), (wy0, z0), (wy0, z1), (y0, z1)),
        ((wy1, z0), (y1, z0), (y1, z1), (wy1, z1)),
        ((wy0, z0), (wy1, z0), (wy1, wz0), (wy0, wz0)),
        ((wy0, wz1), (wy1, wz1), (wy1, z1), (wy0, z1)),
    )
    vertices: list[str] = []
    faces: list[str] = []
    next_index = vertex_start
    for strip in strips:
        indices: list[int] = []
        for y, z in strip:
            vertices.append(f"v {x:.7f} {y:.7f} {z:.7f}\n")
            indices.append(next_index)
            next_index += 1
        a, b, c, d = indices
        if x > 0:
            faces.extend((f"f {a} {b} {c}\n", f"f {a} {c} {d}\n"))
        else:
            faces.extend((f"f {a} {c} {b}\n", f"f {a} {d} {c}\n"))
    return vertices, faces


def add_socket_clearance_windows(lines: list[str]) -> list[str]:
    vertices: list[tuple[float, float, float]] = []
    out: list[str] = []
    object_name: str | None = None
    material = ""
    removed = {x: 0 for x in TANK_X}
    for line in lines:
        parts = line.split()
        if parts and parts[0] == "v":
            vertices.append(tuple(map(float, parts[1:4])))
        elif parts and parts[0] in {"o", "g"}:
            object_name = " ".join(parts[1:])
        elif parts and parts[0] == "usemtl":
            material = parts[1] if len(parts) > 1 else ""
        if parts and parts[0] == "f" and object_name == "tank":
            indices = [int(item.split("/")[0]) for item in parts[1:]]
            points = [vertices[index - 1] for index in indices]
            if _is_socket_panel_triangle(points):
                side = points[0][0]
                removed[side] += 1
                continue
        out.append(line)

    if any(count != 2 for count in removed.values()):
        raise ValueError(f"Expected two blocking tank faces per side; removed {removed}")

    # Append one small annular panel per side. Reusing the existing tank object
    # name/material keeps the model's named groups and all other faces intact.
    patches: list[str] = ["\no tank\n", "usemtl Shell\n"]
    next_index = len(vertices) + 1
    pending: list[tuple[list[str], list[str]]] = []
    for side in TANK_X:
        patch_vertices, patch_faces = _window_faces(side, next_index)
        pending.append((patch_vertices, patch_faces))
        next_index += len(patch_vertices)
    for patch_vertices, _ in pending:
        patches.extend(patch_vertices)
    for _, patch_faces in pending:
        patches.extend(patch_faces)
    out.extend(patches)
    return out


def orient_obj(source: Path, destination: Path) -> None:
    lines = source.read_text(encoding="utf-8").splitlines(keepends=True)
    lines = [rotate_y_minus_90(line) for line in lines]
    lines = translate_socket_pairs(lines)
    lines = add_socket_clearance_windows(lines)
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
    print(f"Wrote socket-access model: {args.destination}")


if __name__ == "__main__":
    main()
