# TrigunAI Innovations Studio — Brand Positioning

> For developers and designers transferring this SDK into the TrigunAI codebase.

---

## The Rename

**ShaderStudio → TrigunAI Innovations Studio**

Short form: **Trigun Studio**

This is not a cosmetic rename. It is a strategic realignment. The platform moves from a generic creative tool to a vertical AI studio purpose-built for spiritual content creators.

---

## The Name

**Trigun** is the anglicized form of **Triguna** — the three qualities (Gunas) in Sankhya philosophy that compose all of nature:

| Guna | Quality | Creative Meaning |
|---|---|---|
| **Sattva** | Clarity · Light · Purity | Visual identity — the form of wisdom |
| **Rajas** | Energy · Motion · Transformation | Sound and music — the movement of wisdom |
| **Tamas** | Presence · Stillness · Embodiment | Voice and avatar — the person behind wisdom |

The logo — a triskelion of three spinning blades — is the Triguna made visible.

---

## Primary Tagline

> **Your practice. Published.**

Four words. No jargon. The word "practice" does double duty: it honors the spiritual tradition (yoga practice, meditation practice, healing practice) and quietly promises that the workflow itself becomes effortless.

---

## Philosophy Line

> **From breath to broadcast — in the time it takes to meditate.**

Used on the landing page hero, onboarding screens, and marketing. Conveys speed without the word "fast". Grounds technology in spiritual rhythm.

---

## Mission

> We don't make AI for everyone. We make AI for the people who are healing the world.

This is the internal compass. Every feature decision asks: *does this serve a healer, a teacher, a guide?* If not, it doesn't belong.

---

## One-Sentence Position

> TrigunAI Innovations Studio is where spiritual creators come to make their wisdom visible — in 3D, in motion, in their own voice.

---

## The Problem We Solve

The spiritual creator economy has a content gap: teachers who hold decades of lineage knowledge cannot produce content at the rate the platforms demand. They are not comfortable with cameras. They do not have production teams. They do not speak algorithm.

The market has commoditized content production everywhere *except* here. That is the gap.

TrigunAI is the first tool that treats the **teacher as the product** — not the editor, not the thumbnail, not the hook. The AI does the broadcast layer; the human supplies the depth.

---

## Target Audience

| Who | Examples |
|---|---|
| Yoga instructors | Studio owners, online teachers, 200/500 RYT certified |
| Meditation guides | Mindfulness coaches, MBSR teachers, breathwork facilitators |
| Sound healers | Singing bowl practitioners, mantra musicians, nada yoga |
| Vedic practitioners | Astrologers, Ayurvedic consultants, Jyotishi |
| Spiritual teachers | Non-denominational wisdom holders, retreat leaders |
| Healing professionals | Energy workers, Reiki masters, somatic therapists |

**What they share:** they have wisdom but not production capacity. They are drawn to authenticity over polish. They serve communities of 50–50,000 followers. They monetize through courses, retreats, memberships, and 1:1 sessions.

---

## The Three Pillars

### ✦ SATTVA — Visual Identity
**Product:** 3D Logo Generator

Turn a flat logo or hand-drawn symbol into a living, animated 3D identity.

*"Your symbol, made sacred in three dimensions."*

Sattva is clarity. The first thing a student sees is the teacher's symbol. It should carry the same weight as the teaching itself.

**Color:** Electric blue `#0a74e8`

---

### ◈ RAJAS — Sacred Sound
**Product:** Healing Music Studio (existing)

Generate ambient, devotional, and healing music in any tradition.

*"Compose music that carries your frequency."*

Rajas is motion and energy. Music is how teachings travel. Binaural beats, mantra loops, Solfeggio frequencies — scored to intention, not to taste.

**Color:** Sacred gold `#d19a0a`

---

### ◉ TAMAS — Presence & Voice
**Product:** AI Speaking Avatar

Upload a photo. Type a teaching. Your avatar speaks it — in your face, in any language, any time.

*"Be present for your students — even when you're not there."*

Tamas is often mistranslated as "darkness" or "inertia." In its balanced form it is *stillness, density, presence* — the quality of the teacher who holds the room simply by being in it. The avatar extends that presence across time zones and time itself.

**Color:** Deep violet `#7c3aed`

---

## Tone of Voice

**The voice is:** warm, grounded, quietly confident. Never hype. Never hustle. Reverential without being religious.

**Write as:** a devoted student who also happens to be a master technologist. Speak *to* teachers, not *at* users.

**Words we use:** practice, teaching, sacred, wisdom, presence, lineage, community, published, guide, tradition, frequency, intention

**Words we avoid:** productivity, workflow, optimize, leverage, synergy, game-changer, disruptive, scale, pipeline, output

---

## Colors

| Token | Hex | Usage |
|---|---|---|
| `sattva` | `#0a74e8` | 3D Logo features, primary CTA |
| `rajas` | `#d19a0a` | Music features, gold accents |
| `tamas` | `#7c3aed` | Avatar features, violet accents |
| `canvas` | `#0a0a12` | App background |
| `surface` | `#0d0d18` | Sidebar, panel background |
| `navyCore` | `#031268` | Brand navy, logo materials |
| `textPrimary` | `#cde4ff` | All body text |

---

## For Developers

All brand constants are importable from the SDK:

```js
import {
  BRAND,        // name, tagline, mission, position
  PILLARS,      // SATTVA, RAJAS, TAMAS — label, icon, color, copy
  NAV,          // nav item labels and icons
  COPY,         // all UI strings (logo3d, avatar, shared)
  TONE,         // voice guidelines, word lists
  PALETTE,      // all color tokens
  PILLAR_THEME, // per-pillar CSS-in-JS bundles
  TYPOGRAPHY,   // font sizes, weights, letter-spacing
  LAYOUT,       // sidebar dimensions
} from '@trigunai/studio-sdk'
```

When adding new features, place them under one of the three Guna pillars. If a feature spans pillars, default to SATTVA (visual) as the primary and cross-link from the others.

---

## Content Strategy Principle

The business model for spiritual creators is fundamentally vertical: one teacher, deep expertise, a specific community. This is the opposite of horizontal platforms (Instagram, YouTube) that reward breadth and frequency.

TrigunAI makes vertical publishing sustainable. One teaching, beautifully produced, distributed across formats — text, voice, video, 3D — becomes a week of content. The teacher stays in the teaching. The AI handles the broadcast.

**The moat is not the AI. The moat is understanding this creator.**

---

*Last updated: April 2026*
*Transfer this file to your brand/marketing directory in the TrigunAI codebase.*
