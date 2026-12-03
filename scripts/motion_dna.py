#!/usr/bin/env python3
"""Validate a bounded motion timeline and emit safe CSS keyframes."""
from __future__ import annotations
import argparse
import json
import math
import re
from pathlib import Path

IDENT = re.compile(r"^[a-z][a-z0-9-]{0,49}$")
PROPERTIES = {"opacity", "translateX", "translateY", "scale", "rotate"}
EASINGS = {"linear", "ease", "ease-in", "ease-out", "ease-in-out"}
UNITS = {"translateX": "px", "translateY": "px", "rotate": "deg"}


def validate(data: dict) -> list[str]:
    if not isinstance(data, dict) or not isinstance(data.get("tracks"), list) or not data["tracks"]:
        raise ValueError("timeline requires a non-empty tracks array")
    if not IDENT.fullmatch(str(data.get("name", ""))):
        raise ValueError("name must be a lowercase CSS-safe identifier")
    if len(data["tracks"]) > 30:
        raise ValueError("timeline supports at most 30 tracks")
    seen = set()
    warnings = []
    for track in data["tracks"]:
        if not isinstance(track, dict) or not IDENT.fullmatch(str(track.get("id", ""))):
            raise ValueError("each track needs a unique CSS-safe id")
        if track["id"] in seen:
            raise ValueError(f"duplicate track id: {track['id']}")
        seen.add(track["id"])
        prop = track.get("property")
        if prop not in PROPERTIES:
            raise ValueError(f"unsupported property: {prop}")
        duration = track.get("duration_ms")
        if not isinstance(duration, (int, float)) or isinstance(duration, bool) or not math.isfinite(duration) or not 1 <= duration <= 10000:
            raise ValueError("duration_ms must be between 1 and 10000")
        if duration > 600:
            warnings.append(f"{track['id']}: duration exceeds 600ms; review whether the interaction can be shortened")
        if track.get("easing", "ease-out") not in EASINGS:
            raise ValueError("easing must be one of: " + ", ".join(sorted(EASINGS)))
        frames = track.get("keyframes")
        if not isinstance(frames, list) or not 2 <= len(frames) <= 50:
            raise ValueError(f"{track['id']}: between 2 and 50 keyframes are required")
        offsets = []
        for frame in frames:
            if not isinstance(frame, dict) or not isinstance(frame.get("offset"), (int, float)) or isinstance(frame.get("offset"), bool) or not math.isfinite(frame["offset"]) or not isinstance(frame.get("value"), (int, float)) or isinstance(frame.get("value"), bool) or not math.isfinite(frame["value"]):
                raise ValueError(f"{track['id']}: keyframes require numeric offset and value")
            if not 0 <= frame["offset"] <= 1:
                raise ValueError("keyframe offsets must be between 0 and 1")
            value = frame["value"]
            if prop == "opacity" and not 0 <= value <= 1:
                raise ValueError("opacity must be between 0 and 1")
            if prop == "scale" and not 0.01 <= value <= 20:
                raise ValueError("scale must be between 0.01 and 20")
            offsets.append(frame["offset"])
        if offsets != sorted(offsets) or len(offsets) != len(set(offsets)) or offsets[0] != 0 or offsets[-1] != 1:
            raise ValueError("keyframe offsets must be unique, sorted, and start at 0 and end at 1")
    return warnings


def css_property(prop: str, value: float) -> str:
    if prop == "opacity":
        return f"opacity: {value:g};"
    unit = UNITS.get(prop, "")
    transform = {"translateX":"translateX", "translateY":"translateY", "scale":"scale", "rotate":"rotate"}[prop]
    return f"transform: {transform}({value:g}{unit});"


def generate(data: dict) -> tuple[str, list[str]]:
    warnings = validate(data)
    chunks = []
    selectors = []
    for track in data["tracks"]:
        name = f"{data['name']}-{track['id']}"
        frames = "\n".join(f"  {frame['offset'] * 100:g}% {{ {css_property(track['property'], frame['value'])} }}" for frame in track["keyframes"])
        chunks.append(f"@keyframes {name} {{\n{frames}\n}}\n.{track['id']} {{ animation: {name} {track['duration_ms']}ms {track.get('easing', 'ease-out')} both; }}")
        selectors.append(f".{track['id']}")
    chunks.append("@media (prefers-reduced-motion: reduce) { " + ", ".join(selectors) + " { animation: none !important; } }")
    return "\n\n".join(chunks) + "\n", warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    data = json.loads(args.manifest.read_text(encoding="utf-8"))
    css, warnings = generate(data)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(css, encoding="utf-8")
    print(f"Wrote {args.output}")
    for warning in warnings:
        print(f"REVIEW: {warning}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
