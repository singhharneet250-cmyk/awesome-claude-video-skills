# Depth craft: how the 3D is built

Read this before changing a scene or adding one. It explains the technique behind `ui-3d.html` and the traps
that make CSS 3D look flat, wrong or slow. Contents:

1. The rendering model
2. Perspective
3. The structure: world, rig, leaves
4. Flattening traps
5. The angle budget
6. Depth layers and parallax
7. Thickness
8. Light
9. Two-sided cards
10. Hinged folds
11. Labels that follow 3D points
12. Isometric boxes and rings
13. Motion
14. Real glass over footage
15. The scene contract and QA

## 1. The rendering model

`render.cjs` loads the page in Chromium, calls `window.__seek(t)` for every frame and screenshots it. So every frame
must be a pure function of `t`: no CSS transitions, no animations, no `Date.now()`, no state carried between
frames. Chromium composites CSS 3D exactly (true perspective, depth sorting inside a `preserve-3d` context), so
a page that is right in a still is right in the video.

## 2. Perspective

`perspective: P` on the world element; an object at depth `z` (toward the viewer) is drawn at scale `P / (P − z)`.

| P (on a 1080 wide frame) | Feel | Use |
|---|---|---|
| 1400–1600 px | strong, dramatic; edges stretch | a single card's entrance (tilt, fold) |
| 1700–2000 px | natural | flip, phone, carousel |
| 2200–2600 px | near-isometric, calm | stack, bars, prism (shapes and rows that must stay even) |

Put `perspective-origin` on the object's centre. Off centre, the whole object leans as if seen from the side, which
reads as a camera move.

## 3. The structure: world, rig, leaves

```
world  (.u3-world: perspective, perspective-origin; full frame)
└─ rig (.p3: transform-style preserve-3d; the object's rotation)
   ├─ leaf (the glass face, a slice, a word…: a 3D transform of its own)
   └─ hinge (.p3) → leaf, hinge (.p3) → …        (nested for folds)
```

Only `.p3` elements carry `preserve-3d`. Leaves are flat things placed in 3D.

## 4. Flattening traps

Any of these on a `preserve-3d` element **flattens** its children into its plane, and the depth disappears:
`opacity` below 1, `overflow` other than visible, `filter`, `backdrop-filter`, `clip-path`, `mask`,
`mix-blend-mode`, `isolation: isolate`.

- Fade **leaves**, never the rig. To fade a whole object, fade the world (it is the perspective parent, outside the
  3D context) or each leaf.
- `.nh-glass` has `backdrop-filter`, so **a glass card is always a leaf**. Words that should float in front of it are
  siblings in the rig with their own `translateZ`, not children of the card.
- A light sweep needs clipping (`overflow: hidden`): put it inside a `.u3-clip` child of the glass face. It lies
  in the face's plane, which is right for a reflection.

## 5. The angle budget

| Moment | Angles | Why |
|---|---|---|
| Entrance | 35–50° | big enough to read as 3D in the first frames |
| Read | 4–12° off the camera | text is legible on a phone; still visibly 3D |
| Drift while held | ±1–3°, slow sine (period 4–7 s) | alive, but never a wobble |
| Flip | 0 → 180° with a 40–50 px lift and an 8° tip at the middle | a card being turned by a hand, not a spinning coin |

A reader needs about 300 ms of a stable, near-flat face per line. Never keep a text face turned past ~12° while
it is meant to be read.

## 6. Depth layers and parallax

Inside one card, give each element its own `translateZ`: the dot 64 px, the headline 46, the kicker 34, the sub 22
(×S). As the card turns by θ, an element at depth z shifts by about `z·sin θ` against the glass: real parallax,
visible during the entrance, gone when flat. Keep the spread under ~80 px or the layers detach from the card.

## 7. Thickness

A rounded slab (a phone, a glass sheet) gets its edge from **stacked slices**: 4–12 copies of its rounded rectangle at
small `translateZ` steps behind the face, in an edge gradient (lighter in the middle, darker at both sides). From
any angle under ~60° they merge into one solid edge with correct rounded corners. Six box faces would leave square
corners sticking out of a rounded slab. Rule of thumb: one slice per 2.5–3 px of thickness.

## 8. Light

The house look has no drop shadows, so light carries the depth:

- **Sweep:** a soft white band (0 → 58 % → 0 alpha, skewed −12°) crosses the glass over 0.85–0.9 s, starting as the card
  settles. Once per card, never looping, and only inside the glass (no glow beside words).
