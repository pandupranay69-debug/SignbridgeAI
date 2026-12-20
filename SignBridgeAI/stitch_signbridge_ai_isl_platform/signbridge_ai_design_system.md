---
name: "SignBridge AI — Dark Editorial Accessibility System"
description: "A dark editorial, human-centered design system for SignBridge AI pairing DM Sans display typography and Inter body copy with sophisticated charcoal surfaces (#171C22, #1D252C, #222B32, #29343B), crisp ivory ink (#F3F2EE), and muted pastel accents (#A9D6C5, #C9B9E8, #E8BFC6, #E8D4AC)."
---

## Overview

SignBridge AI is a dark editorial, human-centered Indian Sign Language (ISL) recognition and speech platform. Defaulting to **dark mode** across every screen and component, it uses expressive **DM Sans** headings, **Inter** body typography, asymmetrical compositions, thin hairline separators (`#354149`), generous whitespace, and authentic ISL photography. Sophisticated charcoal surfaces (`#171C22`, `#1D252C`, `#222B32`, `#29343B`) are paired with crisp ivory text (`#F3F2EE`) and muted pastel accents (**#A9D6C5**, **#C9B9E8**, **#E8BFC6**, **#E8D4AC**). No white or light backgrounds, bright turquoise, neon colours, purple gradients, or glassmorphism are permitted.

## Colors

- **Main Background (`#171C22`):** Primary dark editorial canvas (`background`, `surface`).
- **Sidebar Background (`#1D252C`):** Persistent navigation rail and secondary framing (`surface-container-lowest`).
- **Main Content Surface (`#222B32`):** Primary content panels, workspace containers, and tables (`surface-container-low`).
- **Secondary Surface (`#29343B`):** Elevated editorial bands, hover states, and input fields (`surface-container`, `surface-bright`).
- **Primary Accent (`#A9D6C5`):** Muted sage-mint pastel (`primary`) for primary CTAs, active indicators, and key predictions (`on-primary: #171C22`).
- **Secondary Accent (`#C9B9E8`):** Muted lavender pastel (`secondary`) for secondary highlights and media/landmark accents (`on-secondary: #171C22`).
- **Soft Pink Accent (`#E8BFC6`):** Muted rose pastel (`tertiary`) for subtle editorial callouts and status badges.
- **Highlight Accent (`#E8D4AC`):** Warm sand pastel (`warning`) for attention states and technical highlights.
- **Text & Borders:** Main text `#F3F2EE` (`on-surface`), Secondary text `#A8B2B4` (`on-surface-variant`), and Hairline Borders `#354149` (`outline-variant`).

```yaml
colors:
  success: "#A9D6C5"
  on-success: "#171C22"
  success-container: "#233834"
  on-success-container: "#A9D6C5"
  warning: "#E8D4AC"
  on-warning: "#171C22"
  warning-container: "#3A3324"
  on-warning-container: "#E8D4AC"
  light:
    primary: "#145B57"
    on-primary: "#FFFFFF"
    primary-container: "#E5F7F3"
    on-primary-container: "#145B57"
    secondary: "#40E0D0"
    on-secondary: "#253534"
    secondary-container: "#E5F7F3"
    on-secondary-container: "#145B57"
    tertiary: "#3A5452"
    on-tertiary: "#FFFFFF"
    tertiary-container: "#E9F0ED"
    on-tertiary-container: "#253534"
    error: "#B83232"
    on-error: "#FFFFFF"
    error-container: "#FCE8E8"
    on-error-container: "#7A1E1E"
    background: "#F5F8F6"
    on-background: "#253534"
    surface: "#F5F8F6"
    surface-dim: "#E3EAE6"
    surface-bright: "#FFFFFF"
    surface-container-lowest: "#FFFFFF"
    surface-container-low: "#F5F8F6"
    surface-container: "#E5F7F3"
    surface-container-high: "#D3EFE9"
    surface-container-highest: "#C0E7DF"
    on-surface: "#253534"
    surface-variant: "#DCE5E1"
    on-surface-variant: "#4F605E"
    outline: "#6E807E"
    outline-variant: "#DCE5E1"
    inverse-surface: "#145B57"
    inverse-on-surface: "#FFFFFF"
    inverse-primary: "#40E0D0"
  dark:
    primary: "#A9D6C5"
    on-primary: "#171C22"
    primary-container: "#29343B"
    on-primary-container: "#A9D6C5"
    secondary: "#C9B9E8"
    on-secondary: "#171C22"
    secondary-container: "#2F2B3D"
    on-secondary-container: "#C9B9E8"
    tertiary: "#E8BFC6"
    on-tertiary: "#171C22"
    tertiary-container: "#3B2D32"
    on-tertiary-container: "#E8BFC6"
    error: "#E8BFC6"
    on-error: "#171C22"
    error-container: "#3F2329"
    on-error-container: "#F7D2D7"
    background: "#171C22"
    on-background: "#F3F2EE"
    surface: "#171C22"
    surface-dim: "#12161B"
    surface-bright: "#29343B"
    surface-container-lowest: "#1D252C"
    surface-container-low: "#222B32"
    surface-container: "#29343B"
    surface-container-high: "#313D45"
    surface-container-highest: "#39464F"
    on-surface: "#F3F2EE"
    surface-variant: "#354149"
    on-surface-variant: "#A8B2B4"
    outline: "#6B7A84"
    outline-variant: "#354149"
    inverse-surface: "#29343B"
    inverse-on-surface: "#F3F2EE"
    inverse-primary: "#A9D6C5"
```

## Typography

**DM Sans** brings confident, editorial character to display titles, page headers, and detected sign words. **Inter** provides crisp legibility for body prose, navigation, and form controls. **Geist Mono** formats confidence percentages, frame counts, and landmark dimensions.

```yaml
typography:
  display-lg:
    fontFamily: "DM Sans"
    fontSize: 48px
    fontWeight: 700
    lineHeight: 54px
    letterSpacing: -0.8px
  display-lg-mobile:
    fontFamily: "DM Sans"
    fontSize: 34px
    fontWeight: 700
    lineHeight: 40px
    letterSpacing: -0.5px
  display-md:
    fontFamily: "DM Sans"
    fontSize: 36px
    fontWeight: 700
    lineHeight: 44px
    letterSpacing: -0.5px
  display-md-mobile:
    fontFamily: "DM Sans"
    fontSize: 28px
    fontWeight: 700
    lineHeight: 34px
    letterSpacing: -0.3px
  headline-lg:
    fontFamily: "DM Sans"
    fontSize: 28px
    fontWeight: 600
    lineHeight: 36px
    letterSpacing: -0.3px
  headline-md:
    fontFamily: "DM Sans"
    fontSize: 21px
    fontWeight: 600
    lineHeight: 28px
    letterSpacing: -0.2px
  headline-sm:
    fontFamily: "DM Sans"
    fontSize: 17px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: 0px
  body-lg:
    fontFamily: "Inter"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 26px
    letterSpacing: 0px
  body-md:
    fontFamily: "Inter"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 22px
    letterSpacing: 0px
  body-sm:
    fontFamily: "Inter"
    fontSize: 13px
    fontWeight: 400
    lineHeight: 19px
    letterSpacing: 0px
  label-lg:
    fontFamily: "Inter"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0px
  label-md:
    fontFamily: "Inter"
    fontSize: 13px
    fontWeight: 500
    lineHeight: 18px
    letterSpacing: 0.1px
  label-sm:
    fontFamily: "Inter"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0.2px
  mono-md:
    fontFamily: "Geist Mono"
    fontSize: 14px
    fontWeight: 500
    lineHeight: 20px
    letterSpacing: 0px
  mono-sm:
    fontFamily: "Geist Mono"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0px
```

## Layout & Spacing

Auth pages (Login and Sign Up) use a balanced 50/50 split-screen layout. Application screens (Dashboard, Sign Recognition Workspace, Recognition History, About Project) share a persistent `256px` sidebar and top header shell on a `4px`/`8px` spacing grid with generous breathing room.

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 48px
  page-margin: 24px
```

## Elevation & Depth

Surfaces are flat and architectural, relying on thin `1px` hairline separators (`#354149`), generous whitespace, and tonal contrast between Main Background (`#171C22`), Sidebar (`#1D252C`), Content Surface (`#222B32`), Secondary Surface (`#29343B`), and muted pastel accents (`#A9D6C5`, `#C9B9E8`, `#E8BFC6`, `#E8D4AC`). Heavy drop shadows, bright turquoise, neon glows, purple gradients, glassmorphism, and decorative floating elements are strictly prohibited.

## Shapes

Sharp, restrained editorial radii keep the focus on typography and photography: `2px` (`sm`) for small badges and dividers, `4px` (`DEFAULT`) for buttons, inputs, and sidebar links, `6px` (`md`) for structured panels and media frames, and `9999px` (`full`) only for compact sign pills and user avatars.

```yaml
rounded:
  sm: 2px
  DEFAULT: 4px
  md: 6px
  lg: 8px
  xl: 10px
  full: 9999px
```

## Motion & Micro-interaction

Subtle `150ms` transitions for hover and focus states, and `300ms` smooth progress fills for recognition inference.

```yaml
motion:
  state-change:
    duration: 150ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 220ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  progress-fill:
    duration: 300ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
```

## Voice & Content Strategy

- **Tone of voice:** Warm, calm, trustworthy, and practical. Focus on clarity and accessibility rather than hype.
- **Capitalisation:** Sentence case for descriptions and subtitles; Title Case for navigation and primary actions; UPPERCASE for the detected sign word (`HAPPY`).

## Components

- `components/button.html` — `button-primary`, `button-secondary`, `button-primary-disabled`, `button-icon`, `button-with-icon`
- `components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- `components/table.html` — `table-standard`, `table-interactive`
- `components/tabs.html` — `tabs-horizontal`, `tabs-with-icon`
- `components/alert.html` — `alert-info`, `alert-warning`, `alert-error`
