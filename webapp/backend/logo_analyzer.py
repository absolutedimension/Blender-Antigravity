"""Analyze uploaded logo image using Claude Vision API."""
import base64
import json
import anthropic


client = anthropic.Anthropic()


def analyze_logo(image_bytes: bytes, mime_type: str = "image/png") -> dict:
    """
    Send logo image to Claude Vision and extract design parameters
    for 3D model generation.
    """
    b64 = base64.standard_b64encode(image_bytes).decode("utf-8")

    prompt = """Analyze this logo image carefully and return a JSON object with these exact fields:

{
  "brand_name": "Primary brand name text (e.g. 'TrigunAI')",
  "tagline": "Secondary text or tagline (e.g. 'INNOVATIONS'), empty string if none",
  "shape_type": "dominant shape: 'triskelion', 'triangle', 'circle', 'hexagon', 'star', 'abstract', or 'text_only'",
  "blade_count": 3,
  "colors": {
    "primary": [r, g, b],
    "secondary": [r, g, b],
    "accent": [r, g, b],
    "background": [r, g, b]
  },
  "style": "metallic | flat | gradient | neon | minimal",
  "has_circuit_pattern": true or false,
  "text_split": {
    "part1": "first part of brand_name (e.g. 'Trigun')",
    "part2": "second part of brand_name (e.g. 'AI')",
    "split_index": 6
  },
  "roughness": 0.10,
  "metallic": 0.90,
  "emit_strength": 2.5,
  "description": "One sentence describing the overall logo feel"
}

Rules:
- All RGB values must be floats between 0.0 and 1.0 (divide by 255)
- blade_count should be 3 for triskelion logos, else 1
- split_index is the character index where brand_name splits (e.g. 'TrigunAI' splits at 6)
- If you cannot detect a text split, set split_index to -1 and part1/part2 to empty
- roughness between 0.05 (mirror) and 0.40 (matte)
- emit_strength between 0.5 (subtle glow) and 4.0 (intense)
- Return ONLY the JSON, no explanation or markdown fences"""

    response = client.messages.create(
        model="claude-opus-4-7",
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": mime_type,
                            "data": b64,
                        },
                    },
                    {"type": "text", "text": prompt},
                ],
            }
        ],
    )

    raw = response.content[0].text.strip()
    # Strip markdown fences if Claude included them anyway
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    params = json.loads(raw)
    return _normalize(params)


def _normalize(p: dict) -> dict:
    """Apply defaults and clamp values."""
    p.setdefault("brand_name", "LOGO")
    p.setdefault("tagline", "")
    p.setdefault("shape_type", "abstract")
    p.setdefault("blade_count", 3)
    p.setdefault("style", "metallic")
    p.setdefault("has_circuit_pattern", False)
    p.setdefault("roughness", 0.12)
    p.setdefault("metallic", 0.88)
    p.setdefault("emit_strength", 2.5)
    p.setdefault("description", "")

    colors = p.setdefault("colors", {})
    colors.setdefault("primary", [0.02, 0.07, 0.42])
    colors.setdefault("secondary", [0.04, 0.46, 0.90])
    colors.setdefault("accent", [0.82, 0.60, 0.03])
    colors.setdefault("background", [0.01, 0.02, 0.07])

    ts = p.setdefault("text_split", {})
    ts.setdefault("part1", p["brand_name"])
    ts.setdefault("part2", "")
    ts.setdefault("split_index", -1)

    p["roughness"] = max(0.04, min(0.45, float(p["roughness"])))
    p["metallic"] = max(0.0, min(1.0, float(p["metallic"])))
    p["emit_strength"] = max(0.2, min(5.0, float(p["emit_strength"])))

    return p


def default_trigunai_params() -> dict:
    """Return hardcoded params for the TrigunAI logo (no image needed)."""
    return {
        "brand_name": "TrigunAI",
        "tagline": "INNOVATIONS",
        "shape_type": "triskelion",
        "blade_count": 3,
        "colors": {
            "primary": [0.02, 0.07, 0.42],
            "secondary": [0.04, 0.46, 0.90],
            "accent": [0.82, 0.60, 0.03],
            "background": [0.01, 0.02, 0.07],
        },
        "style": "metallic",
        "has_circuit_pattern": True,
        "text_split": {"part1": "Trigun", "part2": "AI", "split_index": 6},
        "roughness": 0.09,
        "metallic": 0.90,
        "emit_strength": 2.5,
        "description": "Premium metallic triskelion with circuit board patterns and Fresnel rim glow",
    }
