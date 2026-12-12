import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

def create_official_icons():
    src_path = r"C:\Users\nikhi\.gemini\antigravity\brain\dc39332d-71ee-4355-8943-f0a9688050f8\.user_uploaded\media_1794569797535_b186fdb7.jpg"
    out_dir = r"C:\Users\nikhi\Documents\AQM Application\frontend\assets\icons"
    img_dir = r"C:\Users\nikhi\Documents\AQM Application\frontend\assets\images"
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(img_dir, exist_ok=True)

    # 1. Load original logo
    orig = Image.open(src_path).convert("RGBA")
    
    # Crop to exact non-white bounding box
    # Convert white background to transparent
    datas = orig.getdata()
    new_data = []
    for item in datas:
        # Check if near white
        if item[0] > 240 and item[1] > 240 and item[2] > 240:
            new_data.append((255, 255, 255, 0))
        else:
            new_data.append(item)
    orig.putdata(new_data)
    
    bbox = orig.getbbox()
    cropped_emblem = orig.crop(bbox) # Bounding box of the emblem
    
    # Save transparent master logo in assets/images/
    cropped_emblem.save(os.path.join(img_dir, "vvp_official_logo.png"), "PNG")
    print("Saved transparent master logo: vvp_official_logo.png")

    # ========================================================
    # DESIGN 1: Official White Premium Canvas (Play Store 512x512)
    # Safe zone compliant (Android Squircle Safe)
    # ========================================================
    canvas1 = Image.new("RGBA", (512, 512), (255, 255, 255, 255))
    
    # Scale emblem to fit within 430x430 (safe zone)
    emblem_w, emblem_h = cropped_emblem.size
    scale1 = min(420 / emblem_w, 420 / emblem_h)
    new_w1 = int(emblem_w * scale1)
    new_h1 = int(emblem_h * scale1)
    resized1 = cropped_emblem.resize((new_w1, new_h1), Image.Resampling.LANCZOS)
    
    pos_x1 = (512 - new_w1) // 2
    pos_y1 = (512 - new_h1) // 2
    
    canvas1.paste(resized1, (pos_x1, pos_y1), resized1)
    canvas1_rgb = canvas1.convert("RGB")
    path_d1 = os.path.join(out_dir, "playstore_icon_official_white_512x512.png")
    canvas1_rgb.save(path_d1, "PNG")
    print(f"Generated Design 1: {path_d1}")

    # ========================================================
    # DESIGN 2: Royal Navy & Gold Edition with "AQM" Quality Badge
    # Deep institutional gradient with white card pedestal and gold AQM banner
    # ========================================================
    canvas2 = Image.new("RGBA", (512, 512), (15, 23, 42, 255)) # Dark navy base
    draw2 = ImageDraw.Draw(canvas2)
    
    # Vertical gradient from #1e3a8a to #0f172a
    for y in range(512):
        r = int(30 - (15 * (y / 512)))
        g = int(58 - (35 * (y / 512)))
        b = int(138 - (96 * (y / 512)))
        draw2.line([(0, y), (512, y)], fill=(r, g, b, 255))
        
    # Draw elevated circular / squircle white pedestal with subtle shadow
    # Center: (256, 230), radius: 180
    pedestal = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    ped_draw = ImageDraw.Draw(pedestal)
    
    # Subtle drop shadow
    ped_draw.ellipse([76, 54, 436, 414], fill=(0, 0, 0, 70))
    pedestal = pedestal.filter(ImageFilter.GaussianBlur(10))
    canvas2.alpha_composite(pedestal)
    
    # White pedestal circle
    draw2 = ImageDraw.Draw(canvas2)
    draw2.ellipse([76, 50, 436, 410], fill=(255, 255, 255, 255), outline=(226, 232, 240, 255), width=3)
    
    # Scale emblem to fit on pedestal
    scale2 = min(320 / emblem_w, 320 / emblem_h)
    new_w2 = int(emblem_w * scale2)
    new_h2 = int(emblem_h * scale2)
    resized2 = cropped_emblem.resize((new_w2, new_h2), Image.Resampling.LANCZOS)
    pos_x2 = (512 - new_w2) // 2
    pos_y2 = 60 + (340 - new_h2) // 2
    canvas2.paste(resized2, (pos_x2, pos_y2), resized2)
    
    # Sleek Golden Pill Badge at bottom: "AQM PORTAL"
    badge_w, badge_h = 240, 48
    bx0 = (512 - badge_w) // 2
    by0 = 432
    bx1 = bx0 + badge_w
    by1 = by0 + badge_h
    
    # Badge shadow
    badge_shadow = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    b_sdraw = ImageDraw.Draw(badge_shadow)
    b_sdraw.rounded_rectangle([bx0, by0 + 3, bx1, by1 + 3], radius=24, fill=(0, 0, 0, 80))
    badge_shadow = badge_shadow.filter(ImageFilter.GaussianBlur(4))
    canvas2.alpha_composite(badge_shadow)
    
    # Badge gold background
    draw2 = ImageDraw.Draw(canvas2)
    draw2.rounded_rectangle([bx0, by0, bx1, by1], radius=24, fill=(245, 158, 11, 255), outline=(254, 243, 199, 255), width=2)
    
    # Try loading bold font or fallback
    try:
        font = ImageFont.truetype("arialbd.ttf", 22)
    except:
        font = ImageFont.load_default()
        
    text = "AQM PORTAL"
    bbox_t = draw2.textbbox((0, 0), text, font=font)
    tw = bbox_t[2] - bbox_t[0]
    th = bbox_t[3] - bbox_t[1]
    tx = bx0 + (badge_w - tw) // 2
    ty = by0 + (badge_h - th) // 2 - 2
    draw2.text((tx, ty), text, fill=(15, 23, 42, 255), font=font)

    canvas2_rgb = canvas2.convert("RGB")
    path_d2 = os.path.join(out_dir, "playstore_icon_royal_navy_512x512.png")
    canvas2_rgb.save(path_d2, "PNG")
    print(f"Generated Design 2: {path_d2}")

    # ========================================================
    # DESIGN 3: Pure Emblem Badge (Transparent 512x512 for Adaptive Icon)
    # ========================================================
    canvas3 = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    scale3 = min(440 / emblem_w, 440 / emblem_h)
    new_w3 = int(emblem_w * scale3)
    new_h3 = int(emblem_h * scale3)
    resized3 = cropped_emblem.resize((new_w3, new_h3), Image.Resampling.LANCZOS)
    pos_x3 = (512 - new_w3) // 2
    pos_y3 = (512 - new_h3) // 2
    canvas3.paste(resized3, (pos_x3, pos_y3), resized3)
    path_d3 = os.path.join(out_dir, "app_icon_adaptive_foreground_512x512.png")
    canvas3.save(path_d3, "PNG")
    print(f"Generated Design 3: {path_d3}")

    # Also copy to artifact directory for presentation
    artifact_dir = r"C:\Users\nikhi\.gemini\antigravity\brain\dc39332d-71ee-4355-8943-f0a9688050f8"
    canvas1_rgb.save(os.path.join(artifact_dir, "official_logo_icon_white.png"), "PNG")
    canvas2_rgb.save(os.path.join(artifact_dir, "official_logo_icon_navy.png"), "PNG")
    print("Copied preview images to artifact directory!")

if __name__ == "__main__":
    create_official_icons()
