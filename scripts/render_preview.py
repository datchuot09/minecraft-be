#!/usr/bin/env python3
"""
Render a crisp nearest-neighbor UI preview mockup using the ACTUAL generated
PixelRPG (Dark Fantasy / Medieval Gold) textures from pack/textures/ui/.
"""

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = Path(__file__).resolve().parent.parent
PACK_DIR = ROOT_DIR / "pack"
UI_TEX = PACK_DIR / "textures" / "ui"
PREVIEW_OUT = ROOT_DIR / "preview" / "pixelrpg_preview.png"


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def render_nineslice_pixel(tex_name: str, target_w: int, target_h: int, alpha_mult: float = 1.0, scale: int = 2) -> Image.Image:
    """Render a Bedrock 9-slice pixel-art texture with crisp NEAREST scaling."""
    img = Image.open(UI_TEX / f"{tex_name}.png").convert("RGBA")
    meta_path = UI_TEX / f"{tex_name}.json"
    if not meta_path.exists():
        out = img.resize((target_w, target_h), Image.Resampling.NEAREST)
    else:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        ns = meta["nineslice_size"]
        l = t = r = b = ns if isinstance(ns, int) else ns[0]
        if isinstance(ns, list):
            l, t, r, b = ns
        w, h = img.size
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
            crop = img.crop(box).resize(sz, Image.Resampling.NEAREST)
            out.paste(crop, pos)

    if alpha_mult < 1.0:
        r_ch, g_ch, b_ch, a_ch = out.split()
        a_ch = a_ch.point(lambda p: int(p * alpha_mult))
        out = Image.merge("RGBA", (r_ch, g_ch, b_ch, a_ch))
    return out


