/**
 * TrigunAI Innovations Studio — Design Tokens
 *
 * CSS-in-JS tokens for consistent theming across components.
 * Matches ShaderStudio's dark canvas and adds pillar-specific accent palettes.
 *
 * Usage:
 *   import { PALETTE, TYPOGRAPHY, PILLAR_THEME } from '@trigunai/studio-sdk/brand'
 */

// ── Base palette ─────────────────────────────────────────────────────────────

export const PALETTE = {
  // Canvas / backgrounds
  canvas:       '#0a0a12',
  surface:      '#0d0d18',
  surfaceDeep:  '#010214',
  overlay:      'rgba(1,4,22,.78)',

  // Text
  textPrimary:  '#cde4ff',
  textMuted:    'rgba(180,200,230,.55)',
  textDim:      'rgba(180,200,230,.35)',
  textLabel:    'rgba(180,200,230,.4)',

  // Sattva / Logo — electric blue
  sattva:       '#0a74e8',
  sattvaDeep:   '#0644a8',
  sattvaDim:    'rgba(10,116,232,.25)',
  sattvaBorder: 'rgba(10,116,232,.15)',
  sattvaGlow:   'rgba(10,116,232,.35)',

  // Rajas / Music — sacred gold
  rajas:        '#d19a0a',
  rajasDeep:    '#a07208',
  rajasDim:     'rgba(209,154,10,.25)',

  // Tamas / Avatar — deep violet
  tamas:        '#7c3aed',
  tamasDeep:    '#4f1d96',
  tamasDim:     'rgba(124,58,237,.25)',
  tamasBorder:  'rgba(124,58,237,.15)',
  tamasGlow:    'rgba(124,58,237,.35)',

  // Status
  online:       '#40f090',
  warning:      '#f0c040',
  error:        '#f04040',
  info:         '#40a8f0',
  done:         '#40f090',
  rendering:    '#f04090',

  // Navy brand core
  navyCore:     '#031268',
  navyLight:    '#0a1d6e',
}

// ── Typography ────────────────────────────────────────────────────────────────

export const TYPOGRAPHY = {
  fontFamily:   'inherit',                  // inherits from ShaderStudio
  labelSize:    '10px',
  labelSpacing: '1.8px',
  bodySize:     '12px',
  titleSize:    '11px',
  titleSpacing: '2px',
  ctaSize:      '13px',
  ctaWeight:    '700',
  hudSize:      '10px',
}

// ── Shared border-radius tokens ───────────────────────────────────────────────

export const RADIUS = {
  sm:     '6px',
  md:     '8px',
  lg:     '10px',
  xl:     '16px',
  pill:   '20px',
  circle: '50%',
}

// ── Per-pillar theme bundles ──────────────────────────────────────────────────
// Each bundle is self-contained; pass as a prop or spread into component styles.

export const PILLAR_THEME = {
  SATTVA: {
    accent:       PALETTE.sattva,
    accentDeep:   PALETTE.sattvaDeep,
    accentDim:    PALETTE.sattvaDim,
    accentBorder: PALETTE.sattvaBorder,
    accentGlow:   PALETTE.sattvaGlow,
    dropzoneBorder: `2px dashed ${PALETTE.sattvaDim}`,
    primaryBtn: {
      background: `linear-gradient(135deg,${PALETTE.sattva},${PALETTE.sattvaDeep})`,
      boxShadow:  `0 4px 16px ${PALETTE.sattvaGlow}`,
    },
    ring: {
      border:         `3px solid rgba(10,116,232,.2)`,
      borderTopColor: PALETTE.sattva,
    },
  },

  RAJAS: {
    accent:       PALETTE.rajas,
    accentDeep:   PALETTE.rajasDeep,
    accentDim:    PALETTE.rajasDim,
    accentBorder: `rgba(209,154,10,.15)`,
    accentGlow:   `rgba(209,154,10,.35)`,
    dropzoneBorder: `2px dashed ${PALETTE.rajasDim}`,
    primaryBtn: {
      background: `linear-gradient(135deg,${PALETTE.rajas},${PALETTE.rajasDeep})`,
      boxShadow:  `0 4px 16px rgba(209,154,10,.35)`,
    },
    ring: {
      border:         `3px solid rgba(209,154,10,.2)`,
      borderTopColor: PALETTE.rajas,
    },
  },

  TAMAS: {
    accent:       PALETTE.tamas,
    accentDeep:   PALETTE.tamasDeep,
    accentDim:    PALETTE.tamasDim,
    accentBorder: PALETTE.tamasBorder,
    accentGlow:   PALETTE.tamasGlow,
    dropzoneBorder: `2px dashed ${PALETTE.tamasDim}`,
    primaryBtn: {
      background: `linear-gradient(135deg,${PALETTE.tamas},${PALETTE.tamasDeep})`,
      boxShadow:  `0 4px 16px ${PALETTE.tamasGlow}`,
    },
    ring: {
      border:         `3px solid rgba(124,58,237,.2)`,
      borderTopColor: PALETTE.tamas,
    },
  },
}

// ── Shared layout constants ───────────────────────────────────────────────────

export const LAYOUT = {
  sidebarWidth:    '240px',
  sidebarPadding:  '16px 14px',
  sidebarGap:      '10px',
}
