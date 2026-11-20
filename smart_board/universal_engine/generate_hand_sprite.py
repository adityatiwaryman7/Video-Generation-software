"""
HD Hand Sprite Generator with Calibrated Marker Tip
Generates an authentic transparent RGBA PNG sprite of a human hand holding a whiteboard marker,
angled naturally from the bottom-right with a calibrated marker tip at (TIP_X, TIP_Y).
"""

import os
import sys

# Ensure UTF-8 on Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

from PIL import Image, ImageDraw, ImageFilter

import math

def generate_hand_sprite(output_path: str = "smart_board/universal_engine/assets/hand.png"):
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    # Canvas size: 360 x 480
    w, h = 360, 480
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # The marker tip is calibrated at (25, 25)
    tip_x, tip_y = 25, 25

    # Marker Angle: ~45 degrees pointing down-right from tip
    # 1. Marker Nib (Bullet Tip)
    nib_pts = [
        (tip_x, tip_y),
        (tip_x + 12, tip_y + 4),
        (tip_x + 16, tip_y + 16),
        (tip_x + 4, tip_y + 12)
    ]
    draw.polygon(nib_pts, fill=(20, 25, 35, 255)) # Dark ink bullet tip

    # 2. Marker Cone Collar
    cone_pts = [
        (tip_x + 10, tip_y + 6),
        (tip_x + 28, tip_y + 16),
        (tip_x + 38, tip_y + 38),
        (tip_x + 16, tip_y + 28),
        (tip_x + 6, tip_y + 10)
    ]
    draw.polygon(cone_pts, fill=(70, 75, 85, 255))

    # 3. Marker Barrel (Cylindrical body of whiteboard pen)
    barrel_pts = [
        (tip_x + 24, tip_y + 20),
        (tip_x + 160, tip_y + 156),
        (tip_x + 138, tip_y + 178),
        (tip_x + 20, tip_y + 24)
    ]
    draw.polygon(barrel_pts, fill=(240, 242, 245, 255), outline=(160, 165, 175, 255))

    # Blue Brand Stripe on Marker Barrel
    stripe_pts = [
        (tip_x + 50, tip_y + 46),
        (tip_x + 75, tip_y + 71),
        (tip_x + 60, tip_y + 86),
        (tip_x + 35, tip_y + 61)
    ]
    draw.polygon(stripe_pts, fill=(30, 90, 200, 255))

    # 4. Human Fingers Gripping Marker
    skin_base = (245, 200, 170, 255)
    skin_shadow = (220, 165, 135, 255)
    skin_highlight = (255, 220, 195, 255)

    # Index Finger (Resting along marker top)
    index_pts = [
        (tip_x + 55, tip_y + 55),
        (tip_x + 95, tip_y + 70),
        (tip_x + 145, tip_y + 120),
        (tip_x + 130, tip_y + 150),
        (tip_x + 75, tip_y + 90)
    ]
    draw.polygon(index_pts, fill=skin_base, outline=skin_shadow)

    # Index Finger Knuckle & Nail Highlight
    draw.ellipse([tip_x + 58, tip_y + 56, tip_x + 72, tip_y + 70], fill=skin_highlight)

    # Thumb (Wrapping from underneath to pinch marker)
    thumb_pts = [
        (tip_x + 48, tip_y + 82),
        (tip_x + 85, tip_y + 75),
        (tip_x + 130, tip_y + 135),
        (tip_x + 110, tip_y + 165),
        (tip_x + 65, tip_y + 125)
    ]
    draw.polygon(thumb_pts, fill=skin_shadow, outline=(190, 140, 110, 255))
    draw.ellipse([tip_x + 52, tip_y + 85, tip_x + 68, tip_y + 102], fill=skin_highlight)

    # Middle Finger (Supporting underneath)
    middle_pts = [
        (tip_x + 90, tip_y + 115),
        (tip_x + 140, tip_y + 155),
        (tip_x + 175, tip_y + 200),
        (tip_x + 150, tip_y + 225),
        (tip_x + 115, tip_y + 170)
    ]
    draw.polygon(middle_pts, fill=skin_shadow, outline=(180, 130, 100, 255))

    # Ring & Pinky Fingers Curled Back
    draw.ellipse([tip_x + 140, tip_y + 185, tip_x + 200, tip_y + 245], fill=skin_shadow)
    draw.ellipse([tip_x + 170, tip_y + 225, tip_x + 225, tip_y + 285], fill=(205, 150, 120, 255))

    # 5. Hand Palm & Wrist Body (Extending off to bottom right)
    palm_pts = [
        (tip_x + 110, tip_y + 140),
        (tip_x + 230, tip_y + 220),
        (w - 20, h - 30),
        (w - 100, h),
        (tip_x + 130, tip_y + 260)
    ]
    draw.polygon(palm_pts, fill=skin_base, outline=skin_shadow)

    # Sleeve Cuff (Soft dark blue shirt sleeve at wrist)
    sleeve_pts = [
        (tip_x + 200, tip_y + 280),
        (w, tip_y + 340),
        (w, h),
        (tip_x + 180, h)
    ]
    draw.polygon(sleeve_pts, fill=(35, 45, 65, 255), outline=(20, 30, 45, 255))

    # Subtle smooth filter for anti-aliasing
    smoothed = img.filter(ImageFilter.SMOOTH_MORE)
    smoothed.save(output_path, "PNG")
    print(f"✅ Hand sprite generated at: {output_path} (Tip calibrated at x={tip_x}, y={tip_y})")
    return output_path, (tip_x, tip_y)

if __name__ == "__main__":
    generate_hand_sprite()
