# Quick Reference - Blender MCP Commands

## 🚀 Starting & Stopping

### Start MCP Server
```bash
cd ~/Documents/ProceduralInBlender
./start_mcp_server.sh
```

### Stop MCP Server
Press `Ctrl + C` in the server terminal

### Connect Blender
1. Open Blender
2. Press `N` (sidebar)
3. "Blender MCP" tab
4. Click "Connect"

---

## 🎨 Common Prompts

### Creating Objects
```
Create a cube at position (0, 0, 0)
Add a UV sphere with radius 2
Make a cylinder that's 5 units tall
Create 10 random cubes scattered in the scene
```

### Modifying Objects
```
Scale the selected object by 2x
Move the cube to position (5, 0, 0)
Rotate the sphere 45 degrees on the Z axis
Duplicate the object 5 times in a circle
```

### Materials & Colors
```
Make the cube red
Apply a metallic gold material
Create a glass material with blue tint
Add a procedural wood texture
```

### Lighting
```
Add a sun light from above
Create three-point lighting setup
Add area lights around the scene
Set up studio lighting
```

### Camera
```
Add a camera looking at the objects
Position camera at (10, -10, 5) looking at origin
Create a camera orbit animation
Frame all objects in view
```

### Scene Management
```
Clear all objects in the scene
Show me what objects are in the scene
Select all red objects
Delete all spheres
```

### Export
```
Export the scene as OBJ file
Save the current scene as "my_scene.blend"
Export selected objects to FBX
```

---

## 🔧 Cursor Configuration

### Location
```
~/Library/Application Support/Cursor/User/settings.json
```

### Config to Add
```json
{
  "mcpServers": {
    "blender": {
      "command": "/Users/deepakkumarrai/.local/bin/uvx",
      "args": ["blender-mcp"]
    }
  }
}
```

---

## 📊 Status Indicators

### MCP Server Terminal
✅ **Good**: `Waiting for connections...`
❌ **Bad**: `Connection refused` (before Blender connects - this is OK)
❌ **Bad**: `Port already in use` (try different port)

### Blender MCP Panel
✅ **Connected** - Green indicator
❌ **Disconnected** - Red indicator
⚠️ **Connecting...** - Yellow indicator

### Cursor
🔌 **MCP icon visible** - Server configured
✅ **Blender in MCP list** - Ready to use
❌ **No MCP icon** - Check configuration

---

## 🐛 Quick Troubleshooting

### Problem: Server won't start
```bash
export PATH="$HOME/.local/bin:$PATH"
uvx blender-mcp
```

### Problem: Port in use
```bash
# Check what's using port 9876
lsof -i :9876

# Kill the process (replace PID)
kill -9 <PID>

# Or use a different port
uvx blender-mcp --port 8888
```

### Problem: Blender can't connect
1. Is MCP server running? Check terminal
2. Is port 9876 open in firewall?
3. Restart Blender
4. Reinstall add-on

### Problem: Cursor doesn't see MCP
1. Check JSON syntax in config
2. Restart Cursor completely
3. Check path: `/Users/deepakkumarrai/.local/bin/uvx`
4. Look in Developer Tools console

---

## 🎯 Workflow Checklist

- [ ] MCP server running in terminal
- [ ] Blender open with add-on enabled
- [ ] Blender MCP panel shows "Connected"
- [ ] Cursor restarted with MCP config
- [ ] Ready to create!

---

## 📝 File Locations

```
Project Directory:
/Users/deepakkumarrai/Documents/ProceduralInBlender/

UV Binary:
/Users/deepakkumarrai/.local/bin/uvx

Cursor Config:
~/Library/Application Support/Cursor/User/settings.json

Blender Add-on:
./blender_mcp_addon.py
```

---

## 🎨 Example Workflows

### Workflow 1: Simple Scene
```
1. Create a red cube
2. Add a blue sphere next to it
3. Set up three-point lighting
4. Add a camera to frame them
5. Render the scene
```

### Workflow 2: Procedural Building
```
1. Create a cube and scale it to (5, 5, 10) for a tower
2. Add windows as smaller cubes with emission material
3. Duplicate the tower 4 times in a square
4. Add a ground plane
5. Set up dramatic lighting
```

### Workflow 3: Animation
```
1. Create a sphere
2. Add a path for it to follow
3. Animate sphere along path
4. Add camera to follow sphere
5. Set up motion blur
```

---

## 💡 Pro Tips

### Tip 1: Be Specific
❌ "Make it bigger"
✅ "Scale the red cube by 2x on the Z axis"

### Tip 2: Use Context
❌ "Move it"
✅ "Move the selected object to position (5, 0, 0)"

### Tip 3: Ask for Scene Info
```
What objects are in the scene?
Show me all the materials
List the current camera positions
```

### Tip 4: Iterate
```
1. Create a basic scene
2. Ask to modify specific parts
3. Refine materials and lighting
4. Add animation last
```

### Tip 5: Save Often
```
Save the scene as "version_01.blend"
Export a backup as OBJ
```

---

## 🔄 Common Commands

### Python Scripting (if needed)
```python
import bpy

# Clear scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# Create cube
bpy.ops.mesh.primitive_cube_add(location=(0, 0, 0))

# Get active object
obj = bpy.context.active_object

# Change color
mat = bpy.data.materials.new(name="Red")
mat.diffuse_color = (1, 0, 0, 1)
obj.data.materials.append(mat)
```

---

## 📱 Keyboard Shortcuts (Blender)

- `N` - Toggle sidebar (MCP panel)
- `Shift + A` - Add menu
- `X` - Delete
- `G` - Move (Grab)
- `R` - Rotate
- `S` - Scale
- `Numpad 0` - Camera view
- `Z` - Shading mode
- `F12` - Render

---

## 🔗 Quick Links

- [Blender MCP GitHub](https://github.com/ahujasid/blender-mcp)
- [Blender Python API](https://docs.blender.org/api/current/)
- [MCP Protocol](https://modelcontextprotocol.io)

---

## 🎉 Have Fun!

Remember: There are no mistakes in procedural art, only happy accidents! 🎨

**Ask Claude anything - experiment, learn, and create!**

