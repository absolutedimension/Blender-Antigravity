import socket
import json
import time

HOST = 'localhost'
PORT = 9877

def animate_hands():
    """
    Connects to Blender MCP and sends a script to animate the character's hands
    with a sequenced state machine (Rest -> Explain -> Rest).
    """
    
    # The Blender Python script to be executed
    blender_script = """
import bpy
import math
import random

# Configuration
start_frame = 1
end_frame = 1000  # Longer animation (was 600)
bones_to_animate = [
    "CC_Base_L_Hand", "CC_Base_R_Hand", 
    "CC_Base_L_Forearm", "CC_Base_R_Forearm",
    "CC_Base_L_Arm", "CC_Base_R_Arm"
]

# Ensure we are in Pose Mode
armature = bpy.data.objects.get("Armature")
if armature:
    bpy.context.view_layer.objects.active = armature
    bpy.ops.object.mode_set(mode='POSE')
    
    print(f"Animating sequence from frame {start_frame} to {end_frame}...")

    # --- POSE DEFINITIONS (Radians) ---
    
    # REST POSE (Open/Welcoming "Explaining" Stance)
    # Upper Arms: Away from body (Abducted) and slightly forward
    # EXAGGERATED angles to prevent clipping and ensure spread
    rest_arm_x = math.radians(55)  # Elbow Moved Forward (was 30)
    rest_arm_z = math.radians(60)  # Spread Outward (was 45)
    rest_arm_y = math.radians(0)   # Neutral rotation
    
    # Forearms: Bent ~90 degrees, palms semi-open
    rest_forearm_x = math.radians(95) # Elbow bent
    rest_forearm_y = math.radians(-20) # Slight twist inward, palm semi-up
    
    # Hands: Neutral/Open
    rest_hand_x = math.radians(0)
    rest_hand_z = math.radians(0)
    
    # EXPLAIN POSE (Active Gesture)
    # Upper Arms: Lifted and out
    explain_arm_x = math.radians(40) # Higher
    explain_arm_z = math.radians(50) # Wider (was 45)
    # Forearms: Open
    explain_forearm_x = math.radians(100)
    explain_forearm_y = math.radians(-10) 
    
    
    # Helper to get target rotation for a bone in a specific state
    def get_target_rotation(bone_name, state, t):
        # state: 'REST', 'LEFT_ACTIVE', 'RIGHT_ACTIVE', 'BOTH_ACTIVE'
        
        is_left = "L_" in bone_name
        is_right = "R_" in bone_name
        
        # Determine if this specific bone should be in EXPLAIN mode or REST mode
        active = False
        if state == 'BOTH_ACTIVE':
            active = True
        elif state == 'LEFT_ACTIVE' and is_left:
            active = True
        elif state == 'RIGHT_ACTIVE' and is_right:
            active = True
            
        # Base Target
        if active:
            if "Forearm" in bone_name:
                rx, ry, rz = explain_forearm_x, explain_forearm_y, 0
            elif "Arm" in bone_name:
                rx, ry, rz = explain_arm_x, 0, explain_arm_z
            else: # Hand
                rx, ry, rz = 0, 0, 0
                
            # Add NOISE/GESTURE only if active
            # Unique noise per bone
            seed = hash(bone_name) % 100
            phase = t + seed
            
            # SLOWER FREQUENCY for graceful movement (was 0.1/0.15)
            if "Forearm" in bone_name:
                # Bobbing / Emphasis
                rx += math.sin(phase * 0.05) * math.radians(10)
                ry += math.cos(phase * 0.07) * math.radians(5)
            elif "Arm" in bone_name:
                # Posture shift
                rx += math.sin(phase * 0.02) * math.radians(3)
                rz += math.cos(phase * 0.02) * math.radians(3)
            elif "Hand" in bone_name:
                # Wrist articulation
                rx += math.sin(phase * 0.1) * math.radians(15)
                rz += math.cos(phase * 0.07) * math.radians(10)
                
        else:
            # REST MODE
            if "Forearm" in bone_name:
                rx, ry, rz = rest_forearm_x, rest_forearm_y, 0
            elif "Arm" in bone_name:
                rx, ry, rz = rest_arm_x, rest_arm_y, rest_arm_z
            else: # Hand
                rx, ry, rz = rest_hand_x, 0, rest_hand_z
                
            # Minimal breathing noise for rest
            phase = t
            if "Arm" in bone_name:
                 rx += math.sin(phase * 0.01) * math.radians(1) # Slower breathing

        # Mirroring for Right Side
        if is_right:
            # Mirror Z (Abduction/Adduction)
            if "Arm" in bone_name and "Forearm" not in bone_name:
                 # User says "don't see significant change" with -60.
                 # User says "spread outward".
                 # Hypothesis: Large Z = Down/In. Small Z = Up/Out (T-pose).
                 # Left is perfect at 60.
                 # Right clips at -60. 
                 # Let's try forcing Right to -15 (Very Spread/Wide) to see if it fixes it.
                 # Default mirroring would be -rest_arm_z.
                 
                 # Force explicit SPREAD for Right Arm
                 if state == 'REST':
                      rz = math.radians(-15) # Forced wide spread
                 else:
                      rz = -rz # Standard mirroring for other states
                 
                 # Mirror Y (Rotation)
                 ry = -ry
            
            # For Forearm twist (Y)
            if "Forearm" in bone_name:
                 ry = -ry
                 
            # For Hand Z (deviation)
            if "Hand" in bone_name:
                 rz = -rz

        return rx, ry, rz

    # --- ANIMATION LOOP ---
    
    # State Sequence - LONGER DURATIONS
    # (Duration in frames, State)
    sequence = [
        (100, 'REST'),
        (150, 'LEFT_ACTIVE'),
        (60, 'REST'),
        (150, 'RIGHT_ACTIVE'),
        (60, 'REST'),
        (200, 'BOTH_ACTIVE'),
        (100, 'REST'),
        (180, 'BOTH_ACTIVE') # Extra sequence
    ]
    
    current_frame = start_frame
    
    for duration, state in sequence:
        print(f"Generating state: {state} for {duration} frames")
        
        for i in range(duration):
            frame = current_frame + i
            if frame > end_frame: break
            
            for bone_name in bones_to_animate:
                bone = armature.pose.bones.get(bone_name)
                if bone:
                    bone.rotation_mode = 'XYZ'
                    
                    # Calculate target rotation
                    rx, ry, rz = get_target_rotation(bone_name, state, frame)
                    
                    bone.rotation_euler = (rx, ry, rz)
                    bone.keyframe_insert(data_path="rotation_euler", frame=frame)
        
        current_frame += duration

    print("Animation keyframes generated successfully.")
else:
    print("Error: 'Armature' object not found in scene.")
"""

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(10)
            print(f"Connecting to Blender MCP at {HOST}:{PORT}...")
            s.connect((HOST, PORT))
            print("Connected.")
            
            command = {
                "type": "execute_code",
                "params": {
                    "code": blender_script
                }
            }
            
            print("Sending animation script...")
            msg = json.dumps(command) + "\n"
            s.sendall(msg.encode('utf-8'))
            
            print("Waiting for response...")
            response = s.recv(4096).decode('utf-8')
            print(f"Response: {response}")
            
            try:
                res_json = json.loads(response)
                if res_json.get("status") == "success":
                    print("\nSUCCESS: Animation applied to Blender!")
                else:
                    print(f"\nFAILED: {res_json.get('message')}")
            except:
                print("Could not parse response JSON.")

    except Exception as e:
        print(f"Connection Error: {e}")

if __name__ == "__main__":
    animate_hands()
