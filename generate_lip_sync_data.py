import json

# Configuration
text = "The archaeological team, working diligently under the harsh desert sun, unearthed a massive basalt slab. It was immediately clear that this was no ordinary find; the surface was covered in finely etched cuneiform, telling a complex tale of a dynasty previously unknown to historians. The site's remote location, perched high on a narrow plateau, suggested the culture was isolated, maintaining its traditions long after neighboring empires had fallen. The tension in the camp was palpable as Dr. Elara carefully began the delicate process of transcription, hoping to unlock the secrets held within the thousand-year-old stone."

fps = 24
wpm = 130 
avg_char_per_sec = (wpm * 5) / 60
seconds_per_char = 1.0 / avg_char_per_sec

# USER PROVIDED COMPLEX VISEME MAP
DEFAULT_VISEME_MAP = {
    "viseme_sil": [
        { "name": "Nose_Nostril_Dilate_L", "value": 0.3 },
        { "name": "Nose_Nostril_Dilate_R", "value": 0.3 },
        { "name": "Front Torso", "value": 0.25 },
        { "name": "Mouth_Smile_L", "value": 0.1 },
        { "name": "Mouth_Smile_R", "value": 0.1 }
    ],
    "viseme_aa": [
        { "name": "V_Open", "value": 2.0 },
        { "name": "Jaw_Open", "value": 0.95 },
        { "name": "V_Lip_Open", "value": 2.0 },
        { "name": "Mouth_Roll_Out_Lower_L", "value": 0.8 },
        { "name": "Mouth_Roll_Out_Lower_R", "value": 0.8 },
        { "name": "Tongue_Down", "value": 2.0 },
        { "name": "Mouth_Stretch_L", "value": 0.9 },
        { "name": "Mouth_Stretch_R", "value": 0.9 },
        { "name": "Head_Forward", "value": 0.7 },
        { "name": "Head_Turn_Up", "value": 0.3 },
        { "name": "Front Torso", "value": 0.2 },
        { "name": "Collar Size", "value": 0.4 },
        { "name": "Brow_Raise_Inner_L", "value": 0.8 },
        { "name": "Brow_Raise_Inner_R", "value": 0.8 },
        { "name": "Eye_Wide_L", "value": 0.4 },
        { "name": "Eye_Wide_R", "value": 0.4 }
    ],
    "viseme_E": [
        { "name": "V_Wide", "value": 1.5 },
        { "name": "Jaw_Open", "value": 0.6 },
        { "name": "Cheek_Raise_L", "value": 1.5 },
        { "name": "Cheek_Raise_R", "value": 1.5 },
        { "name": "Mouth_Dimple_L", "value": 1.0 },
        { "name": "Mouth_Dimple_R", "value": 1.0 },
        { "name": "V_Dental_Lip", "value": 1.0 },
        { "name": "Neck_Tighten_L", "value": 1.5 },
        { "name": "Neck_Tighten_R", "value": 1.5 },
        { "name": "Head_Tilt_R", "value": 0.3 },
        { "name": "Eye_Squint_L", "value": 0.8 },
        { "name": "Eye_Squint_R", "value": 0.8 }
    ],
    "viseme_I": [
        { "name": "V_Wide", "value": 2.2 },
        { "name": "Mouth_Smile_L", "value": 1.0 },
        { "name": "Mouth_Smile_R", "value": 1.0 },
        { "name": "Jaw_Open", "value": 0.5 },
        { "name": "V_Lip_Open", "value": 1.8 },
        { "name": "Mouth_Drop_Lower", "value": 1.5 },
        { "name": "Neck_Tighten_L", "value": 1.5 },
        { "name": "Neck_Tighten_R", "value": 1.5 },
        { "name": "Head_Backward", "value": 0.4 },
        { "name": "Collar Size 2", "value": 0.4 }
    ],
    "viseme_O": [
        { "name": "V_Tight_O", "value": 2.2 },
        { "name": "Jaw_Open", "value": 1.0 },
        { "name": "Mouth_Funnel_Down_L", "value": 0.8 },
        { "name": "Mouth_Funnel_Down_R", "value": 0.8 },
        { "name": "Head_Turn_Down", "value": 0.5 },
        { "name": "Brow_Compress_L", "value": 0.7 },
        { "name": "Brow_Compress_R", "value": 0.7 },
        { "name": "Back Torso", "value": 0.5 }
    ],
    "viseme_U": [
        { "name": "V_Tight_O", "value": 1.8 },
        { "name": "Mouth_Pucker_Up_L", "value": 1.8 },
        { "name": "Mouth_Pucker_Up_R", "value": 1.8 },
        { "name": "Jaw_Open", "value": 0.7 },
        { "name": "Head_Forward", "value": 0.6 },
        { "name": "Nose_Tip_Down", "value": 0.6 },
        { "name": "Eye_Wide_L", "value": 0.5 },
        { "name": "Eye_Wide_R", "value": 0.5 }
    ],
    "viseme_PP": [
        { "name": "V_Explosive", "value": 1.8 },
        { "name": "Mouth_Press_L", "value": 1.5 },
        { "name": "Mouth_Press_R", "value": 1.5 },
        { "name": "Jaw_Open", "value": 0.3 },
        { "name": "Eye_Blink_L", "value": 1.0 },
        { "name": "Eye_Blink_R", "value": 1.0 },
        { "name": "Head_Turn_Down", "value": 0.65 },
        { "name": "Collar Size", "value": 0.5 }
    ],
     "viseme_FF": [
        { "name": "V_Dental_Lip", "value": 1.8 },
        { "name": "Jaw_Open", "value": 0.7 },
        { "name": "Mouth_Roll_In_Lower_L", "value": 0.5 },
        { "name": "Mouth_Roll_In_Lower_R", "value": 0.5 },
        { "name": "Nose_Nostril_Dilate_L", "value": 0.8 },
        { "name": "Nose_Nostril_Dilate_R", "value": 0.8 },
        { "name": "Head_Turn_L", "value": 0.25 }
    ],
    "viseme_TH": [
        { "name": "V_Dental_Lip", "value": 1.0 },
        { "name": "Tongue_Out", "value": 2.0 }, 
        { "name": "Tongue_Extend", "value": 1.5 },
        { "name": "Tongue_Narrow", "value": 1.2 },
        { "name": "Jaw_Open", "value": 0.6 },
        { "name": "Mouth_Roll_In_Upper_L", "value": 0.4 },
        { "name": "Mouth_Roll_In_Upper_R", "value": 0.4 },
        { "name": "Head_Forward", "value": 0.5 },
        { "name": "Head_Tilt_L", "value": 0.2 },
        { "name": "Neck_Swallow_Up", "value": 0.7 },
        { "name": "Brow_Compress_L", "value": 0.5 },
        { "name": "Brow_Compress_R", "value": 0.5 }
    ],
    "viseme_DD": [
        { "name": "V_Dental_Lip", "value": 0.5 },
        { "name": "Tongue_Tip_Up", "value": 2.0 },
        { "name": "Tongue_Twist_L", "value": 0.3 },
        { "name": "V_Affricate", "value": 0.8 },
        { "name": "Jaw_Open", "value": 0.5 },
        { "name": "Jaw_L", "value": 0.4 },
        { "name": "Jaw_R", "value": 0.4 },
        { "name": "Head_Turn_Down", "value": 0.5 },
        { "name": "Neck_Tighten_L", "value": 0.3 },
        { "name": "Neck_Tighten_R", "value": 0.3 },
        { "name": "Brow_Raise_Outer_L", "value": 0.7 },
        { "name": "Brow_Raise_Outer_R", "value": 0.7 }
    ],
    "viseme_kk": [
        { "name": "V_Open", "value": 0.9 },
        { "name": "V_Tongue_Raise", "value": 2.0 },
        { "name": "Tongue_Mid_Up", "value": 1.0 },
        { "name": "Jaw_Open", "value": 0.7 },
        { "name": "Mouth_Frown_L", "value": 0.9 },
        { "name": "Mouth_Frown_R", "value": 0.9 },
        { "name": "Neck_Swallow_Up", "value": 1.2 },
        { "name": "Neck_Tighten_L", "value": 0.6 },
        { "name": "Neck_Tighten_R", "value": 0.6 },
        { "name": "Head_Backward", "value": 0.7 },
        { "name": "Jaw_Backward", "value": 0.5 },
        { "name": "Brow_Compress_L", "value": 0.5 }
    ],
    "viseme_SS": [
        { "name": "V_Wide", "value": 1.5 },
        { "name": "Jaw_Open", "value": 0.15 },
        { "name": "Tongue_Tip_Up", "value": 1.0 },
        { "name": "Mouth_Press_L", "value": 0.4 },
        { "name": "Mouth_Press_R", "value": 0.4 },
        { "name": "Cheek_Suck_L", "value": 0.8 },
        { "name": "Cheek_Suck_R", "value": 0.8 },
        { "name": "Nose_Sneer_L", "value": 1.0 },
        { "name": "Nose_Sneer_R", "value": 1.0 },
        { "name": "Eye_Squint_L", "value": 0.7 },
        { "name": "Eye_Squint_R", "value": 0.7 },
        { "name": "Neck_Tighten_L", "value": 1.2 },
        { "name": "Neck_Tighten_R", "value": 1.2 },
        { "name": "Head_Tilt_L", "value": 0.25 }
    ],
    "viseme_CH": [
        { "name": "V_Affricate", "value": 1.5 },
        { "name": "Mouth_Funnel_Up_L", "value": 0.8 },
        { "name": "Mouth_Funnel_Up_R", "value": 0.8 },
        { "name": "Jaw_Open", "value": 0.4 },
        { "name": "Head_Forward", "value": 0.5 },
        { "name": "Eye_Blink_L", "value": 0.5 },
        { "name": "Eye_Blink_R", "value": 0.5 }
    ],
     "viseme_RR": [
        { "name": "Mouth_Pucker_Up_L", "value": 1.4 },
        { "name": "Mouth_Pucker_Up_R", "value": 1.4 },
        { "name": "Tongue_Roll", "value": 2.0 },
        { "name": "Head_Turn_Up", "value": 0.3 },
        { "name": "Brow_Compress_L", "value": 0.8 },
        { "name": "Brow_Compress_R", "value": 0.8 },
        { "name": "Cheek_Suck_L", "value": 0.6 },
        { "name": "Cheek_Suck_R", "value": 0.6 }
    ],
    "viseme_nn": [
        { "name": "V_Wide", "value": 1.0 },
        { "name": "Tongue_Tip_Up", "value": 1.2 },
        { "name": "Jaw_Down", "value": 1.0 },
        { "name": "Nose_Nostril_Raise_L", "value": 0.7 },
        { "name": "Nose_Nostril_Raise_R", "value": 0.7 },
        { "name": "Head_Tilt_L", "value": 0.25 }
    ]
}

