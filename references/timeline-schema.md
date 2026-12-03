# Motion timeline schema

The JSON object has a `name` and non-empty `tracks` array. Each track needs a unique lowercase-hyphen `id`, a property, duration in milliseconds, and a keyframe list. Keyframe offsets are decimals from 0 through 1. Allowed properties are `opacity`, `translateX`, `translateY`, `scale`, and `rotate`. Numeric values are required, keeping the generator from accepting arbitrary CSS or script strings.

The generator emits CSS keyframes and a `prefers-reduced-motion` override. It flags duration above 600 ms as a review cue for an interaction-sized motion, not an unconditional defect. No browser performance data is produced.
