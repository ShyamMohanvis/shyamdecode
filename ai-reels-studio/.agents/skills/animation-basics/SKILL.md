---
name: animation-basics
description: "Core animation theory and code-driven motion design reference. Covers the 12 classical principles adapted for code, spring & cubic-bezier math, attention handoffs, kinetic typography, and short-form mobile video retention rules."
---

# Animation Basics: Code-Driven Motion & Mobile Retention

This skill provides practical physics formulas, timing heuristics, and motion choreography rules for programmatic animation (Motion Canvas, Remotion, Canvas/Web, Python/FFmpeg) with a focus on high-retention short-form video (Instagram Reels, YouTube Shorts, TikTok).

---

## 1. The 12 Principles of Animation for Code & UI

### 1. Squash and Stretch (Volume Conservation)
Conveys mass, elasticity, and velocity. When an object accelerates rapidly or impacts a boundary, deform it along its travel axis while strictly preserving volume/surface area.

$$\text{Scale}_x \times \text{Scale}_y = 1.0 \quad \text{or} \quad \Delta \text{Scale}_y = -\frac{\Delta \text{Scale}_x}{1 + \Delta \text{Scale}_x}$$

- **High-speed transit:** Stretch along direction of motion ($\text{Scale}_{\text{travel}} = 1.15$, $\text{Scale}_{\text{perpendicular}} = 0.87$).
- **Impact/Collision:** Squash flat against the surface ($\text{Scale}_{\text{travel}} = 0.80$, $\text{Scale}_{\text{perpendicular}} = 1.25$), then snap back within 2–4 frames (60–120ms).
- **Tech UI / Editorial:** Keep squash/stretch subtle (3–8%) to maintain graphic crispness and legibility of text/icons.

### 2. Anticipation (The Reverse Wind-Up)
Prepares the viewer's eye before a fast movement begins. Without anticipation, instantaneous speed reads as a glitch or teleportation.

- **Formula:** Pull the element 5–15% in the opposite direction over 100–180ms before releasing it forward at peak velocity.
- **Example:** Before a card whips off-screen to the right, pull it slightly to the left ($-20\text{px}$) with an ease-in-quad curve, then launch to $+1200\text{px}$ with high acceleration.
- **Visual cueing:** Scale down slightly ($0.96\times$) immediately before an expanding pop ($1.05\times \to 1.0\times$).

### 3. Staging & Safe-Area Ergonomics (Mobile 9:16)
Focuses the viewer’s attention on exactly one story point at a time. In short-form vertical video (1080×1920), staging must accommodate platform UI overlays:

- **Safe Margins:**
  - **Top Safe Margin:** 160–200px (reserved for platform headers, accounts, audio titles).
  - **Bottom Safe Margin:** 320–380px (reserved for captions, audio attribution, engagement description dock).
  - **Right Edge Margin:** 120–140px (reserved for like, comment, share, save buttons).
  - **Central Action Zone:** $X \in [-440, +440]$, $Y \in [-550, +350]$ on an origin-centered canvas.
- **Rule of Visual Singularity:** At any single millisecond, exactly **one** primary focal element may animate with high velocity. All secondary elements must remain stationary, animate at $<15\%$ velocity, or follow in clear hierarchy.

### 4. Pose-to-Pose vs. Straight-Ahead Action
- **Pose-to-Pose (Tweens & Keys):** Define key milestone poses (Resting, Anticipation, Peak Transit, Overshoot, Settled). Interpolate with controlled easing curves (`easeOutCubic`, `spring`). Ideal for structured UI cards, typography, camera pans, and infographics.
- **Straight-Ahead (Continuous Physics & Procedural Noise):** Calculate position per frame using physics simulation (mass-spring-damper, gravity, Perlin noise). Ideal for particle trails, fluid dynamics, ambient drift, and organic hair/clothing sway.

### 5. Follow-Through & Overlapping Action
Disrupts robotic rigidity. Different parts of an object or hierarchy move at different times.

- **Drag & Mass Hierarchy:** Parent moves first $\to$ child follows with phase delay $\to$ decorative appendages lag last.
- **Phase Delay Metric:** Offset nested layers by $40\text{ms}$ to $90\text{ms}$ (e.g., container card scales in $\to$ headline slides in $+60\text{ms}$ $\to$ subtext and button reveal $+120\text{ms}$).
- **Follow-Through:** When the main body stops abruptly, trailing components continue forward past the stop point before snapping back.

### 6. Slow-In & Slow-Out (Easing Mathematics)
Natural motion never starts or stops at constant velocity. Acceleration and deceleration reflect friction, momentum, and motor energy.