# Simplified Character -> Viseme ID Mapping
char_to_viseme_id = {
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
    'h': 'viseme_sil', 
    'th': 'viseme_TH', 
    'ch': 'viseme_CH',
    'sh': 'viseme_CH', 
    ' ': 'viseme_sil', '.': 'viseme_sil', ',': 'viseme_sil', ';': 'viseme_sil'
}

def generate_data():
    timeline = []
    current_time = 0.0
    
    i = 0
    while i < len(text):
        char = text[i].lower()
        
        # Lookahead
        viseme_id = None
        chars_consumed = 1
        
        if i + 1 < len(text):
            pair = text[i:i+2].lower()
            if pair in ['th', 'ch', 'sh']:
                viseme_id = char_to_viseme_id.get(pair)
                chars_consumed = 2
        
        if not viseme_id:
            viseme_id = char_to_viseme_id.get(char, 'viseme_aa')
            
        viseme_data_list = DEFAULT_VISEME_MAP.get(viseme_id, DEFAULT_VISEME_MAP['viseme_aa'])
        
        # Duration
        duration = seconds_per_char
        if char in ' .,;':
            duration *= 2
            viseme_data_list = DEFAULT_VISEME_MAP['viseme_sil']
            viseme_id = 'viseme_sil'
            
        event = {
            "char": text[i:i+chars_consumed],
            "viseme_id": viseme_id,
            "start_time": round(current_time, 3),
            "duration": round(duration, 3),
            "shape_keys": viseme_data_list
        }
        timeline.append(event)
        
        current_time += duration
        i += chars_consumed

    # Output to JSON file
    with open('lip_sync_data.json', 'w') as f:
        json.dump(timeline, f, indent=2)
    
    print(f"Generated lip_sync_data.json with {len(timeline)} events.")

if __name__ == "__main__":
    generate_data()