- **Face shading:** solid faces take the brand fill rule (lighter toward the light at the top left, deeper away):
  top faces lightest, front faces mid, side faces deepest. Logo Red faces use the red ramp the same way.
- **Floor:** a frosted radial plate under isometric objects grounds them without a shadow.

## 9. Two-sided cards

Two faces in one rig, both with `backface-visibility: hidden`; the back face carries `rotateY(180deg)`. Turning the
rig shows each face only when it faces the camera. Each face is its own glass leaf, so the glass mask follows the
turn exactly.

## 10. Hinged folds

Each row is a hinge (`.p3`, `transform-origin: 50% 0`) placed at the bottom edge of the row above, and it contains its
leaf plus the next hinge. A row folds with `rotateX(−178°)` (up behind the row above) and unfolds to 0°. Its leaf
stays hidden until the angle passes −100° and fades in by −60°, so a folded panel never shows through the glass in
front of it. Unfold each row on its own clock, 0.3–0.4 s apart.

## 11. Labels that follow 3D points

Text that must stay flat to the screen (labels, numbers above bars) is placed in 2D at a 3D point. Put a 1 px
marker element at that point inside the 3D leaf, and read `marker.getBoundingClientRect()` each frame. It includes the
full 3D projection. Measure a fixed label column once, with every object in its final place and at both ends of any
drift, so labels move only vertically.

## 12. Isometric boxes and rings

**Box** (a bar of height h, width w, depth d, origin at the base centre):

- front: `left −w/2`, `top −h`, size w×h, `translateZ(d/2)`
- right: `left −d/2`, `top −h`, size d×h, `translateX(w/2) rotateY(90deg)`
- top: `left −w/2`, `top −h−d/2`, size w×d, `rotateX(90deg)`

With the rig at `rotateX(−20deg) rotateY(−28deg)` the front, right and top faces face the camera.

**Ring** of n cards: each holder gets `rotateY(i·360/n) translateZ(R)` with `R = w / 2 / tan(π/n) + gap`, and the
ring turns with `rotateY(−θ)`. Dim each card by the cosine of its angle to the camera (glass at 40–100 %, words only
above ~0.2), so the far side reads as depth instead of clutter.

## 13. Motion

Use the house helpers (the same as `motion-kit.html`):

- `spring(t, at, w)`: critically damped, no overshoot. w 7–9 for big 3D entrances, 11–14 for small pops.
- `easeOut` for arrivals; `easeInOut` for turns that start and end at rest (flip, roll, ring step).
- Run of steps (ring, prism): 0.38–0.6 s per step, a 0.1 s rest, never a constant spin.
- Drift with sine and cosine of different periods on X and Y, ramped in after the settle.
- Fast turns get real motion blur at render time: `render.cjs --blur 3` (sub-frames over a 180° shutter).

## 14. Real glass over footage

For overlays `timeline.py` renders two passes:

- `--real-glass`: words, icons and solids, with the glass left clear.
- `--glass-mask`: only `.nh-glass` shapes, solid white.

`glass.py` then refracts the real footage through each mask shape. A 3D-transformed glass leaf gives a
perspective-correct mask, so tilted and turning cards bend the footage correctly. Rules:

- Anything that should be glass carries `.nh-glass` and is a leaf.
- Opaque solids (the phone's body, bar faces) are plain elements and render in the content pass.
- Keep sweeps and words inside or in front of the glass. The mask pass hides them, so they never cut holes in it.

## 15. The scene contract and QA

```js
NAME: { overlay: true | false, build() {
  // build the DOM once (sizes in S units: S = min(W, H) / 1080), measure text, place the object
  return { dur, sfx: [{ t, sfx: "tap", gain: -6, what: "…" }], seek(t) { /* set every transform and opacity from t */ } };
} },
```

- `sfx` names must be in `sfx.py`'s KIT. Repeats of `tick`, `tap` and `drop` are mixed as runs.
- Overlays get the hold and the brand exit from the boot code. Full-screen beats are cut away from.
- Default copy is example copy (label-reading tips with no numbers). Any number carries `?source=`.
- QA: `node scripts/ui3d_sheet.cjs "scene=NAME…"` at 9:16 and `--size 1920x1080`, and for an overlay with
  `--transparent --bg <a still of real footage>`. All checks pass, the sheet looks right, then show the owner.
