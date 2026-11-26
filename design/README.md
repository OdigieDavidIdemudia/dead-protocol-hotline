# Design — Dead Protocol Hotline

Recorded from the personal design standard (`design/standard.json`, v1.0.0).

## Decisions

| Decision | Value | Why |
| --- | --- | --- |
| Style variant | **8-bit cartoon on a neobrutalist skeleton** | Pixel art and chunky borders say "old machine" better than soft elevation. We keep neobrutalism's structure (thick ink borders, hard offset shadows, no radius) and swap the surface language for arcade pixels, scanlines and a limited palette. |
| Tone | **Halloween arcade** | Midnight violet, pumpkin orange, ghost white, slime green, blood red. Spooky, playful, not gory. |
| Default mode | **dark** | Matches the arcade-at-night register; light mode is fully implemented as "paper arcade". |
| Type pairing | **pixel / technical mono** | `Press Start 2P` when the machine has it, otherwise a monospace stack. All protocol text is monospace, all caps where it is a label. |
| Accent | `#FF7A1A` pumpkin | Primary action, focus ring, active step. One accent only. |
| Geometry | **zero radius, 4px borders, 6px hard shadows** | Corners stay square; shadows never blur. Hover moves the element into its shadow. |

## Why the mix works

Neobrutalism gives us legible structure and accessible contrast; 8-bit gives us the period and the
joy. Pixels alone would turn into a gimmick, so the pixel layer stays decorative:

- Pixel sprites (bat, ghost, gopher, tombstone) are `shape-rendering: crispEdges` SVG, drawn on a
  16px grid.
- Scanlines are a fixed 55% overlay, never over content at full opacity, and disabled in print.
- The pixel grid background is 3% opacity; it never competes with text.
- Every functional element keeps a real border and a real focus ring, not a pixel-art imitation.

## Token mapping from the standard

- `core.spacingScale` — unchanged 4→96px.
- `core.motion` — 120/220/400ms; step-timed sprite loops (`steps(2)`) for the arcade feel; all motion
  disabled under `prefers-reduced-motion`.
- `core.accessibility` — 4.5:1 text, 44px targets, 3px focus ring with 3px offset, status never
  signalled by colour alone (badges carry a type character and a word).
- `colorSystem` — limited Halloween palette instead of a 10-step neutral ramp: ink, background,
  two surfaces, text, muted, faint, plus pumpkin, amber, slime, blood, ghost, bone.
- `neobrutalism.shadow` — `6px 6px 0 var(--ink)`; hover collapses to `3px 3px` with a 1–2px
  translate.
- `componentDefaults` — 44px minimum control height, `--space-24` card padding, errors paired with
  an icon and text.

## Palette

| Role | Dark | Light |
| --- | --- | --- |
| ink | `#0D0714` | `#1A1024` |
| background | `#170D21` | `#F6EEFB` |
| surface | `#22132F` | `#FFFFFF` |
| border | `#4A2F5E` | `#CBB8DC` |
| text | `#EFE8FF` | `#1A1024` |
| muted | `#B9A6CC` | `#5C4470` |
| accent (pumpkin) | `#FF7A1A` | `#E2590A` |
| amber | `#FFC23D` | `#B26B00` |
| slime (ok) | `#7CF07C` | `#2F7D1F` |
| blood (error) | `#FF3B5C` | `#C02038` |
| ghost | `#D9D2EC` | `#6B5C85` |
| bone | `#F4E6C8` | `#8A6A3A` |

## Motifs

- **Cobweb corner** on the stage panel, clipped to the corner, `aria-hidden`.
- **Packets** as 10px squares travelling along a dashed wire, `steps(14)` timing so they jump instead
  of glide.
- **Sprites** bob on a 2-frame cycle; nothing spins, nothing fades in and out.
- **Scanlines** fixed over the viewport at 55% multiply.
- **Tombstone badge** for error states; badges are rectangular with a 2px ink border.

## Restraint rules

One accent. No gradients except the single soft radial behind the hero. No blurred shadows. No
radius. Max two decorative motifs per screen. If a pixel detail does not help the reader understand
the protocol, it is removed.
