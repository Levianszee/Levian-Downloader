# DESIGN.md: Levian Downloader

> Reading this as: Multi-platform social media downloader web app for creators and everyday users, in a crisp Black & White monochrome utility-SaaS style, dial `ENERGY 2 / RHYTHM 2 / MOTION 1`.

## Identity
- **Product Name:** Levian Downloader
- **Short Name:** Levian
- **Tagline:** Download Anything. Effortlessly. *(Owner-approved override under R-37 for R-16)*
- **Category:** Multi-Platform Social Media Downloader
- **Logo Motif:** Geometric `L` monogram fused with a crisp downward arrow inside a rounded-square tile (`10px` radius), representing structured extraction into local storage.

## Palette (R-01, R-25, R-29)
- **Canvas (Obsidian Black):** `#09090B`
- **Primary Surface:** `#111114`
- **Elevated Surface:** `#1A1A1F`
- **Border:** `#27272A` / `#3F3F46` (crisp monochrome structural separation)
- **Primary Action (Pure White):** `#FFFFFF` (hover `#E4E4E7`, text `#09090B`, contrast 19.9:1)
- **Secondary Accent (Monochrome Silver/White):** `#FAFAFA` on `#1F1F23` with `#52525B` border (contrast 15.8:1)
- **Text Primary:** `#FAFAFA` (contrast 19.0:1 on `#09090B`)
- **Text Secondary:** `#D4D4D8` (contrast 13.5:1 on `#111114`)
- **Text Muted:** `#A1A1AA` (contrast 7.3:1 on `#111114`)
- **Error:** Inverted white badge (`#09090B` on `#FFFFFF`) + `#FAFAFA` border on `#18181B` surface

## Typography (R-06)
- **Primary Font:** `Inter` (explicit brand requirement; high legibility at small UI sizes and numeric resolution/bitrate labels using `tabular-nums`).
- **Code / URL Font:** `ui-monospace, SFMono-Regular, Menlo, Consolas, monospace` used only for media URLs, curl commands, and JSON responses.

## Layout & Rhythm (R-05, R-11, R-12, R-13)
- **Dial:** `ENERGY 2 / RHYTHM 2 / MOTION 1`
- **Focal Point:** The URL input bar and live extraction workspace directly under the hero headline.
- **Section Variation:**
  1. Single-row sticky header with brand mark, 3 real section anchors, and a working History drawer trigger.
  2. Centered utility hero + live extraction workspace (empty, loading, error, and structured result states).
  3. Asymmetric 2-column Supported Platforms section (F2 engine summary on left, compact platform matrix on right).
  4. Interactive API Reference section (endpoint list + live executable `/health` and `/api/v1/platforms` tester).
  5. Compact single-row footer with copyright and working links.
- **Radii:** `--radius-sm: 6px` (tags/inputs), `--radius-md: 10px` (buttons/cards), `--radius-lg: 14px` (main downloader shell).
- **Elevation:** Flat matte surfaces with 1px borders; subtle shadow only on the main input shell and slide-over History drawer.
- **Motion:** Hover and focus transitions plus active extraction spinner/progress only. Zero endless loops or decorative floating animations.
