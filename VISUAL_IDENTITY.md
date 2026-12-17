# OpenEye — Visual Identity Rebrand

Companion to [REBRAND_LOG.md](REBRAND_LOG.md). This covers the logo + icon set
that replaces the original mark. Asset filenames are unchanged from the
(name-rebranded) originals, so no code that loads them needed to change — only
the pixel/vector content was overwritten in place.

## Design

An **eye** motif: an orange-gradient almond (the eye) with a navy *stratos*
pupil (`#0E1222`) and a small white specular highlight. The palette is taken
from the app's existing identity so the new mark is consistent with the
untouched UI styling:

- Stratos navy `#0E1222` / gradient `#1C233B → #12172A → #0B0E1A`
- Canopy orange gradient `#FF9A6A → #FF6A35 → #E8532B` (the original favicon
  and docs accent already used this orange)

A single 100×100 SVG master is rasterized (cairosvg) and composited (Pillow)
into each asset at the exact original format and dimensions.

## Assets overwritten in place

| Path | Format | Dimensions | Notes |
|------|--------|------------|-------|
| `docs/favicon.svg` | SVG | 64×64 | eye mark, transparent |
| `clients/linux/packaging/openeye.svg` | SVG | 256×256 | AppImage icon, transparent |
| `assets/openeye-logo-light.png` | PNG | 1836×412 | eye + "OpenEye" wordmark (navy text, orange "Eye") for light bg |
| `assets/openeye-logo-dark.png` | PNG | 1836×412 | eye + "OpenEye" wordmark (white text, orange "Eye") for dark bg |
| `docs/assets/openeye-logo-light.png` | PNG | 1836×412 | docs-site copy of the light logo |
| `docs/assets/openeye-logo-dark.png` | PNG | 1836×412 | docs-site copy of the dark logo |
| `assets/openeye-readme-hero-light.png` | PNG | 1600×800 | light hero: eye + wordmark + "Talk, it clicks." |
| `assets/openeye-readme-hero-dark.png` | PNG | 1600×800 | dark hero (stratos bg) |
| `docs/og.png` | PNG | 1200×630 | social preview (stratos bg + eye + wordmark + tagline) |
| `app/Resources/AppIcon.icns` | ICNS | 1024×1024 | macOS app icon: navy squircle + warm glow + eye; packed multi-size set `ic07`–`ic14` (16/32/64/128/256/512/1024) |

## Verification

- Every asset reopens with the correct format and exact original dimensions.
- Pixel-content assertions confirm each asset contains the expected mark:
  favicon/linux SVG have orange almond + navy pupil; light logo has navy text +
  orange, dark logo has white text + orange; app icon has ~581k navy squircle
  pixels + orange eye; og/heroes have correct bg + text + orange.
- `app/Resources/AppIcon.icns` reopens as a valid ICNS with the modern
  multi-size entry set `TOC, ic07, ic08, ic09, ic10, ic11, ic12, ic13, ic14`.
- No source code was modified for this rebrand (only asset files). Python tree
  still byte-compiles clean.

## Intentionally not regenerated (content assets, not logos/icons)

These contain the prior UI in their pixels but are screenshots / feature
diagrams / a demo recording / third-party sponsor art — not logo or icon
assets, so they are out of the visual-rebrand scope and left byte-for-byte
unchanged (filenames were already rebranded in the name pass):

- `assets/openeye-app-*.png` (5 app screenshots), `assets/openeye-feature-*.png`
  (3 feature diagrams), `assets/openeye-hook-talk-small.gif` (+ docs copy),
  `assets/sponsors/looot-banner-*.png`, `clients/core/fixtures/frame.jpg`.

## Note on `app/scripts/make_icon.swift`

This macOS-only dev generator (AppKit + `iconutil`) draws the legacy "Drop"
glyph geometry. It is **not** invoked by `make app` (the build only copies the
checked-in `AppIcon.icns`), and `swift`/`swiftc` are unavailable in this Linux
sandbox, so it was left unedited rather than ship an unverified Swift change.
The shipped `app/Resources/AppIcon.icns` is already the OpenEye eye icon.
Updating the generator to draw the eye is a macOS-side follow-up:
`swift app/scripts/make_icon.swift` (it writes `app/Resources/AppIcon.icns`).