- **Entrance:** Strong deceleration (`easeOutCubic` or `easeOutExpo`). Element enters fast from off-screen and smoothly brakes into reading position.
- **Exit:** Strong acceleration (`easeInCubic`). Element leaves resting position and accelerates off-screen.
- **In-Place Shift:** Symmetric or asymmetric ease-in-out (`easeInOutCubic` or `easeInOutQuart`).
- **Collision:** Rapid impact with zero slow-in; all damping occurs on the rebound.

### 7. Arcs (Curved Trajectories)
Natural limb movements and gravity-bound trajectories form parabolic or circular arcs, never sharp linear diagonals.

- When moving an element diagonally across screen ($X_1, Y_1 \to X_2, Y_2$), bow the path with a Bezier control point offset perpendicular to the chord.
- In Motion Canvas or SVG, use `Spline` or `CubicBezier` rather than independently tweening linear $X$ and $Y$ vectors simultaneously.

### 8. Secondary Action (Ambient Vitality)
Subordinate motion that enriches the main action without drawing focus away:

- While a card is held for reading (static pose), maintain subtle ambient life:
  - Low-frequency breathing: $\sin(2\pi \cdot t / 3.5) \cdot 3\text{px}$ vertical drift.
  - Subtle gloss/glint: A soft linear gradient sheen passing across the card border once every 4 seconds.
  - Status indicator pulse: Scale $1.0 \leftrightarrow 1.08$ over 1.8s.

### 9. Timing & Frame Weight
The duration of a movement communicates weight, scale, and emotional tone:

- **Heavy / Massive objects:** High inertia, slow acceleration, long settling duration (600–900ms).
- **Light / Agile UI objects:** Snappy acceleration, instant response, fast damping (220–350ms).
- **Frame minimums:**
  - Never flash a graphic change in under 4 frames (133ms at 30fps) unless creating an intentional stroboscopic impact.
  - Settle holds: An information card must remain completely stationary for at least $1.2\times$ the time it takes to speak its headline.

### 10. Exaggeration (Clarity at Scale)
Subtle movements that look good on a 27-inch desktop monitor vanish completely on a 6-inch mobile screen held at arm's length:

- Increase transform ranges: Instead of scaling $0.98 \to 1.0$, scale $0.90 \to 1.04 \to 1.0$.
- Color accents: When highlighting a word or data row, accompany color shift with an immediate $+8\%$ bounding-box pulse or a high-contrast background pill pop.

### 11. Solid Drawing & Contrast Depth
- Maintain consistent perspective and lighting angles across all scene components.
- Avoid flat, unanchored graphics: Ground cards and floating objects with calibrated multi-layered drop shadows (diffuse contact shadow + wide ambient shadow).
- Ensure WCAG AAA contrast ratio ($\ge 7:1$) on key editorial text against animated or graded backgrounds.

### 12. Appeal & Visual Rhythm
- Balance high-energy bursts with calm resting holds. A video that moves continuously induces cognitive exhaustion and high swipe-away rates.
- Maintain a rhythmic cadence: **Punch $\to$ Settle $\to$ Absorb $\to$ Transition**.

---

## 2. Advanced Easing & Spring Physics Mathematics

### Cubic-Bézier Curves

A cubic Bézier curve is defined by four points: $P_0(0,0)$, $P_1(x_1, y_1)$, $P_2(x_2, y_2)$, and $P_3(1,1)$.

$$\mathbf{B}(t) = (1-t)^3 P_0 + 3(1-t)^2 t P_1 + 3(1-t) t^2 P_2 + t^3 P_3 \quad (t \in [0, 1])$$

#### Proven Presets for Short-Form Video:

| Name | Bézier Values | Behavior | Best Use Case |
|---|---|---|---|
| **Snappy Tech Ease-Out** | `(0.16, 1.0, 0.30, 1.0)` | Ultra-fast entry, long smooth braking | UI Cards, Metric Counters, Code reveals |
| **Sharp Snap** | `(0.25, 1.0, 0.50, 1.0)` | Crisp arrival with zero overshoot | Educational diagrams, tool comparisons |
| **Anticipation Ease-In** | `(0.70, 0.0, 0.84, 0.0)` | Lingers, then launches into transit | Scene exits, outgoing cards |
| **Smooth S-Curve** | `(0.65, 0.0, 0.35, 1.0)` | Balanced organic acceleration/deceleration | Camera pans, position shifts |
| **Micro-Overshoot** | `(0.34, 1.45, 0.64, 1.0)` | Hits target, overshoots by ~8%, settles | Badges, callout stickers, button pops |

---

### Spring Physics (Mass-Spring-Damper Model)

Programmatic springs create organic motion responsive to previous velocity:

$$m \frac{d^2 x}{dt^2} + c \frac{dx}{dt} + k x = 0$$

- $m$ = mass (inertia)
- $k$ = stiffness (restoring force toward target)
- $c$ = damping coefficient (resistance / braking force)
- Damping Ratio $\zeta = \frac{c}{2\sqrt{k \cdot m}}$:
  - $\zeta < 1.0$: **Underdamped** (bounces around target before settling).
  - $\zeta = 1.0$: **Critically Damped** (settles in shortest possible time without any bounce).
  - $\zeta > 1.0$: **Overdamped** (sluggish approach to target, no bounce).

