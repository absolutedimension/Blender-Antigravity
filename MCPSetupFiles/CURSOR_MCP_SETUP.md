# Connecting Blender to Claude in Cursor via MCP

## Overview
This guide shows how to connect Blender directly to Claude in Cursor IDE for real-time 3D modeling, without needing Claude Desktop.

---

## Architecture
```
Blender (with MCP Add-on) ←→ MCP Server ←→ Cursor (Claude)
```

The MCP server runs independently and both Blender and Cursor connect to it.

---

## Step 1: Install Prerequisites

### Install UV Package Manager

**On macOS:**
```bash
brew install uv
```

**On Windows:**
```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**On Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

---

## Step 2: Install Blender MCP Server

### Option A: Using UVX (Recommended)
```bash
uvx blender-mcp
```

### Option B: From Source
```bash
# Clone the repository
git clone https://github.com/ahujasid/blender-mcp.git
cd blender-mcp

# Install
pip install .
```

---

## Step 3: Install Blender Add-on

1. Download `addon.py` from: https://github.com/ahujasid/blender-mcp
2. Open Blender
3. Go to `Edit > Preferences > Add-ons`
4. Click `Install...` and select `addon.py`
5. Enable "Interface: Blender MCP"

---

## Step 4: Configure Cursor for MCP

### Method 1: Using Cursor Settings UI
1. Open Cursor
2. Go to `Cursor Settings` (Cmd+Shift+J on Mac, Ctrl+Shift+J on Windows)
3. Navigate to `Features > MCP`
4. Click `Add MCP Server`
5. Add the following configuration:

```json
{
  "blender": {
    "command": "uvx",
    "args": ["blender-mcp"],
    "env": {}
  }
}
```

### Method 2: Edit Config File Manually

**On macOS:**
```bash
open ~/Library/Application\ Support/Cursor/User/globalStorage/settings.json
```

**On Windows:**
```powershell
notepad %APPDATA%\Cursor\User\globalStorage\settings.json
```

**On Linux:**
```bash
nano ~/.config/Cursor/User/globalStorage/settings.json
```

Add this to the config:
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

---

## Step 5: Start Everything

### 1. Start the MCP Server
Open a terminal and run:
```bash
uvx blender-mcp
```

You should see:
```
Blender MCP Server running on port 9876
Waiting for connections...
```

**Keep this terminal open!**

### 2. Connect Blender to MCP Server
1. Open Blender
2. Press `N` to show sidebar
3. Find **Blender MCP** tab
4. Click **"Start MCP Server"** or **"Connect"**
5. You should see "Connected ✅"

### 3. Restart Cursor
1. Close and reopen Cursor
2. You should see an MCP indicator (🔌 or similar)
3. The Blender server should appear in the MCP list

---

## Step 6: Test the Connection

In Cursor, open the chat and try:

```
"Create a red cube in Blender at position (0, 0, 0)"
```

If everything is set up correctly, a red cube should appear in your Blender viewport!

---

## Advanced Configuration

### Custom Port
If port 9876 is in use, specify a custom port:

**In terminal:**
```bash
uvx blender-mcp --port 8888
```

**In Cursor config:**
```json
{
  "mcpServers": {
    "blender": {
      "command": "uvx",
      "args": ["blender-mcp", "--port", "8888"]
    }
  }
}
```

### Environment Variables
```json
{
  "mcpServers": {
    "blender": {
      "command": "uvx",
      "args": ["blender-mcp"],
      "env": {
        "BLENDER_PATH": "/path/to/blender",
        "MCP_DEBUG": "true"
      }
    }
  }
}
```

---

## Troubleshooting

### MCP Server Not Starting
- Check if port 9876 is available: `lsof -i :9876` (Mac/Linux) or `netstat -ano | findstr 9876` (Windows)
- Try a different port
- Check Python version: `python --version` (need 3.10+)

### Blender Can't Connect
- Ensure MCP server is running in terminal
- Check firewall settings
- Try restarting Blender
- Check the Blender MCP panel for error messages

### Cursor Can't See MCP Server
- Verify config file syntax (valid JSON)
- Restart Cursor completely
- Check Cursor settings: `Cursor Settings > Features > MCP`
- Look for MCP errors in: `Help > Toggle Developer Tools > Console`

### Connection Lost
- Keep the terminal with MCP server running
- If server crashes, restart it
- Reconnect from Blender MCP panel

---

## What You Can Do Now

Once connected, you can ask Claude in Cursor to:

✅ **Create 3D objects:** "Add a sphere with radius 2"  
✅ **Modify geometry:** "Scale the cube by 2x"  
✅ **Apply materials:** "Make the sphere metallic blue"  
✅ **Set up scenes:** "Create a three-point lighting setup"  
✅ **Query scene:** "What objects are in the scene?"  
✅ **Animate:** "Rotate the cube 360 degrees over 2 seconds"  
✅ **Export:** "Export the scene as an OBJ file"  

---

## Example Workflow

1. **Start MCP Server:**
   ```bash
   uvx blender-mcp
   ```

2. **Open Blender** → Connect via MCP panel

3. **Open Cursor** → Start chatting with Claude

4. **Create in real-time:**
   - "Create a procedural terrain"
   - "Add trees randomly on the terrain"
   - "Set up a sunset lighting"
   - "Position camera for best view"
   - "Render and export"

All changes happen **live in Blender** as you chat! 🎨✨

---

## Keeping It Running

### Auto-start MCP Server (Optional)

**Create a launch script:**

**macOS/Linux** (`start_blender_mcp.sh`):
```bash
#!/bin/bash
echo "Starting Blender MCP Server..."
uvx blender-mcp
```

**Windows** (`start_blender_mcp.bat`):
```batch
@echo off
echo Starting Blender MCP Server...
uvx blender-mcp
pause
```

Make executable (Mac/Linux):
```bash
chmod +x start_blender_mcp.sh
```

---

## Resources

- [Blender MCP GitHub](https://github.com/ahujasid/blender-mcp)
- [MCP Protocol Docs](https://modelcontextprotocol.io)
- [Blender Python API](https://docs.blender.org/api/current/)
- [Cursor Documentation](https://cursor.sh/docs)

---

## Need Help?

If you run into issues:
1. Check terminal output for errors
2. Look at Blender console (Window > Toggle System Console)
3. Check Cursor developer console (Help > Toggle Developer Tools)
4. Share error messages for troubleshooting

---

**Ready to create? Let's build something amazing together! 🚀**

