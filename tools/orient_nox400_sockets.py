#!/usr/bin/env python3
"""Orient NOX transformer OBJs to match the game's sockets and live service parts.

The source OBJ is Y-up, LV at +Z, and MV at -Z. Rotating +90 degrees about Y
maps LV to the game's +X side and MV to -X. The front panel and screen therefore
face the LV port, while the rear radiator faces the MV port. The source OBJ is
never overwritten; pass a separate source and destination path.

The static custom screen, its crossing LED strip, and service-part meshes are
omitted from the generated OBJ so the buildable can use the base actor's live
Screen, breaker, fuse and button components. Socket clearance windows are cut
through the tank panels.
Other source geometry, material names, normals, comments, and face indices are
retained. This transform is used for both NOX400 and NOX800.
"""

from __future__ import annotations

import argparse
from math import cos, sin
from pathlib import Path

TANK_X = (-0.476, 0.476)
PANEL_Y = (0.071, 1.881)
PANEL_Z = (-0.476, 0.476)
SOCKET_Y = (0.162, 0.308)  # center 0.235, clear opening ~14.6 cm high
SOCKET_Z = (-0.082, 0.082)  # clear opening ~16.4 cm wide
SOCKET_BACKER_INSET = 0.010  # back panel sits just inside the tank skin
SERVICE_SURROUND_SCALE = 1.10  # slightly enlarge the fixed trim around the native moving hatch


def rotate_y_plus_90(line: str) -> str:
    parts = line.split()
    if parts and parts[0] in {"v", "vn"} and len(parts) >= 4:
        x, y, z = map(float, parts[1:4])
        return (
            parts[0]
            + " "
            + " ".join(f"{value:.7f}" for value in (z, y, -x))
            + ((" " + " ".join(parts[4:])) if len(parts) > 4 else "")
            + ("\n" if line.endswith("\n") else "")
        )
    return line


def enlarge_service_surround(lines: list[str]) -> list[str]:
    """Scale only the fixed service-frame mesh around its own center."""
    frame_vertices: list[int] = []
    vertices: list[tuple[float, float, float]] = []
    current_obj: str | None = None
    for line in lines:
        parts = line.split()
        if parts and parts[0] in {"o", "g"}:
            current_obj = " ".join(parts[1:])
        elif parts and parts[0] == "v":
            vertices.append(tuple(map(float, parts[1:4])))
            if current_obj == "service_frame":
                frame_vertices.append(len(vertices) - 1)
    if not frame_vertices:
        raise ValueError("Could not find service_frame geometry")

    center = tuple(
        (min(vertices[i][axis] for i in frame_vertices) + max(vertices[i][axis] for i in frame_vertices)) / 2
        for axis in range(3)
    )
    scaled = {
        i: tuple(center[axis] + (vertices[i][axis] - center[axis]) * SERVICE_SURROUND_SCALE for axis in range(3))
        for i in frame_vertices
    }
    out: list[str] = []
    vertex_index = 0
    for line in lines:
        parts = line.split()
        if parts and parts[0] == "v":
            if vertex_index in scaled:
                coords = scaled[vertex_index]
                newline = "\n" if line.endswith("\n") else ""
                line = "v " + " ".join(f"{value:.7f}" for value in coords)
                if len(parts) > 4:
                    line += " " + " ".join(parts[4:])
                line += newline
            vertex_index += 1
        out.append(line)
    return out


def remove_replaced_geometry(lines: list[str]) -> list[str]:
    """Remove the static screen and modeled service internals, retaining vertex indices."""
    replaced = {
        "screen",
        "main_breaker",
        "fuse_1",
        "fuse_2",
        "fuse_3",
        "service_buttons",
        "service_placard",
        "lights_display",
    }
    out: list[str] = []
    current_obj: str | None = None
    for line in lines:
        parts = line.split()
        if parts and parts[0] in {"o", "g"}:
            current_obj = " ".join(parts[1:])
            if current_obj in replaced:
                continue
        if current_obj in replaced:
            if parts and parts[0] == "v":
                out.append(line)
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