#### Calibrated Presets:

1. **Clean Editorial (Critically Damped, $\zeta = 1.0$):**
   - Mass: `1.0`, Stiffness: `180`, Damping: `26.8`
   - *Result:* Snappy, premium, zero oscillation. Recommended for technical content.
2. **Snappy Bouncy (Underdamped, $\zeta = 0.72$):**
   - Mass: `1.0`, Stiffness: `240`, Damping: `22.3`
   - *Result:* Vibrant arrival with exactly one controlled overshoot and gentle settle.
3. **High-Impact Pop ($\zeta = 0.60$):**
   - Mass: `0.8`, Stiffness: `320`, Damping: `19.2`
   - *Result:* Dynamic pop for notification pills, icons, and CTA badges.

---

## 3. Short-Form Mobile Retention Rules

### The 0–3s Hook Dynamics
1. **Immediate Focal Lock (<150ms):** Frame 0 must already possess a high-contrast anchor (bold keyword, highlighted metric, or active face). Avoid blank introductory fades.
2. **Motion in First 30 Frames:** The primary subject must perform an active entrance or transformation within the first second. Static title cards yield >40% 3-second drop-off.
3. **Punch-In Staging:** Open on a medium-close shot ($1.15\times$ scale) and ease to standard scale ($1.0\times$) over 24 frames, simulating a rapid camera push.

### Attention Handoff & Focal Point Continuity
When cutting or transitioning between scenes, track the viewer's gaze coordinate $(X_c, Y_c)$:

- **The Saccadic Blindness Trap:** If Scene A's focal point ends at the bottom-right and Scene B's focal point suddenly appears at the top-left, the human visual system requires 250–400ms of saccadic eye movement to re-locate the subject. During this interval, cognitive load spikes and viewers swipe away.
- **Continuous Momentum:**
  - If Scene A exits toward the right, Scene B must enter from the left along the same horizontal track.
  - If zooming into a detail card, the card's center coordinate in Scene A must become the viewport anchor for Scene B.

### Kinetic Typography Pacing
- **Stagger Timing:** Reveal words with a 40–70ms stagger for conversational narration; 30–45ms for fast technical explanations.
- **Reading Window:** Keep on-screen text visible for at least:
  $$\text{Duration (seconds)} = \max\left(1.2, \frac{\text{Word Count}}{3.2}\right)$$
- **Line Budget:** Never exceed 2 lines per screen in vertical video. Break text into digestible 3–5 word semantic chunks.
- **Highlight Emphasis:** Rather than simply recoloring a word, pair color changes with a subtle scale pop ($1.0 \to 1.10 \to 1.0$) and a rounded backdrop pill expansion.

---

## 4. Animation Timing & Frame Budget Reference

### Timing Matrix for 30 FPS / 60 FPS Video

| Animation Event | Duration (ms) | Frames @ 30 FPS | Frames @ 60 FPS | Recommended Curve |
|---|---|---|---|---|
| **Micro-interaction (Click/Toggle)** | 100–150ms | 3–5 f | 6–9 f | `easeOutQuad` |
| **Icon / Badge Pop-in** | 200–280ms | 6–8 f | 12–17 f | `easeOutBack` or Snappy Spring |
| **Card / Window Entrance** | 320–450ms | 10–14 f | 20–27 f | `easeOutCubic` |
| **Scene Transit / Camera Pan** | 400–600ms | 12–18 f | 24–36 f | `easeInOutCubic` |
| **Graph / Path Draw (Line growth)** | 600–1000ms | 18–30 f | 36–60 f | `easeOutExpo` |
| **Reading Hold (Short Hook)** | 1200–1800ms | 36–54 f | 72–108 f | Stationary with ambient drift |
| **Complex Diagram Hold** | 2000–3500ms | 60–105 f | 120–210 f | Stationary with secondary pulses |

---

## 5. Verification Checklist Before Rendering

- [ ] **Zero Instantaneous Jumps:** Does every moving property interpolate smoothly without visual snapping?
- [ ] **Focal Continuity:** Does the viewer's eye know where to look within 100ms of every cut?
- [ ] **Mobile Safe Zones:** Are all titles, captions, and key graphics clear of platform overlays (top 180px, bottom 360px, right 130px)?
- [ ] **Sound-Action Lock:** Does visual impact align with the audio transient within $\pm 1$ frame ($\pm 33\text{ms}$ at 30fps)?
- [ ] **Resting Hold Readability:** Does motion stop completely while the viewer is expected to read complex technical data?
- [ ] **Ambient Living State:** Do static shots maintain subtle secondary loops so the video never appears paused?
