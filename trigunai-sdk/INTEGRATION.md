# Integrating into studio.trigunai.com

## Step 1 — Copy the SDK into your project

```bash
cp -r trigunai-sdk/src  your-shaderstudio-repo/src/sdk
```

Or if you publish to npm:
```bash
npm install @trigunai/studio-sdk
```

---

## Step 2 — Add the API backend URL to your env

In your ShaderStudio `.env`:
```
VITE_LOGO3D_API=https://api.trigunai.com      # your Logo3D FastAPI server
```

---

## Step 3 — Create the shared client (do this once)

```js
// src/lib/trigunaiClient.js
import { TrigunAIClient } from './sdk'

export const trigunaiClient = new TrigunAIClient({
  baseUrl: import.meta.env.VITE_LOGO3D_API || 'http://localhost:8000'
})
```

---

## Step 4 — Add two new nav items to your existing header

Your current nav (from the screenshot):
```
Studio | Create Shader | Healing Music | Music Library | Projects
```

Add two more:
```jsx
// In your Navbar/Header component — wherever you render nav links
import { useState } from 'react'

// Add to your existing nav state
const [activeTab, setActiveTab] = useState('studio')

// Add these two nav items alongside your existing ones:
<NavItem 
  label="3D Logo"
  icon="✦"
  active={activeTab === '3dlogo'}
  onClick={() => setActiveTab('3dlogo')}
/>
<NavItem
  label="AI Avatar"  
  icon="◉"
  active={activeTab === 'avatar'}
  onClick={() => setActiveTab('avatar')}
/>
```

---

## Step 5 — Render the panels in your main content area

```jsx
// In your main layout / page component
import { Logo3DPanel, AvatarSpeakerPanel } from './sdk'
import { trigunaiClient } from './lib/trigunaiClient'

export function StudioApp() {
  const [activeTab, setActiveTab] = useState('studio')

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100vh' }}>
      
      {/* Your existing navbar */}
      <Navbar activeTab={activeTab} onTabChange={setActiveTab} />

      {/* Main content area */}
      <div style={{ flex: 1, overflow: 'hidden' }}>

        {/* Your existing Studio tab */}
        {activeTab === 'studio' && <YourExistingShaderStudio />}

        {/* ── NEW: 3D Logo Generator ── */}
        {activeTab === '3dlogo' && (
          <Logo3DPanel
            client={trigunaiClient}
            style={{ height: '100%' }}
          />
        )}

        {/* ── NEW: Speaking Avatar ── */}
        {activeTab === 'avatar' && (
          <AvatarSpeakerPanel
            client={trigunaiClient}
            style={{ height: '100%' }}
          />
        )}

      </div>
    </div>
  )
}
```

That's it. **Two imports, two JSX lines.**

---

## Step 6 — Add the spin keyframe (if not already in your global CSS)

```css
/* In your global CSS / index.css */
@keyframes spin {
  to { transform: rotate(360deg); }
}
```

---

## Step 7 — Deploy the Logo3D backend

The Logo3D FastAPI backend needs to run somewhere reachable.
Best option: deploy it on the same Azure GPU machine where SadTalker runs.

```bash
# On the Azure machine (20.17.162.96)
git clone your-repo /home/azureuser/logo3d-api
cd /home/azureuser/logo3d-api/backend
pip install -r requirements.txt

# Create systemd service
sudo tee /etc/systemd/system/logo3d-api.service << EOF
[Unit]
Description=Logo3D FastAPI
After=network.target

[Service]
User=azureuser
WorkingDirectory=/home/azureuser/logo3d-api/backend
ExecStart=/home/azureuser/logo3d-api/venv/bin/uvicorn server:app --host 127.0.0.1 --port 8090
Restart=on-failure

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl enable logo3d-api
sudo systemctl start logo3d-api
```

Then add to nginx on the GPU machine:
```nginx
location /logo3d/ {
    proxy_pass http://127.0.0.1:8090/;
    proxy_read_timeout 700s;
    client_max_body_size 50M;
}
```

Your `VITE_LOGO3D_API` becomes: `http://20.17.162.96/logo3d`

---

## API Reference

### TrigunAIClient

```js
const client = new TrigunAIClient({ baseUrl: 'https://...' })

// Logo3D
await client.uploadLogo(imageFile)          // → { job_id }
client.wsUrl(jobId)                          // → WebSocket URL for progress
client.modelUrl(jobId)                       // → GLB download URL

// Speaking Avatar
await client.generateSpeakingAvatar(
  imageFile,
  "Text to speak",
  { voice, rate, pitch, enhancer }
)                                            // → MP4 Blob

await client.getVoices('en')                // → { voices: [...] }
await client.getGpuHealth()                  // → { status: 'ok' | 'unreachable' }
```

### Hooks (for custom UI)

```jsx
// Logo3D hook — build your own UI around this
const { generate, loadDemo, status, glbUrl, params, loading, error, logs } = useLogo3D(client)

// Avatar hook — build your own UI around this  
const { speak, reset, download, loading, stage, progress, videoUrl, error, gpuStatus } = useAvatarSpeaker(client)
```

### Components (drop-in panels, zero config)

```jsx
<Logo3DPanel client={client} />        // Full panel with Three.js viewer + controls
<AvatarSpeakerPanel client={client} /> // Full panel with video player + controls
```
