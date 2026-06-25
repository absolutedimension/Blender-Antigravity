/**
 * Trigun Studio — Brand Configuration
 *
 * The three Gunas of Sankhya philosophy become three creative pillars:
 *   RAJAS   — energy, motion, music (Healing Music — existing)
 *   TAMAS   — presence, voice, embodiment (AI Avatar — new)
 *
 * Import anywhere:
 *   import { BRAND, PILLARS, PALETTE } from '@trigunai/studio-sdk/brand'
 */

// ── Platform identity ────────────────────────────────────────────────────────

export const BRAND = {
  name:        'Trigun Studio',
  shortName:   'Trigun Studio',
  company:     'TrigunAI',
  tagline:     'Your practice. Published.',
  philosophy:  'From breath to broadcast — in the time it takes to meditate.',
  mission:     'We don\'t make AI for everyone. We make AI for the people who are healing the world.',
  position:    'Trigun Studio is where spiritual creators come to make their wisdom visible — in motion, in music, in their own voice.',
  domain:      'trigunai.com',
  audience:    'Spiritual teachers, healers, yoga instructors, meditation guides, sound healers, Vedic astrologers, breathwork facilitators',
}

// ── The three Guna pillars ───────────────────────────────────────────────────

export const PILLARS = {
  RAJAS: {
    id:          'rajas',
    guna:        'Rajas',
    meaning:     'Energy · Motion · Transformation',
    product:     'Healing Music Studio',
    label:       'RAJAS — Sacred Sound',
    tagline:     'Compose music that carries your frequency.',
    description: 'Generate ambient, devotional, and healing music in your tradition. Binaural beats, mantra loops, Solfeggio frequencies — scored to your intention.',
    icon:        '◈',
    accentColor: '#d19a0a',
  },

  TAMAS: {
    id:          'tamas',
    guna:        'Tamas',
    meaning:     'Presence · Stillness · Embodiment',
    product:     'Speaking Avatar',
    label:       'TAMAS — Presence & Voice',
    tagline:     'Be present for your students — even when you\'re not there.',
    description: 'Upload your photo. Type your teaching. Your avatar speaks it — in your face, your expression, any language, any time.',
    icon:        '◉',
    accentColor: '#7c3aed',
  },
}

// ── Nav labels (for the studio header) ──────────────────────────────────────

export const NAV = {
  studio:  { label: 'Studio',       icon: '◈' },
  music:   { label: 'Healing Music',icon: '♫',  pillar: 'RAJAS'  },
  library: { label: 'Music Library',icon: '◧'  },
  avatar:  { label: 'AI Avatar',    icon: '◉',  pillar: 'TAMAS'  },
  projects:{ label: 'Projects',     icon: '▣'  },
}

// ── Copy strings for UI ──────────────────────────────────────────────────────

export const COPY = {
  avatar: {
    emptyState:   'Upload a clear face photo and enter the teaching your avatar should speak.',
    generating:   'Your presence is being rendered…',
    donePrompt:   'Your speaking avatar is ready.',
    uploadLabel:  'YOUR PHOTO',
    uploadHint:   'Drop a face photo here',
    uploadCta:    'or click to browse',
    textLabel:    'WHAT SHOULD YOUR AVATAR TEACH?',
    textHint:     'Type the words your avatar will speak…',
    voiceLabel:   'VOICE',
    speedLabel:   'SPEECH SPEED',
    qualityLabel: 'QUALITY',
    generateCta:  '◉ Speak the Teaching',
    downloadBtn:  '⬇ Download MP4',
    newBtn:       '← New Avatar',
    poweredBy:    'Powered by SadTalker + edge-tts · Azure Tesla T4 · ~45–90 sec',
    gpuOnline:    'GPU · Tesla T4 · Online',
    gpuChecking:  'Checking GPU…',
    gpuOffline:   'GPU Offline',
  },

  shared: {
    shaderControls:  'VISUAL CONTROLS',
    detectedLabel:   'DETECTED',
    pipelineLabel:   'PIPELINE',
    errorPrefix:     'Something went wrong: ',
  },
}

// ── Tone guidelines (for LLM prompts and copywriters) ───────────────────────

export const TONE = {
  voice:       'Warm, grounded, and quietly confident. No hype. No hustle. Reverent without being religious.',
  avoidWords:  ['productivity', 'workflow', 'optimize', 'leverage', 'synergy', 'game-changer', 'disruptive'],
  useWords:    ['practice', 'teaching', 'sacred', 'wisdom', 'presence', 'lineage', 'community', 'published'],
  persona:     'You are a devoted student who also happens to be a master technologist. You speak to teachers, not to "users".',
}
