/**
 * @trigunai/studio-sdk
 * Trigun Studio SDK — Speaking Avatar
 *
 * Quick start:
 *   import { TrigunAIClient, AvatarSpeakerPanel } from '@trigunai/studio-sdk'
 *   const client = new TrigunAIClient({ baseUrl: 'https://api.trigunai.com' })
 */

export { TrigunAIClient }       from './api/client.js'
export { useAvatarSpeaker }     from './hooks/useAvatarSpeaker.js'
export { AvatarSpeakerPanel }   from './components/AvatarSpeakerPanel.jsx'

// Brand
export { BRAND, PILLARS, NAV, COPY, TONE } from './brand/brand-config.js'
export { PALETTE, TYPOGRAPHY, RADIUS, PILLAR_THEME, LAYOUT } from './brand/brand-theme.js'
