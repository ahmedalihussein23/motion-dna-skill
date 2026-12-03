---
name: motion-dna
description: Turn a motion brief or approved animation reference into a small, reviewable timeline spec, CSS or Web Animations API implementation, and validation checklist. Use when building interface transitions, scroll reveals, SVG motion, or product microinteractions; do not use to copy a reference the user lacks permission to use.
---

# MotionDNA

Translate the intent of a motion into timing, trigger, distance, and fallback choices before writing code. Keep the product's existing animation library and interaction behavior.

## Workflow

1. Ask what the motion communicates and identify the trigger, end state, interrupt behavior, and reduced-motion alternative.
2. Inspect existing animation dependencies, CSS conventions, and component lifecycle. Reuse them; do not add a motion package just for a simple transition.
3. For a new CSS sequence, describe it in JSON using `examples/*.json` and run `scripts/motion_dna.py` to validate and emit the animation CSS plus review warnings.
4. Keep the animation limited to opacity/transform when that suits the effect. Treat the generated analyzer's layout-property warnings as review prompts; they are not a frame-rate measurement.
5. Implement in the actual component. Preserve event cleanup and cancellation, avoid scroll hijacking, and define reduced-motion behavior.
6. Test the start/end state, interrupted interaction, keyboard path, and reduced-motion mode in a browser. Report browser measurements only if collected.

## Constraints

- Use references only when the user owns them or has permission to use them.
- Do not imitate a living artist's signature style or reproduce copyrighted animation frame-for-frame.
- Do not claim smoothness, frame rate, or cross-browser support from static analysis alone.
- See [references/timeline-schema.md](references/timeline-schema.md) for the input contract and [examples/](examples/) for three motion briefs.
