#!/usr/bin/env python3
"""
Render an in-game MMORPG HUD + Inventory/Controls preview using the ACTUAL
generated Slate-Blue Steel & Burnished Gold textures from pack/textures/ui/,
arranged in the exact layout of the reference Fantasy RPG HUD.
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
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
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
        l, t, r, b = (ns, ns, ns, ns) if isinstance(ns, int) else ns
        w, h = img.size
        dl, dt, dr, db = min(l * scale, target_w // 2), min(t * scale, target_h // 2), min(r * scale, target_w // 2), min(b * scale, target_h // 2)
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
            out.paste(img.crop(box).resize(sz, Image.Resampling.NEAREST), pos)

    if alpha_mult < 1.0:
        r_ch, g_ch, b_ch, a_ch = out.split()
        a_ch = a_ch.point(lambda p: int(p * alpha_mult))
        out = Image.merge("RGBA", (r_ch, g_ch, b_ch, a_ch))
    return out


def make_minecraft_village_day_bg(w: int, h: int) -> Image.Image:
    """Create a bright, sunny Minecraft mountain village valley backdrop (like the reference!)."""
    sw, sh = w // 4, h // 4
    bg = Image.new("RGBA", (sw, sh), (112, 168, 224, 255))
    d = ImageDraw.Draw(bg)

    # Sunny sky gradient
    for y in range(int(sh * 0.62)):
        t = y / max(1, int(sh * 0.62))
        r = int(96 + 82 * t)
        g = int(152 + 64 * t)
        b = int(218 + 26 * t)
        d.line([(0, y), (sw, y)], fill=(r, g, b, 255))

    # Blocky white clouds
    for cx, cy, cw, ch in [(20, 14, 52, 8), (110, 22, 68, 9), (240, 12, 60, 8), (305, 28, 42, 7)]:
        d.rectangle([cx, cy, cx + cw, cy + ch], fill=(242, 248, 255, 210))

    # Distant stone/snow mountain peaks
    for x in range(0, sw, 4):
        h1 = int(52 * (0.4 + 0.6 * abs(math.sin(x * 0.022 + 0.5))))
        y0 = int(sh * 0.56) - (h1 // 4) * 4
        d.rectangle([x, y0, x + 3, int(sh * 0.68)], fill=(124, 134, 142, 255))
        if y0 < int(sh * 0.36):
            d.rectangle([x, y0, x + 3, y0 + 8], fill=(224, 234, 240, 255))

    # Rolling green hills & dirt path
    for y in range(int(sh * 0.62), sh):
        t = (y - int(sh * 0.62)) / max(1, sh - int(sh * 0.62))
        r = int(88 - 22 * t)
        g = int(132 - 26 * t)
        b = int(62 - 14 * t)
        d.line([(0, y), (sw, y)], fill=(r, g, b, 255))

    # Winding dirt village road leading to center
    for y in range(int(sh * 0.66), sh):
        t = (y - int(sh * 0.66)) / max(1, sh - int(sh * 0.66))
        cx = int(sw * 0.48 + math.sin(t * 2.5) * 14)
        half_w = int(6 + t * 26)
        d.line([(cx - half_w, y), (cx + half_w, y)], fill=(158, 128, 78, 255))

    # Stylized medieval village towers on left and right
    for tx, ty, tw, th in [(68, 92, 24, 52), (242, 84, 26, 62)]:
        d.rectangle([tx, ty, tx + tw, ty + th], fill=(134, 136, 140, 255))
        d.rectangle([tx - 4, ty - 14, tx + tw + 4, ty], fill=(116, 74, 42, 255))
        d.rectangle([tx + 2, ty - 24, tx + tw - 2, ty - 14], fill=(98, 60, 34, 255))
        d.rectangle([tx + tw // 2 - 2, ty + 14, tx + tw // 2 + 2, ty + 24], fill=(42, 46, 54, 255))

    # Pine trees on edges
    for px, py in [(24, 110), (316, 102), (338, 118)]:
        d.rectangle([px + 6, py + 24, px + 10, py + 44], fill=(82, 54, 34, 255))
        d.rectangle([px - 4, py + 12, px + 20, py + 26], fill=(44, 88, 42, 255))
        d.rectangle([px, py + 2, px + 16, py + 14], fill=(54, 104, 48, 255))

    return bg.resize((w, h), Image.Resampling.NEAREST)


def draw_text_shadow(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, font, fill=(242, 246, 252, 255), anchor=None):
    x, y = xy
    draw.text((x + 1, y + 1), text, font=font, fill=(10, 12, 18, 230), anchor=anchor)
    draw.text((x, y), text, font=font, fill=fill, anchor=anchor)


def main() -> None:
    W, H = 1440, 810  # 16:9 widescreen matching the reference screenshot!
    canvas = make_minecraft_village_day_bg(W, H)

    f_hdr = load_font(17, bold=True)
    f_sub = load_font(14, bold=True)
    f_body = load_font(13, bold=False)
    f_sm = load_font(12, bold=True)

    GOLD = (232, 206, 142, 255)
    WHITE = (242, 246, 252, 255)
    SOFT = (206, 214, 224, 255)
    LIME = (158, 238, 102, 255)

    # ==========================================================
    # 1. TOP-LEFT: LIVE 3D PAPER DOLL PORTRAIT FRAME (hud_player_renderer)
    # ==========================================================
    portrait_box = render_nineslice_pixel("rpg_portrait_frame", 92, 92)
    canvas.alpha_composite(portrait_box, (22, 22))
    # Place our Knight Crest inside portrait box to represent Bedrock Paper Doll
    icon = Image.open(PACK_DIR / "pack_icon.png").convert("RGBA").resize((72, 72), Image.Resampling.NEAREST)
    canvas.alpha_composite(icon, (32, 32))

    # Nameplate + LVL plaque next to portrait
    name_plaque = render_nineslice_pixel("glass_pill", 176, 30)
    canvas.alpha_composite(name_plaque, (122, 26))
    lvl_plaque = render_nineslice_pixel("glass_pill", 84, 26)
    canvas.alpha_composite(lvl_plaque, (26, 118))
    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (134, 41), "SPELLBLADE", f_sub, fill=GOLD, anchor="lm")
    draw_text_shadow(d, (68, 131), "LVL 42", f_sm, fill=GOLD, anchor="mm")

    # ==========================================================
    # 2. TOP-CENTER: SCOREBOARD QUEST TRACKER PANEL (scoreboard.json)
    # ==========================================================
    qw, qh = 370, 126
    qx = (W - qw) // 2
    canvas.alpha_composite(render_nineslice_pixel("glass_card", qw, qh), (qx, 24))
    accent = Image.open(UI_TEX / "glass_accent_line.png").convert("RGBA").resize((qw - 32, 10), Image.Resampling.NEAREST)
    canvas.alpha_composite(accent, (qx + 16, 18))

    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (qx + 22, 46), "!  QUEST: The Whispering Ruins", f_hdr, fill=GOLD, anchor="lm")
    draw_text_shadow(d, (qx + 26, 74), "• Search the forgotten catacombs (0/1)", f_body, fill=WHITE, anchor="lm")
    draw_text_shadow(d, (qx + 26, 96), "• Defeat Ancient Golem (0/1)", f_body, fill=WHITE, anchor="lm")
    draw_text_shadow(d, (qx + 26, 118), "• Return to Elder Alaric", f_body, fill=SOFT, anchor="lm")

    # ==========================================================
    # 3. RIGHT-MIDDLE: ACTIONBAR / TOAST BANNER (hud_tip_text_background)
    # ==========================================================
    toast_w, toast_h = 278, 40
    canvas.alpha_composite(render_nineslice_pixel("hud_tip_text_background", toast_w, toast_h), (W - toast_w - 22, 368))
    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (W - toast_w // 2 - 22, 388), "+250 EXP  |  Quest Updated", f_sub, fill=GOLD, anchor="mm")

    # ==========================================================
    # 4. CENTER-RIGHT COMPACT INVENTORY / BUTTONS PREVIEW CARD
    # ==========================================================
    mw, mh = 320, 210
    mx, my = W - mw - 22, 134
    canvas.alpha_composite(render_nineslice_pixel("dialog_background_opaque", mw, mh), (mx, my))
    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (mx + 18, my + 24), "Inventory & Menu Style", f_sub, fill=GOLD, anchor="lm")
    # 5x2 mini stone-steel slot sample
    for r in range(2):
        for c in range(5):
            sx = mx + 22 + c * 42
            sy = my + 46 + r * 42
            tex = "highlight_slot" if (r, c) == (0, 2) else "cell_image"
            canvas.alpha_composite(render_nineslice_pixel(tex, 38, 38), (sx, sy))
    # Sample RPG buttons + toggle
    canvas.alpha_composite(render_nineslice_pixel("button_borderless_lighthover", 132, 36), (mx + 22, my + 148))
    canvas.alpha_composite(render_nineslice_pixel("button_borderless_light", 132, 36), (mx + 164, my + 148))
    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (mx + 88, my + 166), "Equip (Hover)", f_sm, fill=GOLD, anchor="mm")
    draw_text_shadow(d, (mx + 230, my + 166), "Close", f_sm, fill=WHITE, anchor="mm")

    # ==========================================================
    # 5. BOTTOM-LEFT: SLATE-GOLD RPG CHAT BOX (hud_screen.json)
    # ==========================================================
    cw, ch = 382, 114
    cx, cy = 22, H - ch - 20
    canvas.alpha_composite(render_nineslice_pixel("glass_card", cw, ch, alpha_mult=0.88), (cx, cy))
    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (cx + 16, cy + 26), "[Party] [Mage_Alex]: mana low, pull carefully", f_body, fill=(140, 200, 255, 255), anchor="lm")
    draw_text_shadow(d, (cx + 16, cy + 52), "[Loot]: Obtained +1 [Corrupted Core] x1", f_body, fill=GOLD, anchor="lm")
    draw_text_shadow(d, (cx + 16, cy + 78), "[System]: Entering Whispering Valley", f_body, fill=LIME, anchor="lm")

    # ==========================================================
    # 6. BOTTOM-RIGHT: LOCATION / COORDINATES PLAQUE (player_position)
    # ==========================================================
    pw, ph = 256, 36
    canvas.alpha_composite(render_nineslice_pixel("glass_pill", pw, ph), (W - pw - 22, H - ph - 20))
    d = ImageDraw.Draw(canvas)
    draw_text_shadow(d, (W - pw // 2 - 22, H - ph // 2 - 20), "POS: 128, 72, -456  •  Day 142", f_sm, fill=WHITE, anchor="mm")

    # ==========================================================
    # 7. BOTTOM-CENTER: EXACT REFERENCE HUD (ARMOR + HEARTS + DRUMSTICKS + SEGMENTED XP + HOTBAR)
    # ==========================================================
    hud_cx = W // 2
    slot_w = 54
    bar_w = 9 * slot_w  # 486px
    left_bar = hud_cx - bar_w // 2
    right_bar = hud_cx + bar_w // 2

    # Crisp 9x9 -> 22x22 RPG Icons (Armor, Hearts, Roasted Drumsticks)
    ic_sz = 22
    armor_empty = Image.open(UI_TEX / "armor_empty.png").convert("RGBA").resize((ic_sz, ic_sz), Image.Resampling.NEAREST)
    armor_full = Image.open(UI_TEX / "armor_full.png").convert("RGBA").resize((ic_sz, ic_sz), Image.Resampling.NEAREST)
    heart_bg = Image.open(UI_TEX / "heart_background.png").convert("RGBA").resize((ic_sz, ic_sz), Image.Resampling.NEAREST)
    heart_full = Image.open(UI_TEX / "heart_new.png").convert("RGBA").resize((ic_sz, ic_sz), Image.Resampling.NEAREST)
    hunger_bg = Image.open(UI_TEX / "hunger_background.png").convert("RGBA").resize((ic_sz, ic_sz), Image.Resampling.NEAREST)
    hunger_full = Image.open(UI_TEX / "hunger_full.png").convert("RGBA").resize((ic_sz, ic_sz), Image.Resampling.NEAREST)

    armor_y = H - 146
    heart_y = H - 120
    for i in range(10):
        ax = left_bar + i * 22
        canvas.alpha_composite(armor_full if i < 6 else armor_empty, (ax, armor_y))
        canvas.alpha_composite(heart_bg, (ax, heart_y))
        canvas.alpha_composite(heart_full, (ax, heart_y))

        hx = right_bar - (i + 1) * 22
        canvas.alpha_composite(hunger_bg, (hx, heart_y))
        if i < 9:
            canvas.alpha_composite(hunger_full, (hx, heart_y))

    # Segmented Emerald-Lime XP Bar
    xp_y = H - 92
    xp_empty = Image.open(UI_TEX / "experiencebarempty.png").convert("RGBA").resize((bar_w, 13), Image.Resampling.NEAREST)
    xp_full = Image.open(UI_TEX / "experiencebarfull.png").convert("RGBA").resize((bar_w, 13), Image.Resampling.NEAREST)
    xp_nub = Image.open(UI_TEX / "experiencenub.png").convert("RGBA").resize((bar_w, 13), Image.Resampling.NEAREST)
    canvas.alpha_composite(xp_empty, (left_bar, xp_y))
    canvas.alpha_composite(xp_full.crop((0, 0, int(bar_w * 0.42), 13)), (left_bar, xp_y))
    canvas.alpha_composite(xp_nub, (left_bar, xp_y))

    # Sculpted Stone-Steel Hotbar + Bright Silver-Gold Selected Frame
    hy = H - 74
    for i in range(9):
        slot_im = Image.open(UI_TEX / f"hotbar_{i}.png").convert("RGBA").resize((slot_w, 58), Image.Resampling.NEAREST)
        canvas.alpha_composite(slot_im, (left_bar + i * slot_w, hy))
    sel_im = Image.open(UI_TEX / "selected_hotbar_slot.png").convert("RGBA").resize((62, 62), Image.Resampling.NEAREST)
    canvas.alpha_composite(sel_im, (left_bar - 4, hy - 2))

    # Crosshair in center of screen
    cross = Image.open(UI_TEX / "cross_hair.png").convert("RGBA").resize((32, 32), Image.Resampling.NEAREST)
    canvas.alpha_composite(cross, (W // 2 - 16, H // 2 - 16))

    PREVIEW_OUT.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(PREVIEW_OUT, "PNG", optimize=True)
    print(f"Saved MMORPG Pixel RPG preview to {PREVIEW_OUT.relative_to(ROOT_DIR)} ({W}x{H})")


if __name__ == "__main__":
    main()
