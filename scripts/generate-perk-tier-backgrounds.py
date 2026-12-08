"""Build the blue and purple perk backplates from the supplied green texture.

Run `python scripts/generate-perk-tier-backgrounds.py` after changing a target hue.
Requires Pillow locally. The app uses the checked-in PNGs directly.
"""

from pathlib import Path
from statistics import median

from PIL import Image


ROOT = Path(__file__).resolve().parents[1] / "images"
SOURCE = ROOT / "tier-perk-01.png"
TARGET_HUES = {"02": 214, "03": 284}


def build_tier_background(tier: str, target_hue: int) -> None:
    source = Image.open(SOURCE).convert("RGBA")
    hsv = source.convert("HSV")
    hue_values = [
        hue
        for (hue, saturation, _), alpha in zip(hsv.getdata(), source.getchannel("A").getdata())
        if alpha > 64 and saturation > 80
    ]
    source_hue = median(hue_values)
    target = target_hue * 255 / 360
    hue_shift = round(target - source_hue)

    pixels = []
    for (hue, saturation, value) in hsv.getdata():
        pixels.append(((hue + hue_shift) % 256, saturation, value))

    recolored = Image.new("HSV", source.size)
    recolored.putdata(pixels)
    output = recolored.convert("RGBA")
    output.putalpha(source.getchannel("A"))
    output.save(ROOT / f"tier-perk-{tier}.png")


for tier, target_hue in TARGET_HUES.items():
    build_tier_background(tier, target_hue)
    print(f"Created perk tier {int(tier)} background at hue {target_hue}.")
