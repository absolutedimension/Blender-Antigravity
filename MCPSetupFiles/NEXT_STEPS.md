# 🎯 Final Steps - You're Almost There!

## ✅ What's Already Done

- [x] UV Package Manager installed
- [x] Python 3.10.18 installed
- [x] Blender MCP Server installed
- [x] Blender add-on downloaded
- [x] **Cursor configured with MCP settings** ✨ NEW!
- [x] Startup scripts ready

---

## 📋 What's Left (5 minutes!)

### Step 1: Restart Cursor (Important!)

**You MUST restart Cursor for MCP settings to take effect:**

1. Save any open files
2. Quit Cursor completely: `Cmd + Q`
3. Reopen Cursor
4. Open this project again

After restart, Cursor will recognize the Blender MCP server.

---

### Step 2: Install Blender Add-on

#### 2.1 Open Blender
- Launch Blender from Applications or Launchpad

#### 2.2 Open Preferences
```
Top Menu Bar → Edit → Preferences
```
Or press: `Cmd + ,`

#### 2.3 Go to Add-ons Tab
- In Preferences window, click **"Add-ons"** on the left sidebar

#### 2.4 Install the Add-on
1. Click **"Install..."** button (top right corner)
2. Navigate to: `/Users/deepakkumarrai/Documents/ProceduralInBlender/`
3. Select: **`blender_mcp_addon.py`**
4. Click **"Install Add-on"**

#### 2.5 Enable the Add-on
1. In the search box, type: **"MCP"**
2. Find: **"Interface: Blender MCP"**
3. ✅ **Check the box** to enable it
4. The add-on is now active!

#### 2.6 Verify Installation
1. In Blender's 3D Viewport, press **`N`** to show the sidebar
2. Look for a new tab called **"Blender MCP"**
3. You should see a panel with connection options

---

### Step 3: Start Everything Up!

#### Terminal 1: Start MCP Server

Open Terminal and run:
```bash
cd ~/Documents/ProceduralInBlender
./start_mcp_server.sh
```

**Expected output:**
```
================================================
  Starting Blender MCP Server for Cursor
================================================

✓ Found uv package manager

Starting MCP server...
Default port: 9876

Keep this terminal open while working with Blender!
Press Ctrl+C to stop the server

================================================

BlenderMCP server starting up
Waiting for connections...
```

**⚠️ KEEP THIS TERMINAL OPEN!**

---

#### Blender: Connect to MCP

1. Make sure Blender is open
2. Press **`N`** to show sidebar (if not visible)
3. Click the **"Blender MCP"** tab
4. Click **"Start MCP Server"** or **"Connect"** button
5. Status should change to: ✅ **"Connected"**

---

#### Cursor: Start Creating!

1. Open Cursor (already restarted from Step 1)
2. Open this project: `~/Documents/ProceduralInBlender`
3. Look for MCP indicator (🔌 icon or similar)
4. Start chatting with Claude!

---

## 🧪 Test It!

Once everything is running, try this in Cursor chat:

```
Create a test scene in Blender with:
- A red cube at the center
- A blue sphere to its right
- A green cylinder to its left
- Add a sun light from above
```

You should see the objects appear **instantly** in Blender! 🎉

---

## 🎬 Complete Workflow Example

Let's create something cool to test:

**In Cursor, say:**
```
Create a simple solar system in Blender:
1. A large yellow sphere for the sun (radius 3)
2. A small blue sphere for Earth (radius 0.5) at distance 8
3. A tiny gray sphere for the moon (radius 0.2) at distance 2 from Earth
4. Add an emission material to the sun
5. Set up a dark background
6. Position the camera to see all three objects
```

Then ask:
```
Now animate Earth orbiting around the sun
```

Watch it happen in real-time! 🌍☀️🌙

---

## 🔍 Visual Checklist

Before you start creating:

### MCP Server Terminal
```
✓ Terminal shows "Waiting for connections..."
✓ No error messages
✓ Terminal is still running (not closed)
```

### Blender
```
✓ Blender is open
✓ Sidebar visible (press N)
✓ "Blender MCP" tab visible
✓ Status shows "Connected" (green)
```

### Cursor
```
✓ Cursor restarted
✓ Project opened
✓ MCP indicator visible (optional, might not show icon)
✓ Chat is ready
```

---

## 🚨 Common Issues

### "Command not found: uvx"
**Solution:**
```bash
export PATH="$HOME/.local/bin:$PATH"
./start_mcp_server.sh
```

### Blender shows "Disconnected"
**Solution:**
1. Check MCP server terminal is running
2. Click "Connect" in Blender MCP panel
3. Restart Blender if needed

### Cursor doesn't respond to Blender commands
**Solution:**
1. Did you restart Cursor? (Important!)
2. Check settings: `Cmd + ,` → Search "MCP"
3. Look at Developer Tools: `Help > Toggle Developer Tools > Console`

### Port 9876 already in use
**Solution:**
```bash
# Find what's using the port
lsof -i :9876

# Kill it if needed
kill -9 <PID>

# Or use a different port
uvx blender-mcp --port 8888
```

---

## 📍 File Locations Reference

```
Project:
/Users/deepakkumarrai/Documents/ProceduralInBlender/

Blender Add-on:
/Users/deepakkumarrai/Documents/ProceduralInBlender/blender_mcp_addon.py

Cursor Settings:
~/Library/Application Support/Cursor/User/settings.json

UV Binary:
/Users/deepakkumarrai/.local/bin/uvx

Startup Script:
/Users/deepakkumarrai/Documents/ProceduralInBlender/start_mcp_server.sh
```

---

## 🎓 What to Do After Setup

### Learn the Basics
Ask Claude:
```
- "Explain how Blender's coordinate system works"
- "What are the basic mesh primitives I can create?"
- "How do materials work in Blender?"
- "Show me how to use modifiers"
```

### Create Projects
```
- "Create a low-poly character"
- "Make a procedural tree"
- "Build a simple room interior"
- "Generate a landscape with mountains"
```

### Advanced Features
```
- "Set up physics simulation"
- "Create a particle system"
- "Use geometry nodes to create patterns"
- "Set up a render with realistic lighting"
```

---

## 🎉 You're Ready!

1. ✅ Restart Cursor
2. ✅ Install Blender add-on (5 min)
3. ✅ Start MCP server
4. ✅ Connect Blender
5. ✅ Start creating!

**That's it! You now have AI-powered real-time 3D modeling!** 🚀

---

## 💡 Pro Tip

Keep these three things running:
1. **Terminal** with MCP server
2. **Blender** with MCP connected
3. **Cursor** with this project open

Then just describe what you want and watch it appear in Blender!

---

**Ready? Let's create something amazing! 🎨✨**

