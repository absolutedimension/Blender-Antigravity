import socket
import json
import random

HOST = 'localhost'
PORT = 9877

def animate_lip_sync():
    text = "The archaeological team, working diligently under the harsh desert sun, unearthed a massive basalt slab. It was immediately clear that this was no ordinary find; the surface was covered in finely etched cuneiform, telling a complex tale of a dynasty previously unknown to historians. The site's remote location, perched high on a narrow plateau, suggested the culture was isolated, maintaining its traditions long after neighboring empires had fallen. The tension in the camp was palpable as Dr. Elara carefully began the delicate process of transcription, hoping to unlock the secrets held within the thousand-year-old stone."
    
    blender_script = f"""
import bpy
import random
import json

# Configuration
text = "{text}"
mesh_name = "CC_Base_Body"
start_frame = 1
fps = 24
wpm = 130 
avg_char_per_sec = (wpm * 5) / 60
frame_per_char = fps / avg_char_per_sec

# USER PROVIDED COMPLEX VISEME MAP
DEFAULT_VISEME_MAP = {{
    "viseme_sil": [
        {{ "name": "Nose_Nostril_Dilate_L", "value": 0.3 }},
        {{ "name": "Nose_Nostril_Dilate_R", "value": 0.3 }},
        {{ "name": "Front Torso", "value": 0.25 }},
        {{ "name": "Mouth_Smile_L", "value": 0.1 }},
        {{ "name": "Mouth_Smile_R", "value": 0.1 }}
    ],
    "viseme_aa": [
        {{ "name": "V_Open", "value": 2.0 }},
        {{ "name": "Jaw_Open", "value": 0.95 }},
        {{ "name": "V_Lip_Open", "value": 2.0 }},
        {{ "name": "Mouth_Roll_Out_Lower_L", "value": 0.8 }},
        {{ "name": "Mouth_Roll_Out_Lower_R", "value": 0.8 }},
        {{ "name": "Tongue_Down", "value": 2.0 }},
        {{ "name": "Mouth_Stretch_L", "value": 0.9 }},
        {{ "name": "Mouth_Stretch_R", "value": 0.9 }},
        {{ "name": "Head_Forward", "value": 0.7 }},
        {{ "name": "Head_Turn_Up", "value": 0.3 }},
        {{ "name": "Front Torso", "value": 0.2 }},
        {{ "name": "Collar Size", "value": 0.4 }},
        {{ "name": "Brow_Raise_Inner_L", "value": 0.8 }},
        {{ "name": "Brow_Raise_Inner_R", "value": 0.8 }},
        {{ "name": "Eye_Wide_L", "value": 0.4 }},
        {{ "name": "Eye_Wide_R", "value": 0.4 }}
    ],
    "viseme_E": [
        {{ "name": "V_Wide", "value": 1.5 }},
        {{ "name": "Jaw_Open", "value": 0.6 }},
        {{ "name": "Cheek_Raise_L", "value": 1.5 }},
        {{ "name": "Cheek_Raise_R", "value": 1.5 }},
        {{ "name": "Mouth_Dimple_L", "value": 1.0 }},
        {{ "name": "Mouth_Dimple_R", "value": 1.0 }},
        {{ "name": "V_Dental_Lip", "value": 1.0 }},
        {{ "name": "Neck_Tighten_L", "value": 1.5 }},
        {{ "name": "Neck_Tighten_R", "value": 1.5 }},
        {{ "name": "Head_Tilt_R", "value": 0.3 }},
        {{ "name": "Eye_Squint_L", "value": 0.8 }},
        {{ "name": "Eye_Squint_R", "value": 0.8 }}
    ],
    "viseme_I": [
        {{ "name": "V_Wide", "value": 2.2 }},
        {{ "name": "Mouth_Smile_L", "value": 1.0 }},
        {{ "name": "Mouth_Smile_R", "value": 1.0 }},
        {{ "name": "Jaw_Open", "value": 0.5 }},
        {{ "name": "V_Lip_Open", "value": 1.8 }},
        {{ "name": "Mouth_Drop_Lower", "value": 1.5 }},
        {{ "name": "Neck_Tighten_L", "value": 1.5 }},
        {{ "name": "Neck_Tighten_R", "value": 1.5 }},
        {{ "name": "Head_Backward", "value": 0.4 }},
        {{ "name": "Collar Size 2", "value": 0.4 }}
    ],
    "viseme_O": [
        {{ "name": "V_Tight_O", "value": 2.2 }},
        {{ "name": "Jaw_Open", "value": 1.0 }},
        {{ "name": "Mouth_Funnel_Down_L", "value": 0.8 }},
        {{ "name": "Mouth_Funnel_Down_R", "value": 0.8 }},
        {{ "name": "Head_Turn_Down", "value": 0.5 }},
        {{ "name": "Brow_Compress_L", "value": 0.7 }},
        {{ "name": "Brow_Compress_R", "value": 0.7 }},
        {{ "name": "Back Torso", "value": 0.5 }}
    ],
    "viseme_U": [
        {{ "name": "V_Tight_O", "value": 1.8 }},
        {{ "name": "Mouth_Pucker_Up_L", "value": 1.8 }},
        {{ "name": "Mouth_Pucker_Up_R", "value": 1.8 }},
        {{ "name": "Jaw_Open", "value": 0.7 }},
        {{ "name": "Head_Forward", "value": 0.6 }},
        {{ "name": "Nose_Tip_Down", "value": 0.6 }},
        {{ "name": "Eye_Wide_L", "value": 0.5 }},
        {{ "name": "Eye_Wide_R", "value": 0.5 }}
    ],
    "viseme_PP": [
        {{ "name": "V_Explosive", "value": 1.8 }},
        {{ "name": "Mouth_Press_L", "value": 1.5 }},
        {{ "name": "Mouth_Press_R", "value": 1.5 }},
        {{ "name": "Jaw_Open", "value": 0.3 }},
        {{ "name": "Eye_Blink_L", "value": 1.0 }},
        {{ "name": "Eye_Blink_R", "value": 1.0 }},
        {{ "name": "Head_Turn_Down", "value": 0.65 }},
        {{ "name": "Collar Size", "value": 0.5 }}
    ],
     "viseme_FF": [
        {{ "name": "V_Dental_Lip", "value": 1.8 }},
        {{ "name": "Jaw_Open", "value": 0.7 }},
        {{ "name": "Mouth_Roll_In_Lower_L", "value": 0.5 }},
        {{ "name": "Mouth_Roll_In_Lower_R", "value": 0.5 }},
        {{ "name": "Nose_Nostril_Dilate_L", "value": 0.8 }},
        {{ "name": "Nose_Nostril_Dilate_R", "value": 0.8 }},
        {{ "name": "Head_Turn_L", "value": 0.25 }}
    ],
    "viseme_TH": [
        {{ "name": "V_Dental_Lip", "value": 1.0 }},
        {{ "name": "Tongue_Out", "value": 2.0 }}, 
        {{ "name": "Tongue_Extend", "value": 1.5 }},
        {{ "name": "Tongue_Narrow", "value": 1.2 }},
        {{ "name": "Jaw_Open", "value": 0.6 }},
        {{ "name": "Mouth_Roll_In_Upper_L", "value": 0.4 }},
        {{ "name": "Mouth_Roll_In_Upper_R", "value": 0.4 }},
        {{ "name": "Head_Forward", "value": 0.5 }},
        {{ "name": "Head_Tilt_L", "value": 0.2 }},
        {{ "name": "Neck_Swallow_Up", "value": 0.7 }},
        {{ "name": "Brow_Compress_L", "value": 0.5 }},
        {{ "name": "Brow_Compress_R", "value": 0.5 }}
    ],
    "viseme_DD": [
        {{ "name": "V_Dental_Lip", "value": 0.5 }},
        {{ "name": "Tongue_Tip_Up", "value": 2.0 }},
        {{ "name": "Tongue_Twist_L", "value": 0.3 }},
        {{ "name": "V_Affricate", "value": 0.8 }},
        {{ "name": "Jaw_Open", "value": 0.5 }},
        {{ "name": "Jaw_L", "value": 0.4 }},
        {{ "name": "Jaw_R", "value": 0.4 }},
        {{ "name": "Head_Turn_Down", "value": 0.5 }},
        {{ "name": "Neck_Tighten_L", "value": 0.3 }},
        {{ "name": "Neck_Tighten_R", "value": 0.3 }},
        {{ "name": "Brow_Raise_Outer_L", "value": 0.7 }},
        {{ "name": "Brow_Raise_Outer_R", "value": 0.7 }}
    ],
    "viseme_kk": [
        {{ "name": "V_Open", "value": 0.9 }},
        {{ "name": "V_Tongue_Raise", "value": 2.0 }},
        {{ "name": "Tongue_Mid_Up", "value": 1.0 }},
        {{ "name": "Jaw_Open", "value": 0.7 }},
        {{ "name": "Mouth_Frown_L", "value": 0.9 }},
        {{ "name": "Mouth_Frown_R", "value": 0.9 }},
        {{ "name": "Neck_Swallow_Up", "value": 1.2 }},
        {{ "name": "Neck_Tighten_L", "value": 0.6 }},
        {{ "name": "Neck_Tighten_R", "value": 0.6 }},
        {{ "name": "Head_Backward", "value": 0.7 }},
        {{ "name": "Jaw_Backward", "value": 0.5 }},
        {{ "name": "Brow_Compress_L", "value": 0.5 }}
    ],
    "viseme_SS": [
        {{ "name": "V_Wide", "value": 1.5 }},
        {{ "name": "Jaw_Open", "value": 0.15 }},
        {{ "name": "Tongue_Tip_Up", "value": 1.0 }},
        {{ "name": "Mouth_Press_L", "value": 0.4 }},
        {{ "name": "Mouth_Press_R", "value": 0.4 }},
        {{ "name": "Cheek_Suck_L", "value": 0.8 }},
        {{ "name": "Cheek_Suck_R", "value": 0.8 }},
        {{ "name": "Nose_Sneer_L", "value": 1.0 }},
        {{ "name": "Nose_Sneer_R", "value": 1.0 }},
        {{ "name": "Eye_Squint_L", "value": 0.7 }},
        {{ "name": "Eye_Squint_R", "value": 0.7 }},
        {{ "name": "Neck_Tighten_L", "value": 1.2 }},
        {{ "name": "Neck_Tighten_R", "value": 1.2 }},
        {{ "name": "Head_Tilt_L", "value": 0.25 }}
    ],
    "viseme_CH": [
        {{ "name": "V_Affricate", "value": 1.5 }},
        {{ "name": "Mouth_Funnel_Up_L", "value": 0.8 }},
        {{ "name": "Mouth_Funnel_Up_R", "value": 0.8 }},
        {{ "name": "Jaw_Open", "value": 0.4 }},
        {{ "name": "Head_Forward", "value": 0.5 }},
        {{ "name": "Eye_Blink_L", "value": 0.5 }},
        {{ "name": "Eye_Blink_R", "value": 0.5 }}
    ],
     "viseme_RR": [
        {{ "name": "Mouth_Pucker_Up_L", "value": 1.4 }},
        {{ "name": "Mouth_Pucker_Up_R", "value": 1.4 }},
        {{ "name": "Tongue_Roll", "value": 2.0 }},
        {{ "name": "Head_Turn_Up", "value": 0.3 }},
        {{ "name": "Brow_Compress_L", "value": 0.8 }},
        {{ "name": "Brow_Compress_R", "value": 0.8 }},
        {{ "name": "Cheek_Suck_L", "value": 0.6 }},
        {{ "name": "Cheek_Suck_R", "value": 0.6 }}
    ],
    "viseme_nn": [
        {{ "name": "V_Wide", "value": 1.0 }},
        {{ "name": "Tongue_Tip_Up", "value": 1.2 }},
        {{ "name": "Jaw_Down", "value": 1.0 }},
        {{ "name": "Nose_Nostril_Raise_L", "value": 0.7 }},
        {{ "name": "Nose_Nostril_Raise_R", "value": 0.7 }},
        {{ "name": "Head_Tilt_L", "value": 0.25 }}
    ]
}}

# Simplified Character -> Viseme ID Mapping
char_to_viseme_id = {{
    'a': 'viseme_aa', 
    'e': 'viseme_E', 
    'i': 'viseme_I', 
    'o': 'viseme_O', 
    'u': 'viseme_U',
    'b': 'viseme_PP', 'p': 'viseme_PP', 'm': 'viseme_PP',
    'f': 'viseme_FF', 'v': 'viseme_FF',
    'w': 'viseme_U', 'r': 'viseme_RR',
    's': 'viseme_SS', 'z': 'viseme_SS',
    'l': 'viseme_nn', 
    't': 'viseme_DD', 'd': 'viseme_DD',
    'k': 'viseme_kk', 'c': 'viseme_kk', 'g': 'viseme_kk',
    'n': 'viseme_nn',
    'h': 'viseme_sil', # Often silent or open
    'th': 'viseme_TH', # Special handling if we could scan pairs
    'ch': 'viseme_CH',
    'sh': 'viseme_CH', # Approx
    ' ': 'viseme_sil', '.': 'viseme_sil', ',': 'viseme_sil', ';': 'viseme_sil'
}}

# Get Mesh
obj = bpy.data.objects.get(mesh_name)
if obj and obj.data.shape_keys:
    print(f"Animating detailed lip sync on {mesh_name}...")
    
    current_frame = start_frame
    
    # 1. Gather all unique shape keys involved to clear/reset them
    all_keys = set()
    for v_list in DEFAULT_VISEME_MAP.values():
        for item in v_list:
            all_keys.add(item['name'])
            
    # Reset all relevant keys at start
    for key_name in all_keys:
        if key_name in obj.data.shape_keys.key_blocks:
            kb = obj.data.shape_keys.key_blocks[key_name]
            kb.value = 0
            kb.keyframe_insert(data_path="value", frame=current_frame)
            
    # Iterate text
    i = 0
    while i < len(text):
        char = text[i].lower()
        
        # Lookahead for 'th', 'ch', 'sh'
        viseme_id = None
        chars_consumed = 1
        
        if i + 1 < len(text):
            pair = text[i:i+2].lower()
            if pair in ['th', 'ch', 'sh']:
                viseme_id = char_to_viseme_id.get(pair)
                chars_consumed = 2
        
        if not viseme_id:
            viseme_id = char_to_viseme_id.get(char, 'viseme_aa') # Default to generic open
            
        viseme_data_list = DEFAULT_VISEME_MAP.get(viseme_id, DEFAULT_VISEME_MAP['viseme_aa'])
        
        # Duration
        duration = frame_per_char
        if char in ' .,;':
            duration *= 2
            viseme_data_list = DEFAULT_VISEME_MAP['viseme_sil']
            
        # Apply Viseme Data (Set multiple shape keys)
        # We need to animate FROM previous state TO this state.
        # Ideally, we keyframe the transition.
        
        # For every shape key in this viseme:
        # 1. RAMP UP from current val (likely 0 or previous) to Target Value
        # 2. Keyframes: Start (Prev Frame), Peak (Mid), End (Next Start)
        
        # Optimization: We reset ALL involved keys to 0 for the "base" of the next sound?
        # Or we let them blend?
        # To avoid "stacking" or getting stuck, we should key ALL keys in our map for every frame? No, too slow.
        # Keyframe Strategy:
        # At (current_frame + duration/2): Set TARGET values for keys in this viseme.
        # At (current_frame + duration): Set 0 for keys in this viseme?
        
        # Better Strategy:
        # For this viseme, set keys to Value.
        # For ALL OTHER keys in the map, set to 0.
        
        peak_frame = current_frame + (duration / 2)
        end_frame_char = current_frame + duration
        
        # SET TARGETS
        active_keys_in_this_viseme = set()
        for item in viseme_data_list:
            k_name = item['name']
            k_val = item['value'] * 0.8 # Scale down slightly as values are extreme
            active_keys_in_this_viseme.add(k_name)
            
            if k_name in obj.data.shape_keys.key_blocks:
                kb = obj.data.shape_keys.key_blocks[k_name]
                kb.value = k_val
                kb.keyframe_insert(data_path="value", frame=peak_frame)
                
        # RESET OTHERS (To prevent sticking)
        # We only reset keys that are NOT in this viseme but are part of the overall map
        for k_name in all_keys:
            if k_name not in active_keys_in_this_viseme:
                if k_name in obj.data.shape_keys.key_blocks:
                    kb = obj.data.shape_keys.key_blocks[k_name]
                    kb.value = 0
                    kb.keyframe_insert(data_path="value", frame=peak_frame)
        
        current_frame += duration
        i += chars_consumed
        
    print(f"Detailed lip sync finished at frame {current_frame}")

else:
    print(f"Mesh {mesh_name} not found or has no shape keys.")


"""

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(10)
            print(f"Connecting to Blender MCP at {HOST}:{PORT}...")
            s.connect((HOST, PORT))
            
            command = {
                "type": "execute_code",
                "params": {
                    "code": blender_script
                }
            }
            
            s.sendall((json.dumps(command) + "\n").encode('utf-8'))
            
             # Receive all data
            response = ""
            while True:
                try:
                    chunk = s.recv(4096).decode('utf-8')
                    if not chunk: break
                    response += chunk
                    break 
                except socket.timeout:
                    break
            
            print(f"Response: {response}")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    animate_lip_sync()