def _socket_backer(x: float, vertex_start: int) -> tuple[list[str], list[str]]:
    y0, y1 = SOCKET_Y
    z0, z1 = SOCKET_Z
    points = ((y0, z0), (y1, z0), (y1, z1), (y0, z1))
    vertices = [f"v {x:.7f} {y:.7f} {z:.7f}\n" for y, z in points]
    a, b, c, d = range(vertex_start, vertex_start + 4)
    if x > 0:
        faces = [f"f {a} {b} {c}\n", f"f {a} {c} {d}\n"]
    else:
        faces = [f"f {a} {c} {b}\n", f"f {a} {d} {c}\n"]
    return vertices, faces


def add_socket_clearance_windows(lines: list[str]) -> list[str]:
    vertices: list[tuple[float, float, float]] = []
    out: list[str] = []
    object_name: str | None = None
    removed = {x: 0 for x in TANK_X}
    for line in lines:
        parts = line.split()
        if parts and parts[0] == "v":
            vertices.append(tuple(map(float, parts[1:4])))
        elif parts and parts[0] in {"o", "g"}:
            object_name = " ".join(parts[1:])
        if parts and parts[0] == "f" and object_name == "tank":
            indices = [int(item.split("/")[0]) for item in parts[1:]]
            points = [vertices[index - 1] for index in indices]
            if _is_socket_panel_triangle(points):
                removed[points[0][0]] += 1
                continue
        out.append(line)

    if any(count != 2 for count in removed.values()):
        raise ValueError(f"Expected two blocking tank faces per side; removed {removed}")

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

    # Close the sightline through each port window with a dark-grey back panel
    # just inside the tank skin. Keep it behind the external cable-port hardware.
    patches.append("usemtl SocketBacking\n")
    for side in TANK_X:
        backer_x = side - (SOCKET_BACKER_INSET if side > 0 else -SOCKET_BACKER_INSET)
        backer_vertices, backer_faces = _socket_backer(backer_x, next_index)
        patches.extend(backer_vertices)
        patches.extend(backer_faces)
        next_index += len(backer_vertices)

    out.extend(patches)
    return out


FAN_FRAMES = 32
FAN_GROUPS = ("fan_lower", "fan_upper")
FAN_STANDOFF_M = 0.010  # move the rotor 1 cm out from the cooling housing


def offset_fan_blades(lines: list[str]) -> list[str]:
    """Set the rotors slightly forward of the housing so they clear the shroud."""
    out: list[str] = []
    group = ""
    for line in lines:
        parts = line.split()
        if parts and parts[0] in {"o", "g"}:
            group = " ".join(parts[1:])
        if parts and parts[0] == "v" and group in FAN_GROUPS:
            x, y, z = map(float, parts[1:4])
            parts[3] = f"{z - FAN_STANDOFF_M:.7f}"
            line = " ".join(parts) + ("\n" if line.endswith("\n") else "")
        out.append(line)
    return out


def add_fan_spin_frames(lines: list[str], frames: int = FAN_FRAMES) -> list[str]:
    """Expand the two NOX800 fan meshes into discrete, pivot-correct animation frames."""
    positions: list[tuple[float, float, float]] = []
    vertex_lines: dict[int, list[str]] = {}
    group_ranges: dict[str, tuple[int, int]] = {}
    starts: list[tuple[int, str]] = []
    for index, line in enumerate(lines):
        parts = line.split()
        if parts and parts[0] == "v":
            positions.append(tuple(map(float, parts[1:4])))
            vertex_lines[len(positions)] = parts[1:]
        elif parts and parts[0] in {"o", "g"}:
            starts.append((index, " ".join(parts[1:]) or "default"))
    for i, (start, name) in enumerate(starts):
        end = starts[i + 1][0] if i + 1 < len(starts) else len(lines)
        group_ranges[name] = (start, end)

    append: list[str] = []
    next_vertex = len(positions)
    output = list(lines)
    for name in FAN_GROUPS:
        if name not in group_ranges:
            continue
        start, end = group_ranges[name]
        chunk = lines[start:end]
        used: set[int] = set()
        for line in chunk:
            parts = line.split()
            if parts and parts[0] == "f":
                used.update(int(corner.split("/")[0]) for corner in parts[1:])
        if not used:
            continue
        # These fans spin around their local Z axes, through the center of each fan.
        cx = (min(positions[i - 1][0] for i in used) + max(positions[i - 1][0] for i in used)) / 2
        cy = (min(positions[i - 1][1] for i in used) + max(positions[i - 1][1] for i in used)) / 2
        output[start] = f"o {name}_frame_0\n"
        for frame in range(1, frames):
            angle = 2 * 3.141592653589793 * frame / frames
            c, s = cos(angle), sin(angle)
            mapping: dict[int, int] = {}
            append.append(f"o {name}_frame_{frame}\n")
            for old in sorted(used):
                source = vertex_lines[old]
                x, y, z = map(float, source[:3])
                dx, dy = x - cx, y - cy
                rotated = [cx + dx * c - dy * s, cy + dx * s + dy * c, z]
                append.append("v " + " ".join(f"{v:.7f}" for v in rotated + [*map(float, source[3:])]) + "\n")
                next_vertex += 1
                mapping[old] = next_vertex
            for line in chunk[1:]:
                parts = line.split()
                if not parts:
                    continue
                if parts[0] == "usemtl":
                    append.append(line)
                elif parts[0] == "f":
                    corners = []
                    for corner in parts[1:]:
                        fields = corner.split("/")
                        fields[0] = str(mapping[int(fields[0])])
                        corners.append("/".join(fields))
                    append.append("f " + " ".join(corners) + "\n")
    return output + append