def make_dark_fantasy_bg(w: int, h: int) -> Image.Image:
    """Create a stylized 16-bit dark fantasy castle/mountain twilight backdrop."""
    # Render at 1/4 res then upscale with NEAREST for authentic crisp pixel scenery!
    sw, sh = w // 4, h // 4
    bg = Image.new("RGBA", (sw, sh), (18, 14, 26, 255))
    d = ImageDraw.Draw(bg)

    # Dusk-violet to warm torch-amber horizon bands
    bands = [
        (0.00, (18, 14, 30, 255)),
        (0.22, (28, 20, 46, 255)),
        (0.42, (46, 28, 56, 255)),
        (0.56, (72, 40, 58, 255)),
        (0.68, (96, 56, 52, 255)),
        (0.80, (32, 24, 34, 255)),
    ]
    for y in range(sh):
        t = y / max(1, sh - 1)
        col = bands[-1][1]
        for idx in range(len(bands) - 1):
            if bands[idx][0] <= t <= bands[idx + 1][0]:
                col = bands[idx][1]
                break
        d.line([(0, y), (sw, y)], fill=col)

    # Pixel moon & stars
    for sx, sy in [(28, 16), (62, 28), (112, 12), (168, 24), (218, 18), (288, 14), (332, 28), (195, 42), (82, 48)]:
        bg.putpixel((sx, sy), (245, 224, 155, 255))
    d.rectangle([296, 18, 314, 36], fill=(245, 225, 160, 255))
    d.rectangle([302, 20, 312, 30], fill=(230, 200, 125, 255))

    # Distant pixel mountain silhouettes + castle battlements
    for layer_idx, (base_y, amp, freq, col) in enumerate([
        (int(sh * 0.62), 26, 0.032, (26, 20, 36, 255)),
        (int(sh * 0.72), 18, 0.048, (22, 18, 30, 255)),
        (int(sh * 0.82), 10, 0.068, (18, 15, 24, 255)),
    ]):
        for x in range(0, sw, 4):
            ridge = int(amp * (0.5 + 0.5 * math.sin(x * freq + layer_idx * 2.1)))
            y0 = base_y - (ridge // 4) * 4
            d.rectangle([x, y0, x + 3, sh], fill=col)

    return bg.resize((w, h), Image.Resampling.NEAREST)


def draw_text_shadow(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, font, fill=(248, 240, 220, 255), anchor=None):
    x, y = xy
    draw.text((x + 2, y + 2), text, font=font, fill=(10, 8, 14, 235), anchor=anchor)
    draw.text((x, y), text, font=font, fill=fill, anchor=anchor)


def main() -> None:
    W, H = 1440, 900
    canvas = make_dark_fantasy_bg(W, H)

    f_title = load_font(26, bold=True)
    f_sub = load_font(14, bold=False)
    f_hdr = load_font(17, bold=True)
    f_btn = load_font(15, bold=True)
    f_sm = load_font(13, bold=False)
    f_sm_b = load_font(13, bold=True)

    GOLD = (245, 215, 110, 255)
    IVORY = (248, 240, 220, 255)
    PARCHMENT = (212, 196, 168, 255)
    EMERALD = (152, 245, 178, 255)

    # Top Header Banner
    header = render_nineslice_pixel("glass_card_dark", W - 64, 72)
    canvas.alpha_composite(header, (32, 24))
    pack_icon = Image.open(PACK_DIR / "pack_icon.png").convert("RGBA").resize((48, 48), Image.Resampling.NEAREST)
    canvas.alpha_composite(pack_icon, (48, 36))

    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (112, 34), "PixelRPG — Dark Fantasy & Medieval Gold UI/UX", f_title, fill=GOLD)
    draw_text_shadow(
        d,
        (112, 66),
        "16-bit Pixel Art Preview: Start Menu  •  Carved Stone Inventory  •  Riveted RPG Status Bars (Mobile & PC)",
        f_sub,
        fill=PARCHMENT,
    )

    # ==========================================================
    # PANEL 1 (LEFT): START SCREEN
    # ==========================================================
    p1_x, p1_y, p1_w, p1_h = 32, 116, 390, 504
    canvas.alpha_composite(render_nineslice_pixel("glass_card", p1_w, p1_h), (p1_x, p1_y))
    divider = Image.open(UI_TEX / "glass_accent_line.png").convert("RGBA").resize((p1_w - 64, 6), Image.Resampling.NEAREST)
    canvas.alpha_composite(divider, (p1_x + 32, p1_y + 104))

    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (p1_x + p1_w // 2, p1_y + 34), "START MENU", f_hdr, fill=GOLD, anchor="mm")
    draw_text_shadow(d, (p1_x + p1_w // 2, p1_y + 64), "MINECRAFT", load_font(28, bold=True), fill=IVORY, anchor="mm")
    draw_text_shadow(d, (p1_x + p1_w // 2, p1_y + 88), "Dark Fantasy Pixel RPG Edition", f_sm, fill=PARCHMENT, anchor="mm")

    buttons = [
        ("Play Realm (Hover)", "button_borderless_lighthover", GOLD),
        ("Settings", "button_borderless_light", IVORY),
        ("Marketplace", "button_borderless_light", IVORY),
        ("Armory (Pressed)", "button_borderless_lightpressed", (255, 245, 200, 255)),
        ("Quit Quest", "button_borderless_dark", PARCHMENT),
    ]
    by = p1_y + 124
    for label, tex, col in buttons:
        canvas.alpha_composite(render_nineslice_pixel(tex, p1_w - 64, 52), (p1_x + 32, by))
        d = ImageDraw.Draw(canvas)
        draw_text_shadow(d, (p1_x + p1_w // 2, by + 26), label, f_btn, fill=col, anchor="mm")
        by += 64

    canvas.alpha_composite(render_nineslice_pixel("glass_pill", 142, 32), (p1_x + p1_w - 164, p1_y + p1_h - 48))
    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (p1_x + p1_w - 93, p1_y + p1_h - 32), "PixelRPG v2.0", f_sm_b, fill=GOLD, anchor="mm")

    # ==========================================================
    # PANEL 2 (CENTER): CARVED STONE INVENTORY & CONTAINERS
    # ==========================================================
    p2_x, p2_y, p2_w, p2_h = 446, 116, 524, 504
    canvas.alpha_composite(render_nineslice_pixel("dialog_background_opaque", p2_w, p2_h), (p2_x, p2_y))

    tabs = [
        ("Inventory", "TabTopFront", GOLD),
        ("Crafting", "TabTopBack", PARCHMENT),
        ("Chest", "TabTopBack", PARCHMENT),
        ("Furnace", "TabTopBack", PARCHMENT),
    ]
    tx = p2_x + 22
    for tlabel, ttex, tcol in tabs:
        canvas.alpha_composite(render_nineslice_pixel(ttex, 114, 38), (tx, p2_y + 20))
        d = ImageDraw.Draw(canvas)
        draw_text_shadow(d, (tx + 57, p2_y + 39), tlabel, f_sm_b, fill=tcol, anchor="mm")
        tx += 122

    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (p2_x + 26, p2_y + 74), "Carved Stone Inventory", f_hdr, fill=GOLD)

    canvas.alpha_composite(render_nineslice_pixel("edit_box_indent_hover", p2_w - 52, 38), (p2_x + 26, p2_y + 102))
    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (p2_x + 42, p2_y + 121), "Tìm trang bị... (Stone Input)", f_sm, fill=PARCHMENT, anchor="lm")

    slot_sz = 48
    gap = 4
    grid_x = p2_x + 28
    grid_y = p2_y + 156
    for row in range(4):
        for col in range(9):
            sx = grid_x + col * (slot_sz + gap)
            sy = grid_y + row * (slot_sz + gap) + (12 if row == 3 else 0)
            tex = "cell_image_invert" if (row, col) == (1, 4) else "cell_image_red" if (row, col) == (0, 8) else "cell_image"
            canvas.alpha_composite(render_nineslice_pixel(tex, slot_sz, slot_sz), (sx, sy))
            if (row, col) == (1, 4):
                canvas.alpha_composite(render_nineslice_pixel("highlight_slot", slot_sz, slot_sz), (sx, sy))
            if (row, col) in [(0, 0), (0, 1), (0, 2), (1, 4), (3, 0), (3, 1), (3, 2), (3, 4)]:
                d = ImageDraw.Draw(canvas)
                item_colors = {
                    (0, 0): (206, 38, 62, 255),
                    (0, 1): (46, 186, 104, 255),
                    (0, 2): (245, 215, 110, 255),
                    (1, 4): (68, 158, 214, 255),
                    (3, 0): (146, 152, 168, 255),
                    (3, 1): (218, 136, 28, 255),
                    (3, 2): (168, 85, 247, 255),
                    (3, 4): (245, 215, 110, 255),
                }
                ic = item_colors[(row, col)]
                d.rectangle([sx + 12, sy + 12, sx + 36, sy + 36], fill=ic, outline=(13, 10, 16, 255), width=2)
                d.rectangle([sx + 15, sy + 15, sx + 22, sy + 20], fill=(255, 255, 255, 180))

    # Golden RPG Tooltip
    canvas.alpha_composite(render_nineslice_pixel("purpleBorder", 224, 62), (grid_x + 4 * 52 + 8, grid_y + 8))
    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (grid_x + 4 * 52 + 24, grid_y + 22), "Knight's Blade", f_sm_b, fill=GOLD)
    draw_text_shadow(d, (grid_x + 4 * 52 + 24, grid_y + 42), "+8 ATK • Medieval Gold", f_sm, fill=PARCHMENT)

    draw_text_shadow(d, (p2_x + 26, p2_y + 452), "Ô đá khắc cổ + viền vàng chọn ô (Classic & Pocket UI)", f_sm, fill=PARCHMENT)

    # ==========================================================
    # PANEL 3 (RIGHT): RPG CONTROLS & 3 SUBPACK PRESETS
    # ==========================================================
    p3_x, p3_y, p3_w, p3_h = 994, 116, 414, 504
    canvas.alpha_composite(render_nineslice_pixel("glass_card", p3_w, p3_h), (p3_x, p3_y))
    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (p3_x + 24, p3_y + 28), "RPG SETTINGS & CONTROLS", f_hdr, fill=GOLD)

    toggle_rows = [
        ("Show Coordinates Plaque", "toggle_on"),
        ("Medieval Gold Tooltips", "toggle_on_hover"),
        ("Hardcore Dungeon Mode", "toggle_off"),
    ]
    ty = p3_y + 68
    for tname, tfile in toggle_rows:
        draw_text_shadow(d, (p3_x + 24, ty + 14), tname, f_sub, fill=IVORY, anchor="lm")
        t_im = Image.open(UI_TEX / f"{tfile}.png").convert("RGBA").resize((56, 32), Image.Resampling.NEAREST)
        canvas.alpha_composite(t_im, (p3_x + p3_w - 84, ty - 2))
        ty += 48

    draw_text_shadow(d, (p3_x + 24, ty + 12), "Molten Gold Slider", f_sub, fill=IVORY)
    canvas.alpha_composite(render_nineslice_pixel("slider_background", p3_w - 56, 16), (p3_x + 24, ty + 42))
    canvas.alpha_composite(render_nineslice_pixel("slider_progress", int((p3_w - 56) * 0.72), 16), (p3_x + 24, ty + 42))
    canvas.alpha_composite(render_nineslice_pixel("slider_button_hover", 24, 32), (p3_x + 24 + int((p3_w - 56) * 0.72) - 12, ty + 34))

    draw_text_shadow(d, (p3_x + 24, ty + 90), "3 Chế Độ Hiển Thị (Subpacks):", f_hdr, fill=GOLD)
    presets = [
        ("Dark Fantasy Gold (Mặc định)", 0.96),
        ("Dungeon Translucent (Mờ nhẹ)", 0.80),
        ("Obsidian Deep (Tối sâu)", 1.00),
    ]
    py = ty + 124
    for pname, palpha in presets:
        canvas.alpha_composite(render_nineslice_pixel("glass_card_dark", p3_w - 48, 44, alpha_mult=palpha), (p3_x + 24, py))
        d = ImageDraw.Draw(canvas)
        draw_text_shadow(d, (p3_x + 40, py + 22), pname, f_sm_b, fill=IVORY, anchor="lm")
        draw_text_shadow(d, (p3_x + p3_w - 40, py + 22), f"{int(palpha*100)}%", f_sm_b, fill=GOLD, anchor="rm")
        py += 54

    # ==========================================================
    # PANEL 4 (BOTTOM): CLASSIC PIXEL RPG IN-GAME HUD
    # ==========================================================
    p4_x, p4_y, p4_w, p4_h = 32, 638, W - 64, 238
    canvas.alpha_composite(render_nineslice_pixel("glass_card_dark", p4_w, p4_h, alpha_mult=0.72), (p4_x, p4_y))
    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (p4_x + 22, p4_y + 18), "CLASSIC PIXEL RPG HUD", f_hdr, fill=GOLD)

    # Coordinates RPG Plaque
    canvas.alpha_composite(render_nineslice_pixel("glass_pill", 232, 34), (p4_x + 22, p4_y + 52))
    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (p4_x + 38, p4_y + 69), "POS: 128, 72, -456", f_sm_b, fill=GOLD, anchor="lm")

    # RPG Chat Log
    chat_msgs = [
        "[Guild] Đã vào Hầm Ngục Cổ Đại!",
        "[PixelRPG] Kích hoạt Dark Fantasy Gold",
    ]
    cy = p4_y + 100
    for msg in chat_msgs:
        canvas.alpha_composite(render_nineslice_pixel("glass_card", 400, 34, alpha_mult=0.84), (p4_x + 22, cy))
        d = ImageDraw.Draw(canvas)
        draw_text_shadow(d, (p4_x + 36, cy + 17), msg, f_sm, fill=IVORY, anchor="lm")
        cy += 40

    # Gold Reticle Crosshair
    cross = Image.open(UI_TEX / "cross_hair.png").convert("RGBA").resize((36, 36), Image.Resampling.NEAREST)
    canvas.alpha_composite(cross, (W // 2 - 18, p4_y + 20))

    # Item Name Plaque
    canvas.alpha_composite(render_nineslice_pixel("hud_tip_text_background", 216, 32), (W // 2 - 108, p4_y + 68))
    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (W // 2, p4_y + 84), "Excalibur (Iron Sword)", f_sm_b, fill=GOLD, anchor="mm")

    # Seamless Riveted Pixel RPG Status Bars (Armor, Health, Hunger/Stamina)
    hud_cx = W // 2
    bar_w = 9 * 52  # 468px
    left_bar = hud_cx - bar_w // 2
    right_bar = hud_cx + bar_w // 2

    seg_sz = 20  # 10 segments * 20px = 200px continuous riveted RPG bar!
    armor_empty = Image.open(UI_TEX / "armor_empty.png").convert("RGBA").resize((seg_sz, seg_sz), Image.Resampling.NEAREST)
    armor_full = Image.open(UI_TEX / "armor_full.png").convert("RGBA").resize((seg_sz, seg_sz), Image.Resampling.NEAREST)
    armor_half = Image.open(UI_TEX / "armor_half.png").convert("RGBA").resize((seg_sz, seg_sz), Image.Resampling.NEAREST)
    heart_bg = Image.open(UI_TEX / "heart_background.png").convert("RGBA").resize((seg_sz, seg_sz), Image.Resampling.NEAREST)
    heart_full = Image.open(UI_TEX / "heart_new.png").convert("RGBA").resize((seg_sz, seg_sz), Image.Resampling.NEAREST)
    heart_half = Image.open(UI_TEX / "heart_half.png").convert("RGBA").resize((seg_sz, seg_sz), Image.Resampling.NEAREST)
    hunger_bg = Image.open(UI_TEX / "hunger_background.png").convert("RGBA").resize((seg_sz, seg_sz), Image.Resampling.NEAREST)
    hunger_full = Image.open(UI_TEX / "hunger_full.png").convert("RGBA").resize((seg_sz, seg_sz), Image.Resampling.NEAREST)
    hunger_half = Image.open(UI_TEX / "hunger_half.png").convert("RGBA").resize((seg_sz, seg_sz), Image.Resampling.NEAREST)

    for i in range(10):
        ax = left_bar + i * seg_sz
        # Armor riveted bar (top-left)
        canvas.alpha_composite(armor_empty, (ax, p4_y + 104))
        if i < 7:
            canvas.alpha_composite(armor_full, (ax, p4_y + 104))
        elif i == 7:
            canvas.alpha_composite(armor_half, (ax, p4_y + 104))

        # Health riveted bar (bottom-left)
        canvas.alpha_composite(heart_bg, (ax, p4_y + 126))
        if i < 8:
            canvas.alpha_composite(heart_full, (ax, p4_y + 126))
        elif i == 8:
            canvas.alpha_composite(heart_half, (ax, p4_y + 126))

        # Hunger / Stamina riveted bar (bottom-right, fills right-to-left)
        hx = right_bar - (i + 1) * seg_sz
        canvas.alpha_composite(hunger_bg, (hx, p4_y + 126))
        if i < 7:
            canvas.alpha_composite(hunger_full, (hx, p4_y + 126))
        elif i == 7:
            canvas.alpha_composite(hunger_half, (hx, p4_y + 126))

    # Riveted Emerald-Gold XP Bar
    xp_empty = Image.open(UI_TEX / "experiencebarempty.png").convert("RGBA").resize((bar_w, 14), Image.Resampling.NEAREST)
    xp_full = Image.open(UI_TEX / "experiencebarfull.png").convert("RGBA").resize((bar_w, 14), Image.Resampling.NEAREST)
    xp_nub = Image.open(UI_TEX / "experiencenub.png").convert("RGBA").resize((bar_w, 14), Image.Resampling.NEAREST)
    canvas.alpha_composite(xp_empty, (left_bar, p4_y + 152))
    canvas.alpha_composite(xp_full.crop((0, 0, int(bar_w * 0.76), 14)), (left_bar, p4_y + 152))
    canvas.alpha_composite(xp_nub, (left_bar, p4_y + 152))
    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (hud_cx, p4_y + 138), "42", load_font(20, bold=True), fill=EMERALD, anchor="mm")

    # Carved Stone Hotbar + Golden Medieval Selected Frame
    hy = p4_y + 172
    for i in range(9):
        slot_im = Image.open(UI_TEX / f"hotbar_{i}.png").convert("RGBA").resize((52, 56), Image.Resampling.NEAREST)
        canvas.alpha_composite(slot_im, (left_bar + i * 52, hy))
    sel_im = Image.open(UI_TEX / "selected_hotbar_slot.png").convert("RGBA").resize((60, 60), Image.Resampling.NEAREST)
    canvas.alpha_composite(sel_im, (left_bar + 2 * 52 - 4, hy - 2))

    # Right side RPG summary card
    canvas.alpha_composite(render_nineslice_pixel("glass_card", 358, 128), (p4_x + p4_w - 380, p4_y + 82))
    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (p4_x + p4_w - 360, p4_y + 100), "Dark Fantasy Pixel RPG", f_btn, fill=GOLD)
    draw_text_shadow(d, (p4_x + p4_w - 360, p4_y + 126), "• Máu / Giáp / Đói: Thanh đinh tán", f_sm, fill=IVORY)
    draw_text_shadow(d, (p4_x + p4_w - 360, p4_y + 148), "• XP Ngọc Lục Bảo + Khung Vàng", f_sm, fill=IVORY)
    draw_text_shadow(d, (p4_x + p4_w - 360, p4_y + 170), "• Hotbar & Ô đồ Đá Khắc Cổ 16-bit", f_sm, fill=IVORY)

    PREVIEW_OUT.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(PREVIEW_OUT, "PNG", optimize=True)
    print(f"Saved Pixel RPG UI preview to {PREVIEW_OUT.relative_to(ROOT_DIR)} ({W}x{H})")


if __name__ == "__main__":
    main()
