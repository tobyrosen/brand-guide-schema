import json

with open("brand.json", encoding="utf-8") as f:
    brand = json.load(f)

primary_color = brand["colors"]["primary"]["hex"]
primary_usage = brand["colors"]["primary"].get("usage", "")
voice_tone = brand["voice"]["tone"]
voice_examples = brand["voice"].get("examples", [])
audience = brand.get("audience", {}).get("primary", "")
restrictions = brand.get("restrictions", [])
