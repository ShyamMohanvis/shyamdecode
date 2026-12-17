# Motion research and application

| Source technique | Application in the code renderer | Verification |
|---|---|---|
| Speed graph and keyframe influence | Evaluate the derivative of the position curve or sample frame-to-frame displacement. A selection can move quickly and decelerate before the readable hold. | Compare the start, highest-speed interval and stationary endpoint. |
| Shared focal element and staggered entry | Move the existing chart and its highlighted point. Fade competing elements. Delay the secondary instruction until the primary surface arrives. | The viewer can follow the same metric through the move and identify the result without motion. |
| Brief, purposeful feedback | Use a short state change when the action is selection. Reserve strong changes of scale or value contrast for a new idea. | Check that each instant of motion helps the viewer locate or understand something. |
| Deterministic frame-based springs and clamping | Study bounded responses. Use existing Python curves for fixed-duration transforms. Check bounds and overshoot if a spring is chosen. | The render lands on the intended frame at the exact intended scale. Text and quantitative labels stay readable. |

[Adobe After Effects keyframe speed](https://helpx.adobe.com/after-effects/desktop/animate-in-after-effects/speed-between-keyframes/speed.html) · [Material motion choreography](https://m1.material.io/motion/choreography.html) · [Apple motion guidance](https://developer.apple.com/design/human-interface-guidelines/motion) · [Remotion spring documentation](https://www.remotion.dev/docs/spring)

## Example from EP008

Measure frame timing and card position in the source before choosing a transition. Dark overview, light data-entry insert, then dark comparison can signal a change from finding a problem to deciding what to test. Keep an illustrative chart shape consistent across that contrast change. Use a restrained 12–20-frame settle as a starting point at 30 fps. Adjust the length based on scale and screen travel. Leave enough frames for the shot to read after movement stops. Preserve measured versus illustrative data distinctions. See the episode's Reference_Motion_Study.md for the actual source observations and proof frame numbers.

## Motion methods from the tool audit

Use the visual structure that explains the idea: a route for movement, a trace for change over time, an exploded view for parts, or an actual screen capture for a software result. For each important seam record the outgoing and incoming shot purpose, last and first visible action, and expected reading direction. Match direction and velocity when depicting continuous movement. Measure the decoded object's position or scale through the transition and confirm that the resting frame stays still. Inspect both sides of a hard cut for a stray flash, clipped subject or incidental overlay.

For authorized software demos, map the actual setup action and observed result onto the timeline with separate scene marks. When the reference art differs, compare motion timing, staging and scale at matched beats.

[Project animation tools audit](../../../../review/ANIMATION_TOOLS_AUDIT.md)
