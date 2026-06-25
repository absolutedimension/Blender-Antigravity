import socket
import json

HOST = '127.0.0.1'
PORT = 9876

def debug_head():
    blender_script = """import bpy

print("DEBUGGING HEAD MOVEMENT...")

armature = bpy.data.objects.get("Armature")
if armature:
    # 1. Verify Bone Name
    if "CC_Base_Head" in armature.pose.bones:
        print("  [OK] Bone 'CC_Base_Head' exists.")
        head = armature.pose.bones["CC_Base_Head"]
        print(f"  Head Rotation Mode: {head.rotation_mode}")
    else:
        print("  [FAIL] Bone 'CC_Base_Head' NOT found!")
        print(f"  Available Bones (first 10): {[b.name for b in armature.pose.bones[:10]]}")

    # 2. Verify Action
    if armature.animation_data and armature.animation_data.action:
        act = armature.animation_data.action
        print(f"  [OK] Active Action: {act.name}")
        
        # 3. Check Curves for Head
        head_curves = [fc for fc in act.fcurves if "CC_Base_Head" in fc.data_path and "rotation" in fc.data_path]
        print(f"  Heade Rotation FCurves found: {len(head_curves)}")
        
        if head_curves:
            # Check value at frame 175 (Middle of Nod Window 100-250)
            val = head_curves[0].evaluate(175)
            print(f"  Head Rot Curve 0 Value at Frame 175: {val}")
    else:
        print("  [FAIL] No Active Action on Armature!")
else:
    print("  [FAIL] Armature Object not found!")

"""
    try:
        print(f"Connecting to Blender MCP at {HOST}:{PORT}...")
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(10)
            s.connect((HOST, PORT))
            command = {"type": "execute_code", "params": {"code": blender_script}}
            msg = json.dumps(command) + "\n"
            s.sendall(msg.encode('utf-8'))
            
            response = ""
            while True:
                chunk = s.recv(4096).decode('utf-8')
                if not chunk: break
                response += chunk
                if response.strip().endswith("}"):
                        break
            
            print(f"Response: {response}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    debug_head()