def move_group_to_end(lines: list[str], target: str) -> list[str]:
    """Place a followed group last so ModKit's section-visibility indices stay aligned."""
    vertices: dict[int, str] = {}
    starts: list[tuple[int, str]] = []
    vertex_count = 0
    for index, line in enumerate(lines):
        parts = line.split()
        if parts and parts[0] == "v":
            vertex_count += 1
            vertices[vertex_count] = line
        elif parts and parts[0] in {"o", "g"}:
            starts.append((index, " ".join(parts[1:]) or "default"))
    for i, (start, name) in enumerate(starts):
        if name != target:
            continue
        end = starts[i + 1][0] if i + 1 < len(starts) else len(lines)
        chunk = lines[start:end]
        used: set[int] = set()
        for line in chunk:
            parts = line.split()
            if parts and parts[0] == "f":
                used.update(int(corner.split("/")[0]) for corner in parts[1:])
        if not used:
            return lines

        # Leave the original vertex records in place so earlier OBJ face indices remain valid,
        # but relocate the actual group's geometry with fresh, remapped vertices at the end.
        output = lines[:start]
        output.extend(line for line in chunk if line.split() and line.split()[0] == "v")
        output.extend(lines[end:])
        relocated = [f"o {target}\n"]
        mapping: dict[int, int] = {}
        for old in sorted(used):
            relocated.append(vertices[old])
            vertex_count += 1
            mapping[old] = vertex_count
        for line in chunk[1:]:
            parts = line.split()
            if not parts:
                continue
            if parts[0] == "usemtl":
                relocated.append(line)
            elif parts[0] == "f":
                corners = []
                for corner in parts[1:]:
                    fields = corner.split("/")
                    fields[0] = str(mapping[int(fields[0])])
                    corners.append("/".join(fields))
                relocated.append("f " + " ".join(corners) + "\n")
        return output + relocated
    return lines


def orient_obj(source: Path, destination: Path) -> None:
    lines = source.read_text(encoding="utf-8").splitlines(keepends=True)
    lines = enlarge_service_surround(lines)
    lines = [rotate_y_plus_90(line) for line in lines]
    lines = remove_replaced_geometry(lines)
    lines = add_socket_clearance_windows(lines)
    lines = offset_fan_blades(lines)
    lines = add_fan_spin_frames(lines)
    if any(line.strip() == "o fan_lower_frame_0" for line in lines):
        lines = move_group_to_end(lines, "service_door")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text("".join(lines), encoding="utf-8", newline="")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    project_root = Path(__file__).resolve().parents[1]
    parser.add_argument(
        "source", nargs="?", type=Path, default=project_root / "tools/assets/NOX400_Source.obj"
    )
    parser.add_argument(
        "destination",
        nargs="?",
        type=Path,
        default=project_root / "BetterTransformers/models/NOX400.obj",
    )
    args = parser.parse_args()
    orient_obj(args.source, args.destination)
    print(f"Wrote production transformer model: {args.destination}")


if __name__ == "__main__":
    main()
