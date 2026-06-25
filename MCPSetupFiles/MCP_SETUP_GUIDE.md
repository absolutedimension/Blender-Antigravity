# Connecting Claude to Blender via MCP Server

## What is MCP?
Model Context Protocol (MCP) is an open protocol by Anthropic that allows AI agents like Claude to interact directly with external applications like Blender.

## Prerequisites
- **Blender** (3.0 or newer recommended)
- **Python** 3.10 or newer
- **Claude Desktop** app (or compatible MCP client)
- **uv** package manager

---

## Step-by-Step Setup

### 1. Install UV Package Manager

**On macOS:**
```bash
brew install uv
```

**On Windows:**
```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
# Add to PATH
set Path=C:\Users\YourUsername\.local\bin;%Path%
```

**On Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

---

### 2. Install Blender MCP Add-on

1. Download the Blender MCP add-on from: https://github.com/ahujasid/blender-mcp
2. Open Blender
3. Go to `Edit > Preferences > Add-ons`
4. Click `Install...` and select the downloaded `addon.py` file
5. Enable the add-on by checking "Interface: Blender MCP"

---

### 3. Configure Claude Desktop

1. Open Claude Desktop
2. Go to `Settings > Developer > Edit Config`
3. This opens `claude_desktop_config.json`
4. Add the following configuration:

```json
{
  "mcpServers": {
    "blender": {
      "command": "uvx",
      "args": [
        "blender-mcp"
      ]
    }
  }
}
```

5. Save and restart Claude Desktop

---

### 4. Start MCP Server in Blender

1. Open Blender
2. Press `N` to show the sidebar (if not visible)
3. Find the **BlenderMCP** tab
4. Click **"Start MCP Server"** or **"Connect to Claude"**
5. You should see a confirmation that the server is running

---

### 5. Test the Connection

In Claude Desktop, you should now see a 🔌 icon or MCP indicator showing Blender is connected.

Try commands like:
- "Create a cube at position (0, 0, 0)"
- "Add a UV sphere with radius 2"
- "Apply a red material to the selected object"
- "Set up three-point lighting"

---

## Alternative: Run MCP Server via Command Line

If you prefer to run the server manually:

```bash
# Install blender-mcp
uvx blender-mcp

# Or using pip
pip install blender-mcp

# Run the server
python -m blender_mcp
```

Then connect Blender to the running server using the add-on panel.

---

## Troubleshooting

### Connection Issues
- Ensure both Blender and Claude Desktop are running
- Check that the MCP server is started in Blender (green indicator)
- Restart Claude Desktop after config changes

### Port Conflicts
- Default MCP port is usually 3000
- Check if another application is using the port
- You can specify a different port in the config

### Python Version
- Ensure Python 3.10+ is installed
- Check with: `python --version` or `python3 --version`

---

## What You Can Do with MCP + Blender

Once connected, Claude can:
- ✅ Create and manipulate 3D objects
- ✅ Apply materials and textures
- ✅ Set up lighting and cameras
- ✅ Modify mesh geometry
- ✅ Create animations
- ✅ Execute any Blender Python (bpy) command
- ✅ Export/import files
- ✅ Query scene information

---

## Resources

- [Blender MCP GitHub](https://github.com/ahujasid/blender-mcp)
- [MCP Protocol Documentation](https://modelcontextprotocol.io)
- [Blender Python API](https://docs.blender.org/api/current/)

---

## Next Steps

After setup, try asking Claude to:
1. Create a simple scene with basic primitives
2. Apply materials and lighting
3. Set up a camera view
4. Generate procedural models
5. Export your creation

Enjoy creating with AI-powered Blender! 🎨🤖

