# PRD: Trigun Studio — Brand & Landing Page Update

**Scope:** Brand rename + landing page copy/design only. No feature changes.
**Target app:** studio.trigunai.com
**Features already live:** Avatar, Music, Shader — do not touch.

---

## 1. Platform Rename

Find every occurrence of the old name and replace:

| Old | New |
|---|---|
| ShaderStudio | Trigun Studio |
| TrigunAI Innovations Studio | Trigun Studio |
| Shader Studio | Trigun Studio |

Locations to check:
- Browser `<title>` tag
- Header / navbar logo text
- `<meta name="description">`
- Footer brand line
- Any `<h1>` hero heading
- `document.title` if set dynamically in JS
- `package.json` `name` / `description` field (cosmetic only, no functional effect)

---

## 2. Tagline

Add this as a subtitle directly under the "Trigun Studio" header/logo wherever the brand name appears:

```
Your practice. Published.
```

If a tagline already exists, replace it. If no tagline exists, add one as a `<p>` or `<span>` directly below the brand name.

---

## 3. Meta Description

```html
<meta name="description" content="Trigun Studio — where spiritual creators publish their wisdom in music, motion, and their own voice." />
```

---

## 4. Landing Page / Hero Section

The hero is the first thing a visitor sees before logging in or selecting a tool.

### 4.1 Headline

```
Your practice. Published.
```

### 4.2 Sub-headline

```
From breath to broadcast — in the time it takes to meditate.
```

### 4.3 Supporting paragraph (1–2 sentences, shown below the sub-headline)

```
Trigun Studio gives spiritual teachers, healers, and guides the tools
to make their wisdom visible — in music, in motion, in their own voice.
No production team. No camera anxiety. Just your teaching, beautifully made.
```

### 4.4 CTA button (primary)

```
Enter the Studio
```
Link: directs to the main app / login.

### 4.5 CTA button (secondary) [OPTIONAL]

```
See How It Works
```
Link: scrolls to the features section or opens a demo.

---

## 5. Features Section (on the landing page)

### Context for the agent

The name **Trigun** comes from **Triguna** — the three qualities in Sanskrit philosophy (Sattva, Rajas, Tamas) that compose all of nature. The entire brand is built on this framework. There are always exactly three pillars. Never two, never one-and-a-placeholder. The three-card layout is non-negotiable and central to the brand identity.

Add a brief intro line above the three cards:

```
Three tools. Three qualities. One complete practice.
```

---

Three cards in a row — one per Guna pillar. The Trigun framework requires all three. This is the brand architecture, not just a feature list.

Show a small Guna label above each card heading (e.g. "SATTVA", "RAJAS", "TAMAS") in uppercase, letter-spaced, in the pillar's accent color. This is the identity of the platform.

---

### Card 1 — SATTVA · Visual Identity

**Guna label:** SATTVA
**Label color:** `#0a74e8`
**Icon:** ✦
**Heading:** Visual Identity
**Body:**
```
Turn your logo or sacred symbol into a living 3D object — animated,
shaded, ready for your brand. Your identity, made solid.
```
**Badge:** `Coming Soon` — shown as a small pill badge on the card (subtle, not prominent)

---

### Card 2 — RAJAS · Sacred Sound

**Guna label:** RAJAS
**Label color:** `#d19a0a`
**Icon:** ♫
**Heading:** Sacred Sound
**Body:**
```
Generate healing music in your tradition — binaural beats, mantra loops,
ambient frequencies — scored to your intention, not to an algorithm.
```
**Badge:** none (live feature)

---

### Card 3 — TAMAS · Presence & Voice

**Guna label:** TAMAS
**Label color:** `#7c3aed`
**Icon:** ◉
**Heading:** Presence & Voice
**Body:**
```
Upload your photo, type your teaching. Your AI avatar speaks it —
in your face, in any language, for any student, any time.
```
**Badge:** none (live feature)

---

### Card layout notes

- All three cards sit in a single row on desktop, stack vertically on mobile
- Each card has a left or top border in its pillar accent color (2px solid)
- Card background: `rgba(13, 13, 24, 0.8)` with a subtle border `rgba(255,255,255,0.06)`
- The SATTVA card is visually identical to the others — the "Coming Soon" badge is a small top-right pill, not a greyed-out disabled state. The pillar is real; the feature is upcoming.

---

## 6. Footer

### 6.1 Brand line
```
Trigun Studio by TrigunAI
```

### 6.2 Tagline (optional, under brand line)
```
Your practice. Published.
```

### 6.3 Mission line (optional, for about section or footer)
```
We don't make AI for everyone. We make AI for the people who are healing the world.
```

---

## 7. Color Tokens (apply to landing page only, do not change app internals)

The landing page should use these brand colors. If the landing page already has a dark theme, these map directly onto it.

| Role | Hex | Where |
|---|---|---|
| Background | `#0a0a12` | Page background |
| Surface / card | `#0d0d18` | Feature cards, nav bar |
| Text primary | `#cde4ff` | All headings and body |
| Text muted | `rgba(180,200,230,0.55)` | Subtitles, captions |
| RAJAS accent (music) | `#d19a0a` | Music card icon, border |
| TAMAS accent (avatar) | `#7c3aed` | Avatar card icon, border |
| Primary CTA button | `#0a74e8` → `#0644a8` gradient | "Enter the Studio" button |

---

## 8. Typography Guidance

No new fonts needed — use whatever the app already has.

| Element | Style |
|---|---|
| Hero headline | Largest size, white, bold |
| Sub-headline | Medium size, `rgba(180,200,230,0.8)`, regular weight |
| Body paragraph | 14–15px, `rgba(180,200,230,0.6)` |
| Feature card heading | 16–18px, white, semi-bold |
| Feature card body | 13px, muted |
| Labels (RAJAS, TAMAS) | 10px, `letter-spacing: 2px`, uppercase, pillar accent color |

---

## 9. What NOT to Change

- Any existing app functionality (music generator, avatar panel, shader studio)
- Existing routing or auth flow
- Internal component names or file structure
- Any existing user data or settings

---

## 10. Acceptance Criteria

- [ ] Browser tab reads "Trigun Studio" (not ShaderStudio or TrigunAI Innovations Studio)
- [ ] Tagline "Your practice. Published." is visible on the landing page
- [ ] Sub-headline "From breath to broadcast…" is visible on the landing page
- [ ] Hero CTA button reads "Enter the Studio"
- [ ] At least two feature cards are present (RAJAS music + TAMAS avatar)
- [ ] Footer reads "Trigun Studio by TrigunAI"
- [ ] No broken links or missing assets introduced
- [ ] All existing app features still work after the landing page changes
