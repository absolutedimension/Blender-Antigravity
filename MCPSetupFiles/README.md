# Procedural 3D Modeling in Blender with AI

Create 3D models in Blender using natural language through Claude AI via the Model Context Protocol (MCP).

---

## 🎯 What This Does

This setup allows you to **control Blender in real-time** through conversations with Claude AI in Cursor. Instead of manually modeling, you can describe what you want and see it created instantly!

### Examples:
- 💬 "Create a medieval castle with towers"
- 💬 "Add a red sports car next to the castle"
- 💬 "Set up cinematic lighting with golden hour colors"
- 💬 "Animate the camera to orbit around the scene"

---

## ✅ Installation Status

### Completed ✓
- [x] UV Package Manager installed
- [x] Python 3.10.18 installed  
- [x] Blender MCP Server installed
- [x] All dependencies (34 packages) installed
- [x] Blender add-on downloaded
- [x] Startup scripts created
- [x] Configuration files ready

### To Complete
- [ ] Install Blender add-on (5 min)
- [ ] Configure Cursor MCP (2 min)
- [ ] Test connection (1 min)

See: **`INSTALLATION_COMPLETE.md`** for instructions

---

## 🚀 Quick Start

### 1. Start MCP Server
```bash
./start_mcp_server.sh
```
Keep this terminal open!

### 2. Open Blender
- Press `N` → Blender MCP tab → Click "Connect"
- Should show: ✅ Connected

### 3. Use Cursor
Chat with Claude and start creating!

---

## 📁 Project Structure

```
ProceduralInBlender/
├── README.md                    # This file
├── QUICK_START.md              # Fast setup guide
├── CURSOR_MCP_SETUP.md         # Detailed setup
├── INSTALLATION_COMPLETE.md    # What's installed & next steps
│
├── start_mcp_server.sh         # Mac/Linux startup script
├── start_mcp_server.bat        # Windows startup script
│
├── blender_mcp_addon.py        # Blender add-on (install this)
├── cursor_mcp_config.json      # Cursor configuration
└── test_mcp_connection.py      # Test script
```

---

## 🎨 What You Can Create

With this setup, Claude can help you create:

### 🏗️ Architecture
- Buildings, houses, castles
- Interior scenes, rooms
- Bridges, structures

### 🚗 Objects
- Vehicles, furniture
- Props, tools
- Abstract art

### 🌍 Environments
- Terrains, landscapes
- Planets, space scenes
- Natural formations

### 🎬 Animations
- Camera movements
- Object animations
- Particle systems

### 🎨 Materials & Lighting
- PBR materials
- Procedural textures
- Lighting setups
- Post-processing

---

## 🛠️ How It Works

```
You (Natural Language) 
    ↓
Claude in Cursor
    ↓
MCP Server (Port 9876)
    ↓
Blender (Real-time changes)
```

The Model Context Protocol (MCP) bridges the gap between AI and Blender, allowing real-time, bidirectional communication.

---

## 📚 Documentation

### Setup Guides
- **`INSTALLATION_COMPLETE.md`** - What's done & what's next
- **`QUICK_START.md`** - 5-minute setup
- **`CURSOR_MCP_SETUP.md`** - Complete detailed guide

### Scripts
- **`start_mcp_server.sh`** - Launch MCP server (Mac/Linux)
- **`start_mcp_server.bat`** - Launch MCP server (Windows)
- **`test_mcp_connection.py`** - Test Blender connectivity

### Configuration
- **`cursor_mcp_config.json`** - Cursor MCP settings
- **`blender_mcp_addon.py`** - Blender add-on file

---

## 🔧 Requirements

### Already Installed ✓
- UV Package Manager (0.9.1)
- Python 3.10.18
- Blender MCP Server
- All Python dependencies

### You Need
- **Blender** 3.0+ (download from [blender.org](https://www.blender.org))
- **Cursor** IDE (you're using it!)
- **macOS** (or adapt scripts for Windows/Linux)

---

## 🎓 Learning Resources

### Blender Python API
- [Official Blender Python API](https://docs.blender.org/api/current/)
- [Blender Scripting Guide](https://docs.blender.org/manual/en/latest/advanced/scripting/index.html)

### MCP Protocol
- [Model Context Protocol Docs](https://modelcontextprotocol.io)
- [Blender MCP GitHub](https://github.com/ahujasid/blender-mcp)

### Tutorials
Once connected, try asking Claude:
- "Teach me the basics of procedural modeling"
- "Show me how to create materials in Blender"
- "What are geometry nodes and how do they work?"

---

## 🐛 Troubleshooting

### Server Won't Start
```bash
export PATH="$HOME/.local/bin:$PATH"
uvx blender-mcp
```

### Blender Can't Connect
- Check MCP server is running
- Verify port 9876 is available
- Restart Blender
- Check add-on is enabled

### Cursor Not Seeing MCP
- Verify JSON config syntax
- Restart Cursor completely
- Check Developer Tools console

**Full troubleshooting**: See `CURSOR_MCP_SETUP.md`

---

## 💡 Example Prompts to Try

Once everything is connected, try these:

### Basic Objects
```
Create 3 spheres in a row with different colors
```

### Complex Scenes
```
Create a low-poly forest scene with:
- 20 random trees
- A winding path
- Atmospheric fog
- Sunset lighting
```

### Materials
```
Create a glass material with:
- High transmission
- Slight blue tint
- Realistic reflections
Apply it to all spheres in the scene
```

### Animation
```
Animate the camera to:
- Start at (10, -10, 5)
- Circle around the scene
- Duration: 5 seconds
- Smooth easing
```

---

## 🤝 Contributing

This is your personal project! Feel free to:
- Create custom Blender scripts
- Add your own startup configurations
- Experiment with procedural techniques
- Save your favorite prompts

---

## 📝 Notes

- **Keep MCP server running** while working with Blender
- **One connection** at a time between Blender and MCP
- **Port 9876** is the default (configurable)
- **Real-time changes** - no need to reload or refresh

---

## 🎯 Next Steps

1. **Complete setup** → See `INSTALLATION_COMPLETE.md`
2. **Test connection** → Try creating a simple cube
3. **Start creating** → Let your imagination run wild!
4. **Learn & iterate** → Ask Claude for help anytime

---

## 📞 Support

- Check documentation in this directory
- Ask Claude directly in Cursor
- Review Blender console for errors
- Check MCP server terminal output

---

## 🎉 Ready to Create!

Everything is installed and ready. Complete the remaining steps in **`INSTALLATION_COMPLETE.md`** and start creating amazing 3D content with AI!

**Let's build something incredible together!** 🚀✨

---

*Created with ❤️ using Claude AI and the Model Context Protocol*

