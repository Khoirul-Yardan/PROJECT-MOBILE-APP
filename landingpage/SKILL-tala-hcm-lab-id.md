---
name: design-tala-hcm-lab-id
description: Design system extracted from Tala · Asisten AI untuk dosen PENS (https://tala.hcm-lab.id/). Use when building UI that should match this brand's visual identity.
triggers:
  - "Tala · Asisten AI untuk dosen PENS"
  - "tala-hcm-lab-id"
  - "design like Tala · Asisten AI untuk dosen PENS"
  - "Tala · Asisten AI untuk dosen PENS風"
source: https://tala.hcm-lab.id/
extractedAt: 2026-12-10T04:44:35.777Z
tags: ["light", "rounded", "colorful", "serif"]
---
# Design System Inspired by Tala · Asisten AI untuk dosen PENS

> Auto-extracted from `https://tala.hcm-lab.id/` on 2026-12-10

## 1. Visual Theme & Atmosphere

Friendly, approachable design with rounded shapes and generous whitespace.

The hero section leads with "Asisten akademik untuk dosen PENS.Dari bertanya sampai mengisi MIS." followed by "Tala menjawab pertanyaan, membuka presensi ETHOL sesuai jadwal, dan menyiapkan Kinerja PBM untuk And".

**Key Characteristics:**
- ui-serif as the heading font
- Inter as the body font for all running text
- Heading weight 400, letter-spacing -1.152px
- Light/white background (#f7f7f5) as the primary canvas
- Primary accent `#b05500` used for CTAs and brand highlights
- 4 shadow level(s) detected — tinted shadows
- Rounded corners (50px+) creating a friendly, approachable feel
- Tags: light, rounded, colorful, serif

## 2. Color Palette & Roles

### Primary
- **Primary Accent** (`#b05500`) · `--color-primary`: Brand color, CTA backgrounds, link text, interactive highlights.
- **Secondary Accent** (`#3b6fe0`) · `--color-secondary`: Secondary brand, hover states, complementary highlights.
- **Background** (`#f7f7f5`) · `--color-bg`: Page background, primary canvas.
- **Background Secondary** (`#e9e9ec`) · `--color-bg-secondary`: Cards, surfaces, alternating sections.

### Text
- **Text Primary** (`#17181c`) · `--color-text`: Headings and body text.
- **Text Secondary** (`#666666`) · `--color-text-secondary`: Muted text, captions, placeholders.

### Borders & Surfaces
- **Border** (`#e9e9ec`) · `--color-border`: Dividers, outlines, input borders.

### Full Extracted Palette

| # | Hex | CSS Variable | Role | Area | Contrast |
|---|---|---|---|---|---|
| 1 | `#ffffff` | `--palette-1` | button | large | text-dark |
| 2 | `#e9e9ec` | `--palette-2` | block | large | text-dark |
| 3 | `#b05500` | `--palette-3` | text-accent | medium | text-light |
| 4 | `#f1f4f8` | `--palette-4` | block | medium | text-dark |
| 5 | `#3fa55b` | `--palette-5` | badge | small | text-light |
| 6 | `#3b6fe0` | `--palette-6` | badge | small | text-light |
| 7 | `#14213d` | `--palette-7` | text-accent | small | text-light |
| 8 | `#e07a1f` | `--palette-8` | badge | small | text-dark |
| 9 | `#7c5bd6` | `--palette-9` | badge | small | text-light |
| 10 | `#2a8c9c` | `--palette-10` | badge | small | text-light |
| 11 | `#8a3f00` | `--palette-11` | text-accent | small | text-light |
| 12 | `#1f2f4f` | `--palette-12` | text-accent | small | text-light |
| 13 | `#d9547a` | `--palette-13` | badge | small | text-dark |
| 14 | `#d9a21b` | `--palette-14` | badge | small | text-dark |

## 3. Typography Rules

- **Heading Font:** `ui-serif`, sans-serif
- **Body Font:** `Inter` (web font)

### Type Hierarchy

| Role | Font | Size | Weight | Line Height | Letter Spacing |
|---|---|---|---|---|---|
| H1 | ui-serif | 57.6px | 400 | 62.208px | -1.152px |
| H2 | ui-serif | 40px | 400 | 46px | -0.6px |
| H3 | Inter | 16.8px | 600 | 26.88px | -0.168px |
| Body | Inter | 16.8px | 400 | 26.88px | normal |
| Small | Inter | 12.48px | 400 | 19.968px | normal |

### Type Scale

| Token | Size | Suggested Usage |
|---|---|---|
| Display | `57.6px` | headings |
| H1 | `40px` | headings |
| H2 | `18.4px` | headings |
| H3 | `16.8px` | headings |
| H4 | `16px` | headings |
| Body L | `15.68px` | body / supporting text |
| Body | `15.2px` | body / supporting text |
| Small | `14.72px` | body / supporting text |
| XS | `14.4px` | body / supporting text |
| Caption | `14.08px` | body / supporting text |

## 4. Component Stylings

### Primary Button

```css
.btn-primary {
  background: #ffffff;
  color: #14213d;
  border-radius: 50px;
  padding: 0px 0px;
  font-size: 13.3333px;
  font-weight: 400;
  border: 0.8px solid rgba(255, 255, 255, 0.7);
  cursor: pointer;
}
```

### Pill Button

```css
.btn-pill {
  background: #ffffff;
  color: #17181c;
  border-radius: 999px;
  padding: 0px 24px;
  font-size: 15.68px;
  font-weight: 600;
  border: none;
  cursor: pointer;
}
```

### Filled Button

```css
.btn-filled {
  background: #ffffff;
  color: #17181c;
  border-radius: 16px;
  padding: 0px 0px;
  font-size: 16px;
  font-weight: 400;
  border: 0.8px solid rgb(228, 228, 224);
  cursor: pointer;
}
```

### Filled Button 2

```css
.btn-filled-2 {
  background: #b05500;
  color: #ffffff;
  border-radius: 16px;
  padding: 11px 11px;
  font-size: 13.76px;
  font-weight: 600;
  border: 0.8px solid rgba(0, 0, 0, 0);
  cursor: pointer;
}
```

### Pill Button 2

```css
.btn-pill-2 {
  background: transparent;
  color: #5d6470;
  border-radius: 999px;
  padding: 7px 14px;
  font-size: 13.12px;
  font-weight: 600;
  border: 0.8px solid rgb(228, 228, 224);
  cursor: pointer;
}
```

### Pill Button 3

```css
.btn-pill-3 {
  background: #b05500;
  color: #ffffff;
  border-radius: 999px;
  padding: 0px 24px;
  font-size: 15.68px;
  font-weight: 600;
  border: none;
  cursor: pointer;
}
```

### Card

```css
.card {
  background: #ffffff;
  border-radius: 16px;
  padding: 14px;
  box-shadow: rgba(20, 20, 30, 0.06) 0px 1px 2px 0px, rgba(20, 20, 30, 0.22) 0px 12px 32px -14px;
}
```

## 5. Layout Principles

- **Base spacing unit:** `7px` — use multiples (14px, 21px, 28px, etc.)

### Spacing Scale (extracted from real elements)

| Token | Value | Role |
|---|---|---|
| spacing-1 | `7px` | element |
| spacing-2 | `18px` | element |
| spacing-3 | `28px` | card |
| spacing-4 | `2px` | element |
| spacing-5 | `3px` | element |
| spacing-6 | `12px` | element |
| spacing-7 | `4px` | element |
| spacing-8 | `8px` | element |

### Border Radius Scale

| Token | Value | Element |
|---|---|---|
| radius-card | `50px` | card |
| radius-card | `16px` | card |
| radius-button | `10px` | button |
| radius-card | `20px` | card |
| radius-card | `37px` | card |
| radius-card | `46px` | card |

## 6. Depth & Elevation

| Level | Shadow | Usage |
|---|---|---|
| Low | `rgba(20, 20, 30, 0.06) 0px 1px 2px 0px, rgba(20, 20, 30, 0.22) 0px 12px 32px -14...` | Cards, subtle elevation |
| Deep | `rgba(10, 10, 40, 0.6) 0px 8px 28px -10px` | Hero sections, deep layers |
| Deep | `rgba(20, 22, 52, 0.55) 0px 40px 80px -30px, rgba(0, 0, 0, 0.06) 0px 0px 0px 1px ...` | Hero sections, deep layers |
| Low | `rgba(176, 85, 0, 0.933) 0px 0px 0px 0.802517px` | Cards, subtle elevation |

> **Note:** This site uses chromatic (color-tinted) shadows rather than pure black — this is a deliberate brand choice that adds warmth to elevation.

## 7. Do's and Don'ts

### Do
- Use `#f7f7f5` as the primary background color
- Use `ui-serif` for all headings and `Inter` for body text
- Use `#b05500` as the single dominant accent/CTA color
- Maintain `7px` as the base spacing unit — all gaps should be multiples
- Use rounded corners (`50px`+) consistently for all interactive elements
- Use serif fonts for headlines to maintain editorial authority
- Embrace bold color combinations — playful energy is the point
- Apply the shadow system for elevation — use the extracted shadow values
- Use weight 400 for headings to match the brand's typographic voice

### Don't
- Don't use colors outside the extracted palette without justification
- Don't substitute ui-serif/Inter with generic alternatives
- Don't use irregular spacing — stick to 7px grid
- Don't use dark/black backgrounds — this is a light-themed design
- Don't use sharp corners — they feel hostile in this rounded design language
- Don't mix in geometric sans-serif headlines — it breaks the editorial tone
- Don't use pure black (#000000) for text — use `#17181c` instead
- Don't add decorative elements not present in the original design — no badges, ribbons, banners, or ornaments unless the source site uses them
- Don't invent UI patterns the source site doesn't have — if the original has no NEW badge, don't add one just because a red is in the palette

## 8. Responsive Behavior

| Breakpoint | Width | Notes |
|---|---|---|
| Mobile | < 640px | Single column, stack sections, reduce font sizes ~80% |
| Tablet | 640–1024px | 2-column where appropriate, maintain spacing ratios |
| Desktop | 1024–1440px | Full layout as designed |
| Wide | > 1440px | Max-width container, center content |

- Touch targets: minimum 44×44px on mobile
- Maintain 7px base unit across breakpoints — only scale multipliers

## 9. Agent Prompt Guide

### Quick Color Reference

```
Background:  #f7f7f5
Text:        #17181c
Accent:      #b05500
Secondary:   #3b6fe0
Border:      #e9e9ec
```

### Example Prompts

1. "Build a hero section with a `#f7f7f5` background, `ui-serif` heading in `#17181c`, and a `#b05500` CTA button with 50px radius."
2. "Create a pricing card using background `#e9e9ec`, border `#e9e9ec`, `Inter` for text, and 21px padding."
3. "Design a navigation bar — `#f7f7f5` background, `#17181c` links, `#b05500` for active state."
4. "Build a feature grid with 3 columns, 21px gap, each card using the card component style."
5. "Create a footer with `#17181c` background, `#f7f7f5` text, and 14px padding."

### Iteration Guide

1. Start with layout structure (sections, grid, spacing)
2. Apply colors from the palette — background first, then text, then accents
3. Set typography — font families, sizes from the type scale, weights
4. Add components — buttons, cards, inputs using the specs above
5. Apply border-radius consistently across all elements
6. Add shadows for depth — use the extracted shadow values, not defaults
7. Check responsive behavior — test mobile and tablet layouts
8. Final pass — verify all colors match, spacing is consistent, fonts are correct

## 10. CSS Custom Properties

> 11 custom properties extracted from `:root` / `html` stylesheets.

### Color Variables

| Variable | Value |
|---|---|
| `--page` | `#F7F7F5` |
| `--card` | `#FFFFFF` |
| `--text` | `#17181C` |
| `--muted` | `#5D6470` |
| `--faint` | `#8A919C` |
| `--line` | `#E4E4E0` |
| `--accent` | `#B05500` |
| `--on-accent` | `#FFFFFF` |
| `--cream` | `#FFE8B3` |
| `--shadow` | `0 1px 2px rgb(20 20 30 / .06), 0 12px 32px -14px rgb(20 20 30 / .22)` |

### Other Variables

| Variable | Value |
|---|---|
| `--serif` | `ui-serif, "New York", "Iowan Old Style", "Charter", Georgia, "Noto Serif", "Times New Roman", serif` |
