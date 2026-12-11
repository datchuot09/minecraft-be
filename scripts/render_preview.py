#!/usr/bin/env python3
"""
Render a high-resolution UI preview mockup using the ACTUAL generated
GlassUI textures from pack/textures/ui/ so users can preview the Start Screen,
In-Game HUD, and Inventory/Settings Glassmorphism UI.
"""

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT_DIR = Path(__file__).resolve().parent.parent
PACK_DIR = ROOT_DIR / "pack"
UI_TEX = PACK_DIR / "textures" / "ui"
PREVIEW_OUT = ROOT_DIR / "preview" / "glassui_preview.png"


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def render_nineslice(tex_name: str, target_w: int, target_h: int, alpha_mult: float = 1.0) -> Image.Image:
    """Render a Bedrock 9-slice PNG texture to target_w x target_h."""
    img = Image.open(UI_TEX / f"{tex_name}.png").convert("RGBA")
    meta_path = UI_TEX / f"{tex_name}.json"
    if not meta_path.exists():
        out = img.resize((target_w, target_h), Image.Resampling.NEAREST)
    else:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        ns = meta["nineslice_size"]
        if isinstance(ns, int):
            l = t = r = b = ns
        else:
            l, t, r, b = ns
        w, h = img.size
        # Scale corner size up cleanly for HiDPI preview (2x)
        scale = 2
        dl, dt, dr, db = l * scale, t * scale, r * scale, b * scale
        dl = min(dl, target_w // 2)
        dr = min(dr, target_w - dl)
        dt = min(dt, target_h // 2)
        db = min(db, target_h - dt)

        out = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
        cw, ch = max(1, target_w - dl - dr), max(1, target_h - dt - db)

        patches = [
            ((0, 0, l, t), (0, 0), (dl, dt)),
            ((l, 0, w - r, t), (dl, 0), (cw, dt)),
            ((w - r, 0, w, t), (target_w - dr, 0), (dr, dt)),
            ((0, t, l, h - b), (0, dt), (dl, ch)),
            ((l, t, w - r, h - b), (dl, dt), (cw, ch)),
            ((w - r, t, w, h - b), (target_w - dr, dt), (dr, ch)),
            ((0, h - b, l, h), (0, target_h - db), (dl, db)),
            ((l, h - b, w - r, h), (dl, target_h - db), (cw, db)),
            ((w - r, h - b, w, h), (target_w - dr, target_h - db), (dr, db)),
        ]
        for box, pos, sz in patches:
            if sz[0] <= 0 or sz[1] <= 0:
                continue
            crop = img.crop(box).resize(sz, Image.Resampling.LANCZOS)
            out.paste(crop, pos)

    if alpha_mult < 1.0:
        r_ch, g_ch, b_ch, a_ch = out.split()
        a_ch = a_ch.point(lambda p: int(p * alpha_mult))
        out = Image.merge("RGBA", (r_ch, g_ch, b_ch, a_ch))
    return out


def make_minecraft_scenic_bg(w: int, h: int) -> Image.Image:
    """Create a stylized Minecraft twilight mountain + lake panorama backdrop."""
    bg = Image.new("RGBA", (w, h), (15, 23, 42, 255))
    draw = ImageDraw.Draw(bg)

    # Twilight sky gradient
    for y in range(h):
        t = y / max(1, h - 1)
        if t < 0.58:
            k = t / 0.58
            r = int(14 + 42 * k)
            g = int(32 + 95 * k)
            b = int(78 + 115 * k)
        else:
            k = (t - 0.58) / 0.42
            r = int(20 + 18 * (1 - k))
            g = int(68 + 40 * (1 - k))
            b = int(92 + 52 * (1 - k))
        draw.line([(0, y), (w, y)], fill=(r, g, b, 255))

    # Blocky sun glow
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([int(w * 0.62), int(h * 0.08), int(w * 0.88), int(h * 0.42)], fill=(125, 211, 252, 95))
    gd.ellipse([int(w * 0.12), int(h * 0.14), int(w * 0.36), int(h * 0.46)], fill=(99, 102, 241, 65))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=38))
    bg = Image.alpha_composite(bg, glow)
    draw = ImageDraw.Draw(bg)

    # Stylized voxel mountains
    step = 24
    for layer_idx, (base_y, amp, freq, color) in enumerate([
        (int(h * 0.56), 95, 0.008, (22, 48, 76, 255)),
        (int(h * 0.64), 70, 0.012, (28, 72, 82, 255)),
        (int(h * 0.74), 48, 0.017, (34, 96, 74, 255)),
    ]):
        for x in range(0, w, step):
            ridge = int(amp * (0.5 + 0.5 * math.sin(x * freq + layer_idx * 1.9) * math.cos(x * freq * 0.5)))
            y0 = base_y - (ridge // step) * step
            draw.rectangle([x, y0, x + step - 1, h], fill=color)
            # Subtle grass/snow top cap
            cap_col = (186, 230, 253, 180) if layer_idx == 0 and y0 < base_y - 50 else (74, 168, 110, 255) if layer_idx == 2 else (45, 108, 118, 255)
            draw.rectangle([x, y0, x + step - 1, y0 + 8], fill=cap_col)

    # Stylized blocky clouds
    for cx, cy, cw, ch in [(90, 62, 160, 24), (420, 44, 210, 28), (940, 74, 180, 22), (1210, 50, 150, 24)]:
        draw.rectangle([cx, cy, cx + cw, cy + ch], fill=(240, 249, 255, 65))

    return bg


def draw_text_shadow(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, font, fill=(242, 248, 255, 255), anchor=None):
    x, y = xy
    draw.text((x + 1, y + 1), text, font=font, fill=(8, 13, 25, 190), anchor=anchor)
    draw.text((x, y), text, font=font, fill=fill, anchor=anchor)


def main() -> None:
    W, H = 1440, 900
    canvas = make_minecraft_scenic_bg(W, H)

    f_title = load_font(28, bold=True)
    f_sub = load_font(15, bold=False)
    f_hdr = load_font(18, bold=True)
    f_btn = load_font(16, bold=True)
    f_sm = load_font(13, bold=False)
    f_sm_b = load_font(13, bold=True)

    # Top Showcase Header Banner
    header_bar = render_nineslice("glass_card_dark", W - 64, 72, alpha_mult=0.92)
    canvas.alpha_composite(header_bar, (32, 24))
    accent_top = Image.open(UI_TEX / "glass_accent_line.png").convert("RGBA").resize((W - 120, 3))
    canvas.alpha_composite(accent_top, (60, 26))

    pack_icon = Image.open(PACK_DIR / "pack_icon.png").convert("RGBA").resize((48, 48), Image.Resampling.LANCZOS)
    canvas.alpha_composite(pack_icon, (48, 36))

    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (112, 36), "GlassUI — Glassmorphism UI/UX for Minecraft Bedrock Edition", f_title)
    draw_text_shadow(
        d,
        (112, 68),
        "Live Preview từ texture thật: Start Screen  •  Inventory & Controls  •  In-Game HUD (Mobile & PC)",
        f_sub,
        fill=(186, 230, 253, 240),
    )

    # ==========================================================
    # PANEL 1 (LEFT): START SCREEN CARD
    # ==========================================================
    p1_x, p1_y, p1_w, p1_h = 32, 120, 390, 500
    card1 = render_nineslice("glass_card", p1_w, p1_h, alpha_mult=0.90)
    canvas.alpha_composite(card1, (p1_x, p1_y))
    canvas.alpha_composite(Image.open(UI_TEX / "glass_accent_line.png").convert("RGBA").resize((p1_w - 40, 3)), (p1_x + 20, p1_y + 2))

    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (p1_x + p1_w // 2, p1_y + 34), "START SCREEN", f_hdr, fill=(125, 211, 252, 255), anchor="mm")
    draw_text_shadow(d, (p1_x + p1_w // 2, p1_y + 62), "MINECRAFT", load_font(30, bold=True), fill=(248, 250, 252, 255), anchor="mm")
    draw_text_shadow(d, (p1_x + p1_w // 2, p1_y + 88), "Bedrock Edition • Glassmorphism", f_sm, fill=(190, 215, 238, 220), anchor="mm")

    buttons = [
        ("Play  (Hover)", "button_borderless_lighthover", (186, 230, 253, 255)),
        ("Settings", "button_borderless_light", (242, 248, 255, 255)),
        ("Marketplace", "button_borderless_light", (242, 248, 255, 255)),
        ("Dressing Room (Pressed)", "button_borderless_lightpressed", (255, 255, 255, 255)),
        ("Quit Game", "button_borderless_dark", (226, 238, 248, 235)),
    ]
    by = p1_y + 124
    for label, tex, col in buttons:
        bimg = render_nineslice(tex, p1_w - 64, 52)
        canvas.alpha_composite(bimg, (p1_x + 32, by))
        d = ImageDraw.Draw(canvas)
        draw_text_shadow(d, (p1_x + p1_w // 2, by + 26), label, f_btn, fill=col, anchor="mm")
        by += 64

    # Version pill badge
    pill = render_nineslice("glass_pill", 136, 30)
    canvas.alpha_composite(pill, (p1_x + p1_w - 156, p1_y + p1_h - 46))
    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (p1_x + p1_w - 88, p1_y + p1_h - 31), "GlassUI v1.0", f_sm_b, fill=(125, 211, 252, 255), anchor="mm")

    # ==========================================================
    # PANEL 2 (CENTER): INVENTORY / CONTAINER + SLOTS
    # ==========================================================
    p2_x, p2_y, p2_w, p2_h = 446, 120, 524, 500
    dlg = render_nineslice("dialog_background_opaque", p2_w, p2_h, alpha_mult=0.90)
    canvas.alpha_composite(dlg, (p2_x, p2_y))

    # Tabs at top of inventory
    tabs = [
        ("Inventory", "TabTopFront", (125, 211, 252, 255)),
        ("Crafting", "TabTopBack", (200, 218, 238, 220)),
        ("Chest", "TabTopBack", (200, 218, 238, 220)),
        ("Furnace", "TabTopBack", (200, 218, 238, 220)),
    ]
    tx = p2_x + 22
    for tlabel, ttex, tcol in tabs:
        timg = render_nineslice(ttex, 114, 38)
        canvas.alpha_composite(timg, (tx, p2_y + 18))
        d = ImageDraw.Draw(canvas)
        draw_text_shadow(d, (tx + 57, p2_y + 37), tlabel, f_sm_b, fill=tcol, anchor="mm")
        tx += 122

    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (p2_x + 26, p2_y + 72), "Inventory & Container Slots", f_hdr, fill=(242, 248, 255, 255))

    # Search edit box
    edit_box = render_nineslice("edit_box_indent_hover", p2_w - 52, 38)
    canvas.alpha_composite(edit_box, (p2_x + 26, p2_y + 102))
    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (p2_x + 42, p2_y + 121), "Tìm vật phẩm... (Edit Box Focus)", f_sm, fill=(186, 230, 253, 215), anchor="lm")

    # 9x4 Inventory grid using real cell_image & highlight_slot
    slot_sz = 48
    gap = 4
    grid_x = p2_x + 28
    grid_y = p2_y + 156
    for row in range(4):
        for col in range(9):
            sx = grid_x + col * (slot_sz + gap)
            sy = grid_y + row * (slot_sz + gap) + (12 if row == 3 else 0)
            tex = "cell_image_invert" if (row, col) == (1, 4) else "cell_image_red" if (row, col) == (0, 8) else "cell_image"
            simg = render_nineslice(tex, slot_sz, slot_sz)
            canvas.alpha_composite(simg, (sx, sy))
            if (row, col) == (1, 4):
                hl = render_nineslice("highlight_slot", slot_sz, slot_sz)
                canvas.alpha_composite(hl, (sx, sy))
            # Stylized mini item icon dots in a few slots
            if (row, col) in [(0, 0), (0, 1), (0, 2), (1, 4), (3, 0), (3, 1), (3, 2), (3, 4)]:
                d = ImageDraw.Draw(canvas)
                item_colors = {
                    (0, 0): (56, 189, 248, 235),
                    (0, 1): (52, 211, 153, 235),
                    (0, 2): (251, 191, 36, 235),
                    (1, 4): (125, 211, 252, 255),
                    (3, 0): (148, 163, 184, 240),
                    (3, 1): (248, 113, 113, 240),
                    (3, 2): (167, 139, 250, 240),
                    (3, 4): (56, 189, 248, 255),
                }
                ic = item_colors[(row, col)]
                d.rounded_rectangle([sx + 12, sy + 12, sx + 36, sy + 36], radius=6, fill=ic, outline=(255, 255, 255, 190), width=2)

    # Tooltip preview over hovered slot
    tip = render_nineslice("purpleBorder", 200, 56)
    canvas.alpha_composite(tip, (grid_x + 4 * 52 + 12, grid_y + 10))
    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (grid_x + 4 * 52 + 24, grid_y + 22), "Diamond Sword", f_sm_b, fill=(125, 211, 252, 255))
    draw_text_shadow(d, (grid_x + 4 * 52 + 24, grid_y + 40), "Sharpness V • Glass Tooltip", f_sm, fill=(215, 230, 245, 220))

    # Footer note inside inventory card
    draw_text_shadow(d, (p2_x + 26, p2_y + 448), "Hover highlight + Translucent world backdrop (Classic & Pocket UI)", f_sm, fill=(186, 230, 253, 210))

    # ==========================================================
    # PANEL 3 (RIGHT): GLOBAL UI CONTROLS & 3 SUBPACK PRESETS
    # ==========================================================
    p3_x, p3_y, p3_w, p3_h = 994, 120, 414, 500
    card3 = render_nineslice("glass_card", p3_w, p3_h, alpha_mult=0.90)
    canvas.alpha_composite(card3, (p3_x, p3_y))
    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (p3_x + 24, p3_y + 26), "SETTINGS & GLOBAL UI", f_hdr, fill=(125, 211, 252, 255))

    # Toggles
    toggle_rows = [
        ("Show Coordinates Pill", "toggle_on"),
        ("Glass Chat Backdrop", "toggle_on_hover"),
        ("Classic Dark Mode", "toggle_off"),
    ]
    ty = p3_y + 68
    for tname, tfile in toggle_rows:
        draw_text_shadow(d, (p3_x + 24, ty + 14), tname, f_sub, anchor="lm")
        t_im = Image.open(UI_TEX / f"{tfile}.png").convert("RGBA").resize((56, 32), Image.Resampling.LANCZOS)
        canvas.alpha_composite(t_im, (p3_x + p3_w - 84, ty - 2))
        ty += 48

    # Slider
    draw_text_shadow(d, (p3_x + 24, ty + 12), "Glass Opacity / FOV Slider", f_sub)
    s_bg = render_nineslice("slider_background", p3_w - 56, 16)
    s_pr = render_nineslice("slider_progress", int((p3_w - 56) * 0.68), 16)
    s_kn = render_nineslice("slider_button_hover", 22, 30)
    canvas.alpha_composite(s_bg, (p3_x + 24, ty + 42))
    canvas.alpha_composite(s_pr, (p3_x + 24, ty + 42))
    canvas.alpha_composite(s_kn, (p3_x + 24 + int((p3_w - 56) * 0.68) - 11, ty + 35))

    # 3 Subpack opacity preset swatches
    draw_text_shadow(d, (p3_x + 24, ty + 90), "3 Chế Độ Kính (Subpacks):", f_hdr, fill=(242, 248, 255, 255))
    presets = [
        ("Crystal Frosted (Mặc định)", 0.88),
        ("Dark Smoked (Tương phản cao)", 0.98),
        ("Ultra Clear (Siêu trong suốt)", 0.62),
    ]
    py = ty + 124
    for pname, palpha in presets:
        sw = render_nineslice("glass_card_dark", p3_w - 48, 42, alpha_mult=palpha)
        canvas.alpha_composite(sw, (p3_x + 24, py))
        d = ImageDraw.Draw(canvas)
        draw_text_shadow(d, (p3_x + 40, py + 21), pname, f_sm_b, anchor="lm")
        draw_text_shadow(d, (p3_x + p3_w - 40, py + 21), f"{int(palpha*100)}%", f_sm, fill=(125, 211, 252, 255), anchor="rm")
        py += 52

    # ==========================================================
    # PANEL 4 (BOTTOM FULL WIDTH): IN-GAME HUD SHOWCASE
    # ==========================================================
    p4_x, p4_y, p4_w, p4_h = 32, 642, W - 64, 234
    hud_frame = render_nineslice("glass_card", p4_w, p4_h, alpha_mult=0.45)
    canvas.alpha_composite(hud_frame, (p4_x, p4_y))
    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (p4_x + 22, p4_y + 18), "IN-GAME HUD PREVIEW", f_hdr, fill=(125, 211, 252, 255))

    # Coordinates glass pill (top-left of HUD)
    coord_pill = render_nineslice("glass_pill", 220, 34)
    canvas.alpha_composite(coord_pill, (p4_x + 22, p4_y + 52))
    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (p4_x + 38, p4_y + 69), "Position: 128, 72, -456", f_sm_b, anchor="lm")

    # Glass Chat messages (left side)
    chat_msgs = [
        "<Steve> Giao diện kính mờ nhìn xuyên cảnh đẹp quá!",
        "[GlassUI] Đã bật chế độ Crystal Frosted (88%)",
    ]
    cy = p4_y + 102
    for msg in chat_msgs:
        cbg = render_nineslice("glass_card", 410, 32, alpha_mult=0.68)
        canvas.alpha_composite(cbg, (p4_x + 22, cy))
        d = ImageDraw.Draw(canvas)
        draw_text_shadow(d, (p4_x + 34, cy + 16), msg, f_sm, anchor="lm")
        cy += 38

    # Crosshair (center-top of HUD)
    cross = Image.open(UI_TEX / "cross_hair.png").convert("RGBA").resize((40, 40), Image.Resampling.NEAREST)
    canvas.alpha_composite(cross, (W // 2 - 20, p4_y + 22))

    # Actionbar / Item name glass pill
    tip_pill = render_nineslice("hud_tip_text_background", 210, 32)
    canvas.alpha_composite(tip_pill, (W // 2 - 105, p4_y + 72))
    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (W // 2, p4_y + 88), "Diamond Pickaxe", f_sm_b, anchor="mm")

    # Armor, Health (left) & Hunger (right) — 4x HD Neon Sci-Fi Segments
    hud_cx = W // 2
    bar_w = 9 * 52
    left_bar = hud_cx - bar_w // 2
    right_bar = hud_cx + bar_w // 2

    armor_empty = Image.open(UI_TEX / "armor_empty.png").convert("RGBA").resize((22, 22), Image.Resampling.LANCZOS)
    armor_full = Image.open(UI_TEX / "armor_full.png").convert("RGBA").resize((22, 22), Image.Resampling.LANCZOS)
    armor_half = Image.open(UI_TEX / "armor_half.png").convert("RGBA").resize((22, 22), Image.Resampling.LANCZOS)
    heart_bg = Image.open(UI_TEX / "heart_background.png").convert("RGBA").resize((22, 22), Image.Resampling.LANCZOS)
    heart_full = Image.open(UI_TEX / "heart_new.png").convert("RGBA").resize((22, 22), Image.Resampling.LANCZOS)
    heart_half = Image.open(UI_TEX / "heart_half.png").convert("RGBA").resize((22, 22), Image.Resampling.LANCZOS)
    hunger_bg = Image.open(UI_TEX / "hunger_background.png").convert("RGBA").resize((22, 22), Image.Resampling.LANCZOS)
    hunger_full = Image.open(UI_TEX / "hunger_full.png").convert("RGBA").resize((22, 22), Image.Resampling.LANCZOS)
    hunger_half = Image.open(UI_TEX / "hunger_half.png").convert("RGBA").resize((22, 22), Image.Resampling.LANCZOS)

    for i in range(10):
        # Left side: Armor (top) & Health (bottom)
        ax = left_bar + i * 20
        canvas.alpha_composite(armor_empty, (ax, p4_y + 104))
        if i < 7:
            canvas.alpha_composite(armor_full, (ax, p4_y + 104))
        elif i == 7:
            canvas.alpha_composite(armor_half, (ax, p4_y + 104))

        canvas.alpha_composite(heart_bg, (ax, p4_y + 128))
        if i < 8:
            canvas.alpha_composite(heart_full, (ax, p4_y + 128))
        elif i == 8:
            canvas.alpha_composite(heart_half, (ax, p4_y + 128))

        # Right side: Hunger (mirrored right-to-left)
        hx = right_bar - (i + 1) * 20
        canvas.alpha_composite(hunger_bg, (hx, p4_y + 128))
        if i < 7:
            canvas.alpha_composite(hunger_full, (hx, p4_y + 128))
        elif i == 7:
            canvas.alpha_composite(hunger_half, (hx, p4_y + 128))

    # Aurora Neon Tube XP Bar (real experiencebarempty + experiencebarfull + experiencenub)
    xp_empty = Image.open(UI_TEX / "experiencebarempty.png").convert("RGBA").resize((bar_w, 13), Image.Resampling.LANCZOS)
    xp_full = Image.open(UI_TEX / "experiencebarfull.png").convert("RGBA").resize((bar_w, 13), Image.Resampling.LANCZOS)
    xp_nub = Image.open(UI_TEX / "experiencenub.png").convert("RGBA").resize((bar_w, 13), Image.Resampling.LANCZOS)
    canvas.alpha_composite(xp_empty, (left_bar, p4_y + 155))
    xp_crop = xp_full.crop((0, 0, int(bar_w * 0.78), 13))
    canvas.alpha_composite(xp_crop, (left_bar, p4_y + 155))
    canvas.alpha_composite(xp_nub, (left_bar, p4_y + 155))
    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (hud_cx, p4_y + 142), "42", load_font(20, bold=True), fill=(196, 181, 253, 255), anchor="mm")

    # Hotbar (real 2x HD hotbar_0..8 + Aurora Corner-Glow selected_hotbar_slot)
    hy = p4_y + 174
    for i in range(9):
        slot_im = Image.open(UI_TEX / f"hotbar_{i}.png").convert("RGBA").resize((52, 56), Image.Resampling.LANCZOS)
        canvas.alpha_composite(slot_im, (left_bar + i * 52, hy))
    sel_im = Image.open(UI_TEX / "selected_hotbar_slot.png").convert("RGBA").resize((60, 60), Image.Resampling.LANCZOS)
    canvas.alpha_composite(sel_im, (left_bar + 2 * 52 - 4, hy - 2))

    # Right side HUD summary pill
    info_pill = render_nineslice("glass_card_dark", 350, 124, alpha_mult=0.78)
    canvas.alpha_composite(info_pill, (p4_x + p4_w - 372, p4_y + 82))
    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (p4_x + p4_w - 354, p4_y + 100), "Neon Sci-Fi HUD + Aurora", f_btn, fill=(192, 132, 252, 255))
    draw_text_shadow(d, (p4_x + p4_w - 354, p4_y + 126), "• Máu / Giáp / Đói: Neon Segments HD", f_sm)
    draw_text_shadow(d, (p4_x + p4_w - 354, p4_y + 148), "• XP Tube: Aurora Cyan → Tím Neon", f_sm)
    draw_text_shadow(d, (p4_x + p4_w - 354, p4_y + 170), "• Ô đồ: Corner-Glow Glass 4 góc sáng", f_sm)

    PREVIEW_OUT.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(PREVIEW_OUT, "PNG", optimize=True)
    print(f"Saved UI preview to {PREVIEW_OUT.relative_to(ROOT_DIR)} ({W}x{H})")


if __name__ == "__main__":
    main()
