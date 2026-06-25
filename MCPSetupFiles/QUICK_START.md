# Quick Start: Blender + Cursor MCP Connection

## What You're Setting Up
You're connecting Blender directly to Claude in Cursor so you can create 3D models in **real-time** through conversation!

---

## 3 Simple Steps

### 1️⃣ Install UV
**On Mac (you're using macOS):**
```bash
brew install uv
```

### 2️⃣ Start the MCP Server
Double-click or run:
```bash
./start_mcp_server.sh
```
**Leave this terminal open!**

### 3️⃣ Configure Cursor
1. In Cursor, press `Cmd+Shift+P`
2. Type "Preferences: Open User Settings (JSON)"
3. Add this to your settings:

```json
{
  "mcpServers": {
    "blender": {
      "command": "uvx",
      "args": ["blender-mcp"]
    }
  }
}
```

Or copy from: `cursor_mcp_config.json`

4. Restart Cursor

---

## 4️⃣ Install Blender Add-on

1. Download from: https://github.com/ahujasid/blender-mcp/blob/main/addon.py
2. In Blender: `Edit > Preferences > Add-ons > Install`
3. Select the downloaded `addon.py`
4. Enable "Interface: Blender MCP"

---

## 5️⃣ Connect Everything

1. **MCP Server running?** ✓ (from step 2)
2. **Open Blender** → Press `N` → "Blender MCP" tab → Click "Connect"
3. **Open Cursor** → You should see MCP indicator

---

## 🎉 Test It!

In Cursor chat, type:
```
Create a red cube in Blender
```

You should see a red cube appear in Blender immediately!

---

## Next Steps

Try these commands:
- "Add a blue sphere next to the cube"
- "Create a metallic cylinder"
- "Set up three-point lighting"
- "Add a camera looking at the objects"
- "Make the cube rotate"

---

## Files Created

- **CURSOR_MCP_SETUP.md** - Full detailed setup guide
- **start_mcp_server.sh** - Mac/Linux startup script
- **start_mcp_server.bat** - Windows startup script  
- **cursor_mcp_config.json** - Ready-to-use Cursor config
- **test_mcp_connection.py** - Test script for Blender

---

## Need Help?

Check **CURSOR_MCP_SETUP.md** for:
- Troubleshooting
- Advanced configuration
- Port settings
- Error solutions

---

**Ready to create amazing 3D content with AI? Let's go! 🚀**

