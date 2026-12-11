#!/usr/bin/env python3
"""
Procedural Pixel RPG (Dark Fantasy / Medieval Gold) UI Asset Generator
for Minecraft Bedrock Edition.

Generates crisp nearest-neighbor pixel art textures (zero blur):
- Ornate dark stone/wood panels with Medieval Gold borders & corner rivets
- Beveled RPG buttons, book tabs, gem toggles, gold sliders, scrollbars, edit boxes
- Carved dungeon stone Inventory/Chest slots & golden corner-bracket highlights
- Seamless riveted-metal Pixel RPG Status Bars (Health, Armor, Hunger/Stamina)
- Riveted Emerald-Gold XP bar, Carved Stone Hotbar, Golden Selected Frame, and pack_icon.png
"""

import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT_DIR = Path(__file__).resolve().parent.parent
PACK_DIR = ROOT_DIR / "pack"
UI_TEX_DIR = PACK_DIR / "textures" / "ui"


# Dark Fantasy / Medieval Gold Pixel Palette (RGBA)
OUTLINE_DARK = (13, 10, 16, 255)        # #0D0A10 Deepest ink outline
STONE_BG = (28, 24, 34, 246)            # #1C1822 Dark dungeon stone
STONE_BG_ALT = (34, 29, 42, 246)        # #221D2A Subtle stone grain
STONE_DARK = (18, 15, 23, 250)          # #120F17 Recessed stone / slot interior
STONE_MID = (48, 41, 58, 255)           # #30293A Stone bevel highlight
STONE_LIGHT = (68, 59, 82, 255)         # #443B52 Bright stone edge

WOOD_BG = (42, 30, 26, 250)             # #2A1E1A Dark oak button base
WOOD_HIGHLIGHT = (72, 52, 42, 255)      # #48342A Oak top bevel
WOOD_SHADOW = (26, 18, 16, 255)         # #1A1210 Oak bottom bevel

GOLD_BRIGHT = (245, 215, 110, 255)      # #F5D76E Gleaming gold highlight
GOLD_MID = (204, 154, 58, 255)          # #CC9A3A Medieval gold main
GOLD_DARK = (126, 86, 26, 255)          # #7E561A Antique bronze shadow
GOLD_DEEP = (74, 48, 16, 255)           # #4A3010 Pressed bronze fill

IRON_LIGHT = (146, 152, 168, 255)       # #9298A8 Riveted steel highlight
IRON_MID = (92, 96, 112, 255)           # #5C6070 Steel rail
IRON_DARK = (46, 48, 58, 255)           # #2E303A Steel shadow

CRIMSON_BRIGHT = (255, 112, 128, 255)   # Health bar top specular
CRIMSON_MAIN = (206, 38, 62, 255)       # Health bar ruby fill
CRIMSON_DARK = (128, 18, 36, 255)       # Health bar bottom shade

AZURE_BRIGHT = (182, 232, 255, 255)     # Armor bar specular
AZURE_MAIN = (68, 158, 214, 255)        # Armor bar knight steel-blue
AZURE_DARK = (36, 92, 138, 255)         # Armor bar shade

AMBER_BRIGHT = (255, 224, 128, 255)     # Hunger/Stamina specular
AMBER_MAIN = (218, 136, 28, 255)        # Hunger/Stamina amber fill
AMBER_DARK = (138, 76, 14, 255)         # Hunger/Stamina shade

EMERALD_BRIGHT = (152, 245, 178, 255)   # XP bar specular
EMERALD_MAIN = (46, 186, 104, 255)      # XP bar emerald fill
EMERALD_DARK = (22, 108, 62, 255)       # XP bar shade


def ensure_dirs() -> None:
    UI_TEX_DIR.mkdir(parents=True, exist_ok=True)


def save_tex(img: Image.Image, name: str, nineslice=None) -> None:
    png_path = UI_TEX_DIR / f"{name}.png"
    img.save(png_path, "PNG")
    if nineslice is not None:
        meta = {
            "nineslice_size": nineslice,
            "base_size": [img.width, img.height],
        }
        (UI_TEX_DIR / f"{name}.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")


def draw_rpg_panel(
    size: tuple[int, int],
    bg: tuple[int, int, int, int],
    bg_alt: tuple[int, int, int, int],
    border_outer: tuple[int, int, int, int],
    border_main: tuple[int, int, int, int],
    border_hi: tuple[int, int, int, int],
    border_lo: tuple[int, int, int, int],
    rivets: bool = True,
    alpha_bg: int | None = None,
) -> Image.Image:
    """Draw a crisp 16-bit Pixel RPG panel with 3D beveled gold/iron frame & corner rivets."""
    w, h = size
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fill = (bg[0], bg[1], bg[2], alpha_bg if alpha_bg is not None else bg[3])
    fill_alt = (bg_alt[0], bg_alt[1], bg_alt[2], alpha_bg if alpha_bg is not None else bg_alt[3])

    # Interior subtle pixel stone/wood grain
    for y in range(2, h - 2):
        for x in range(2, w - 2):
            use_alt = ((x * 7 + y * 13) % 11 == 0) or ((x + y) % 9 == 0)
            img.putpixel((x, y), fill_alt if use_alt else fill)

    # Outer 1px notched pixel outline (cut 1px at corners for classic pixel silhouette)
    for x in range(1, w - 1):
        img.putpixel((x, 0), border_outer)
        img.putpixel((x, h - 1), border_outer)
    for y in range(1, h - 1):
        img.putpixel((0, y), border_outer)
        img.putpixel((w - 1, y), border_outer)

    # Ornate metallic/gold 2px inner frame (top/left highlighted, bottom/right shaded)
    for x in range(1, w - 1):
        img.putpixel((x, 1), border_hi)
        img.putpixel((x, 2), border_main)
        img.putpixel((x, h - 2), border_lo)
        img.putpixel((x, h - 3), border_main)
    for y in range(1, h - 1):
        img.putpixel((1, y), border_hi)
        img.putpixel((2, y), border_main)
        img.putpixel((w - 2, y), border_lo)
        img.putpixel((w - 3, y), border_main)

    # Inner dark recess line (3px inset) for crisp 3D depth
    for x in range(3, w - 3):
        img.putpixel((x, 3), border_outer)
        img.putpixel((x, h - 4), STONE_MID)
    for y in range(3, h - 3):
        img.putpixel((3, y), border_outer)
        img.putpixel((w - 4, y), STONE_MID)

    # 4 corner pixel gold rivets
    if rivets and w >= 16 and h >= 16:
        for rx, ry in [(2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3)]:
            img.putpixel((rx, ry), GOLD_BRIGHT)
        for rx, ry in [(4, 4), (w - 5, 4), (4, h - 5), (w - 5, h - 5)]:
            img.putpixel((rx, ry), GOLD_MID)

    return img


def draw_rpg_button(
    size: tuple[int, int],
    fill: tuple[int, int, int, int],
    hi: tuple[int, int, int, int],
    lo: tuple[int, int, int, int],
    rim: tuple[int, int, int, int],
    rivet_col: tuple[int, int, int, int] | None = None,
    pressed: bool = False,
) -> Image.Image:
    """Draw a crisp 16-bit Pixel RPG beveled button."""
    w, h = size
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Base fill with subtle horizontal wood/stone texture
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            c = fill
            if (x * 5 + y * 11) % 13 == 0:
                c = (max(0, fill[0] - 6), max(0, fill[1] - 5), max(0, fill[2] - 5), fill[3])
            img.putpixel((x, y), c)

    # Outer notched pixel ink outline
    for x in range(1, w - 1):
        img.putpixel((x, 0), OUTLINE_DARK)
        img.putpixel((x, h - 1), OUTLINE_DARK)
    for y in range(1, h - 1):
        img.putpixel((0, y), OUTLINE_DARK)
        img.putpixel((w - 1, y), OUTLINE_DARK)

    # 1px metallic/gold rim
    for x in range(1, w - 1):
        img.putpixel((x, 1), rim)
        img.putpixel((x, h - 2), rim)
    for y in range(1, h - 1):
        img.putpixel((1, y), rim)
        img.putpixel((w - 2, y), rim)

    # Inner 3D bevel (inverted when pressed)
    top_col = lo if pressed else hi
    bot_col = hi if pressed else lo
    for x in range(2, w - 2):
        img.putpixel((x, 2), top_col)
        img.putpixel((x, h - 3), bot_col)
    for y in range(2, h - 2):
        img.putpixel((2, y), top_col)
        img.putpixel((w - 3, y), bot_col)

    # Corner studs
    if rivet_col is not None and w >= 12 and h >= 12:
        for rx, ry in [(3, 3), (w - 4, 3), (3, h - 4), (w - 4, h - 4)]:
            img.putpixel((rx, ry), rivet_col)

    return img


def generate_panels_and_dialogs() -> None:
    """Generate Dark Fantasy Medieval Gold panels, dialogs, banners, and tooltips."""
    dialog = draw_rpg_panel(
        size=(32, 32),
        bg=STONE_BG,
        bg_alt=STONE_BG_ALT,
        border_outer=OUTLINE_DARK,
        border_main=GOLD_MID,
        border_hi=GOLD_BRIGHT,
        border_lo=GOLD_DARK,
        rivets=True,
    )
    save_tex(dialog, "dialog_background_opaque", nineslice=6)

    for idx in range(1, 5):
        hollow = draw_rpg_panel(
            size=(32, 32),
            bg=STONE_BG,
            bg_alt=STONE_BG_ALT,
            border_outer=OUTLINE_DARK,
            border_main=IRON_MID,
            border_hi=IRON_LIGHT,
            border_lo=IRON_DARK,
            rivets=True,
            alpha_bg=220,
        )
        save_tex(hollow, f"dialog_background_hollow_{idx}", nineslice=6)

    # Custom RPG reusable panels (also keeping glass_* filenames for backward compat in UI)
    rpg_card = draw_rpg_panel(
        size=(32, 32),
        bg=STONE_BG,
        bg_alt=STONE_BG_ALT,
        border_outer=OUTLINE_DARK,
        border_main=GOLD_MID,
        border_hi=GOLD_BRIGHT,
        border_lo=GOLD_DARK,
        rivets=True,
        alpha_bg=238,
    )
    save_tex(rpg_card, "glass_card", nineslice=6)

    rpg_card_dark = draw_rpg_panel(
        size=(32, 32),
        bg=STONE_DARK,
        bg_alt=(24, 20, 31, 248),
        border_outer=OUTLINE_DARK,
        border_main=GOLD_DARK,
        border_hi=GOLD_MID,
        border_lo=GOLD_DEEP,
        rivets=True,
        alpha_bg=244,
    )
    save_tex(rpg_card_dark, "glass_card_dark", nineslice=6)

    # Compact RPG badge / coordinates plaque
    rpg_plaque = draw_rpg_button(
        size=(24, 16),
        fill=(22, 18, 28, 228),
        hi=STONE_MID,
        lo=STONE_DARK,
        rim=GOLD_MID,
        rivet_col=GOLD_BRIGHT,
    )
    save_tex(rpg_plaque, "glass_pill", nineslice=5)
    save_tex(rpg_plaque, "hud_tip_text_background", nineslice=5)

    # Ornate golden RPG divider line (32x3)
    accent = Image.new("RGBA", (32, 3), (0, 0, 0, 0))
    for x in range(32):
        if x in (0, 31):
            accent.putpixel((x, 1), GOLD_DARK)
        elif x in (1, 30):
            accent.putpixel((x, 1), GOLD_MID)
        elif x in (15, 16):
            accent.putpixel((x, 0), GOLD_BRIGHT)
            accent.putpixel((x, 1), (255, 245, 200, 255))
            accent.putpixel((x, 2), GOLD_MID)
        else:
            accent.putpixel((x, 0), GOLD_DARK)
            accent.putpixel((x, 1), GOLD_BRIGHT if x % 4 == 0 else GOLD_MID)
            accent.putpixel((x, 2), OUTLINE_DARK)
    save_tex(accent, "glass_accent_line")

    # RPG Item Tooltip (classic dark obsidian + double gold trim)
    tooltip = draw_rpg_panel(
        size=(24, 24),
        bg=(16, 12, 22, 244),
        bg_alt=(22, 17, 30, 244),
        border_outer=OUTLINE_DARK,
        border_main=GOLD_MID,
        border_hi=GOLD_BRIGHT,
        border_lo=GOLD_DARK,
        rivets=True,
    )
    save_tex(tooltip, "purpleBorder", nineslice=6)


def generate_buttons_and_controls() -> None:
    """Generate Dark Fantasy RPG buttons, tabs, gem toggles, sliders, scrollbars, and inputs."""
    btn_default = draw_rpg_button(
        size=(24, 24),
        fill=WOOD_BG,
        hi=WOOD_HIGHLIGHT,
        lo=WOOD_SHADOW,
        rim=GOLD_DARK,
        rivet_col=GOLD_MID,
    )
    btn_hover = draw_rpg_button(
        size=(24, 24),
        fill=(62, 44, 30, 252),
        hi=(112, 82, 44, 255),
        lo=(38, 25, 16, 255),
        rim=GOLD_BRIGHT,
        rivet_col=(255, 245, 200, 255),
    )
    btn_pressed = draw_rpg_button(
        size=(24, 24),
        fill=GOLD_DEEP,
        hi=GOLD_MID,
        lo=(32, 20, 10, 255),
        rim=GOLD_MID,
        rivet_col=GOLD_BRIGHT,
        pressed=True,
    )
    btn_locked = draw_rpg_button(
        size=(24, 24),
        fill=(28, 26, 32, 200),
        hi=(40, 38, 46, 200),
        lo=(18, 16, 20, 200),
        rim=IRON_DARK,
    )

    for name in ["button_borderless_light", "normal_button_default"]:
        save_tex(btn_default, name, nineslice=5)
    for name in ["button_borderless_lighthover", "normal_button_hover"]:
        save_tex(btn_hover, name, nineslice=5)
    for name in [
        "button_borderless_lightpressed",
        "button_borderless_lightpressednohover",
        "normal_button_pressed",
    ]:
        save_tex(btn_pressed, name, nineslice=5)
    save_tex(btn_locked, "normal_button_locked", nineslice=5)

    # Dark Iron Buttons
    btn_dark = draw_rpg_button(
        size=(24, 24),
        fill=(26, 23, 33, 245),
        hi=STONE_MID,
        lo=STONE_DARK,
        rim=IRON_MID,
        rivet_col=IRON_LIGHT,
    )
    btn_dark_hover = draw_rpg_button(
        size=(24, 24),
        fill=(44, 36, 52, 252),
        hi=STONE_LIGHT,
        lo=STONE_DARK,
        rim=GOLD_BRIGHT,
        rivet_col=GOLD_BRIGHT,
    )
    btn_dark_pressed = draw_rpg_button(
        size=(24, 24),
        fill=(18, 15, 24, 255),
        hi=STONE_MID,
        lo=OUTLINE_DARK,
        rim=GOLD_MID,
        pressed=True,
    )
    save_tex(btn_dark, "button_borderless_dark", nineslice=5)
    save_tex(btn_dark_hover, "button_borderless_darkhover", nineslice=5)
    save_tex(btn_dark_pressed, "button_borderless_darkpressed", nineslice=5)
    save_tex(btn_dark_pressed, "button_borderless_darkpressednohover", nineslice=5)

    # Golden Pixel Focus Border
    focus = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    fd = ImageDraw.Draw(focus)
    fd.rectangle([0, 0, 23, 23], outline=GOLD_BRIGHT, width=2)
    save_tex(focus, "focus_border_white", nineslice=4)

    # Recessed Dungeon Stone Edit Boxes
    edit_default = draw_rpg_button(
        size=(24, 24),
        fill=(14, 11, 18, 245),
        hi=STONE_MID,
        lo=OUTLINE_DARK,
        rim=IRON_DARK,
        pressed=True,
    )
    edit_hover = draw_rpg_button(
        size=(24, 24),
        fill=(18, 14, 24, 250),
        hi=GOLD_DARK,
        lo=OUTLINE_DARK,
        rim=GOLD_BRIGHT,
        pressed=True,
    )
    save_tex(edit_default, "edit_box_indent", nineslice=5)
    save_tex(edit_hover, "edit_box_indent_hover", nineslice=5)

    # Medieval Book Tabs
    tab_back = draw_rpg_button(
        size=(24, 24),
        fill=(24, 20, 30, 225),
        hi=STONE_MID,
        lo=STONE_DARK,
        rim=IRON_DARK,
    )
    tab_front = draw_rpg_button(
        size=(24, 24),
        fill=(56, 38, 26, 255),
        hi=GOLD_MID,
        lo=WOOD_SHADOW,
        rim=GOLD_BRIGHT,
        rivet_col=GOLD_BRIGHT,
    )
    for name in ["TabTopBack", "TabTopBackLeftMost", "TabTopBackRightMost", "TabLeftBack"]:
        save_tex(tab_back, name, nineslice=5)
    for name in ["TabTopFront", "TabTopFrontLeftMost", "TabTopFrontRightMost", "TabLeftFront"]:
        save_tex(tab_front, name, nineslice=5)

    # Scrollbars (carved stone channel + gold-trimmed slider thumb)
    scroll_track = draw_rpg_button(
        size=(12, 12),
        fill=(14, 11, 18, 220),
        hi=STONE_MID,
        lo=OUTLINE_DARK,
        rim=IRON_DARK,
        pressed=True,
    )
    scroll_box = draw_rpg_button(
        size=(12, 12),
        fill=GOLD_DARK,
        hi=GOLD_BRIGHT,
        lo=GOLD_DEEP,
        rim=GOLD_MID,
    )
    save_tex(scroll_track, "scroll_track", nineslice=4)
    save_tex(scroll_box, "scroll_box", nineslice=4)

    # Pixel RPG Gem/Lever Toggles (28x16 crisp pixel art)
    def make_rpg_toggle(on: bool, hover: bool) -> Image.Image:
        img = Image.new("RGBA", (28, 16), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        rim = GOLD_BRIGHT if hover else (GOLD_MID if on else IRON_MID)
        track = (26, 56, 38, 255) if on else (34, 22, 28, 255)
        d.rectangle([1, 2, 26, 13], fill=track, outline=OUTLINE_DARK)
        d.rectangle([2, 3, 25, 12], outline=rim)
        # Pixel gem knob
        kx = 15 if on else 3
        gem_main = EMERALD_MAIN if on else CRIMSON_MAIN
        gem_hi = EMERALD_BRIGHT if on else CRIMSON_BRIGHT
        gem_lo = EMERALD_DARK if on else CRIMSON_DARK
        d.rectangle([kx, 1, kx + 9, 14], fill=GOLD_MID, outline=OUTLINE_DARK)
        d.rectangle([kx + 1, 2, kx + 8, 13], fill=gem_main, outline=GOLD_BRIGHT)
        d.rectangle([kx + 2, 3, kx + 5, 5], fill=gem_hi)
        d.line([(kx + 2, 12), (kx + 7, 12)], fill=gem_lo)
        return img

    save_tex(make_rpg_toggle(True, False), "toggle_on")
    save_tex(make_rpg_toggle(True, True), "toggle_on_hover")
    save_tex(make_rpg_toggle(False, False), "toggle_off")
    save_tex(make_rpg_toggle(False, True), "toggle_off_hover")

    # Pixel RPG Sliders (carved groove + molten gold bar + square riveted gold knob)
    slider_bg = Image.new("RGBA", (16, 8), (0, 0, 0, 0))
    sd = ImageDraw.Draw(slider_bg)
    sd.rectangle([0, 1, 15, 6], fill=STONE_DARK, outline=OUTLINE_DARK)
    sd.line([(1, 2), (14, 2)], fill=IRON_DARK)
    sd.line([(1, 5), (14, 5)], fill=STONE_MID)

    slider_prog = Image.new("RGBA", (16, 8), (0, 0, 0, 0))
    pd = ImageDraw.Draw(slider_prog)
    pd.rectangle([0, 1, 15, 6], fill=GOLD_MID, outline=OUTLINE_DARK)
    pd.line([(1, 2), (14, 2)], fill=GOLD_BRIGHT)
    pd.line([(1, 5), (14, 5)], fill=GOLD_DARK)

    slider_knob = draw_rpg_button(
        size=(12, 16),
        fill=GOLD_MID,
        hi=GOLD_BRIGHT,
        lo=GOLD_DARK,
        rim=OUTLINE_DARK,
        rivet_col=(255, 248, 210, 255),
    )
    slider_knob_hover = draw_rpg_button(
        size=(12, 16),
        fill=GOLD_BRIGHT,
        hi=(255, 250, 220, 255),
        lo=GOLD_MID,
        rim=OUTLINE_DARK,
        rivet_col=EMERALD_BRIGHT,
    )
    save_tex(slider_bg, "slider_background", nineslice=3)
    save_tex(slider_prog, "slider_progress", nineslice=3)
    save_tex(slider_knob, "slider_button_default", nineslice=3)
    save_tex(slider_knob_hover, "slider_button_hover", nineslice=3)
    save_tex(slider_knob_hover, "slider_button_pressed", nineslice=3)


def draw_carved_stone_slot(
    size: int = 18,
    fill: tuple[int, int, int, int] = STONE_DARK,
    border_hi: tuple[int, int, int, int] = STONE_MID,
    border_lo: tuple[int, int, int, int] = OUTLINE_DARK,
    gold_corners: bool = False,
    gold_frame: bool = False,
) -> Image.Image:
    """Draw a crisp 18x18 pixel-art carved dungeon stone slot."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    for y in range(1, size - 1):
        for x in range(1, size - 1):
            c = fill
            if (x * 5 + y * 9) % 17 == 0:
                c = (min(255, fill[0] + 6), min(255, fill[1] + 5), min(255, fill[2] + 8), fill[3])
            img.putpixel((x, y), c)

    # Outer dark stone seam
    for i in range(size):
        img.putpixel((i, 0), OUTLINE_DARK)
        img.putpixel((i, size - 1), OUTLINE_DARK)
        img.putpixel((0, i), OUTLINE_DARK)
        img.putpixel((size - 1, i), OUTLINE_DARK)

    # Recessed inner bevel (dark top/left, light bottom/right)
    for i in range(1, size - 1):
        img.putpixel((i, 1), GOLD_BRIGHT if gold_frame else border_lo)
        img.putpixel((1, i), GOLD_BRIGHT if gold_frame else border_lo)
        img.putpixel((i, size - 2), GOLD_MID if gold_frame else border_hi)
        img.putpixel((size - 2, i), GOLD_MID if gold_frame else border_hi)

    if gold_corners or gold_frame:
        c_col = GOLD_BRIGHT if gold_frame else GOLD_DARK
        # Crisp 2px pixel corner studs
        for cx, cy in [(1, 1), (size - 2, 1), (1, size - 2), (size - 2, size - 2)]:
            img.putpixel((cx, cy), GOLD_BRIGHT if gold_frame else GOLD_MID)
        for cx, cy in [(2, 1), (1, 2), (size - 3, 1), (size - 2, 2), (1, size - 3), (2, size - 2), (size - 3, size - 2), (size - 2, size - 3)]:
            img.putpixel((cx, cy), c_col)

    return img


def generate_container_slots() -> None:
    """Generate carved dungeon stone Inventory/Chest/Crafting/Furnace slots."""
    slot_normal = draw_carved_stone_slot(gold_corners=True)
    slot_invert = draw_carved_stone_slot(
        fill=(62, 46, 24, 195),
        gold_frame=True,
    )
    slot_lock = draw_carved_stone_slot(
        fill=(14, 12, 18, 130),
        border_hi=(34, 30, 42, 180),
        border_lo=OUTLINE_DARK,
    )
    slot_red = draw_carved_stone_slot(
        fill=(84, 20, 28, 215),
        border_hi=CRIMSON_BRIGHT,
        border_lo=CRIMSON_DARK,
    )
    slot_highlight = draw_carved_stone_slot(
        fill=(204, 154, 58, 72),
        gold_frame=True,
    )

    for name in ["cell_image", "cell_image_normal", "item_cell"]:
        save_tex(slot_normal, name, nineslice=3)
    save_tex(slot_invert, "cell_image_invert", nineslice=3)
    save_tex(slot_lock, "cell_image_lock", nineslice=3)
    save_tex(slot_red, "cell_image_red", nineslice=3)
    save_tex(slot_highlight, "highlight_slot", nineslice=3)


def draw_rpg_status_bar_segment(
    mode: str,
    fill_hi: tuple[int, int, int, int],
    fill_main: tuple[int, int, int, int],
    fill_lo: tuple[int, int, int, int],
    rail_hi: tuple[int, int, int, int] = IRON_LIGHT,
    rail_mid: tuple[int, int, int, int] = IRON_MID,
    rail_lo: tuple[int, int, int, int] = IRON_DARK,
    fill_from_right: bool = False,
) -> Image.Image:
    """
    Draw a crisp 18x18 (2x pixel art -> renders into 9x9 logical HUD icon)
    riveted-metal Pixel RPG status bar segment.
    When Minecraft places 10 of these side-by-side, they link seamlessly into a
    classic riveted Pixel RPG Health / Armor / Stamina(Hunger) Bar!
    """
    w, h = 18, 18
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Bar spans y=3..14 vertically (12px tall in 18px canvas)
    if mode == "bg":
        # Outer dark ink top/bottom edges
        d.line([(0, 3), (w - 1, 3)], fill=OUTLINE_DARK)
        d.line([(0, 14), (w - 1, 14)], fill=OUTLINE_DARK)
        # Riveted metal rails
        d.line([(0, 4), (w - 1, 4)], fill=rail_hi)
        d.line([(0, 5), (w - 1, 5)], fill=rail_mid)
        d.line([(0, 12), (w - 1, 12)], fill=rail_lo)
        d.line([(0, 13), (w - 1, 13)], fill=rail_mid)
        # Dark recessed interior trough
        d.rectangle([0, 6, w - 1, 11], fill=(14, 11, 18, 225))
        d.line([(0, 6), (w - 1, 6)], fill=(8, 6, 12, 235))
        # Subtle pixel segment divider + metal rivets at x=0 and x=17
        d.line([(0, 5), (0, 12)], fill=OUTLINE_DARK)
        img.putpixel((1, 4), GOLD_BRIGHT)
        img.putpixel((1, 13), GOLD_DARK)
        img.putpixel((w - 2, 4), GOLD_MID)
        return img

    # Filled bar interior (y=6..11) — crisp pixel shading
    x0, x1 = (1, w - 1)
    if mode == "half":
        if fill_from_right:
            x0, x1 = (w // 2, w - 1)
        else:
            x0, x1 = (1, w // 2)

    d.line([(x0, 6), (x1, 6)], fill=fill_hi)
    d.rectangle([x0, 7, x1, 9], fill=fill_main)
    d.line([(x0, 10), (x1, 10)], fill=fill_lo)
    d.line([(x0, 11), (x1, 11)], fill=fill_lo)
    # Crisp pixel shine highlight dot
    for sx in range(x0 + 1, x1, 5):
        img.putpixel((sx, 7), fill_hi)
    return img


def generate_hud_assets() -> None:
    """Generate Carved Stone Hotbar, Golden Selected Slot, Emerald XP Bar, Riveted RPG Status Bars, and Crosshair."""
    # Carved Dungeon Stone Hotbar (20x22 exact vanilla pixel size)
    for i in range(9):
        slot = Image.new("RGBA", (20, 22), (0, 0, 0, 0))
        d = ImageDraw.Draw(slot)
        # Outer dark ink top/bottom
        d.line([(0, 0), (19, 0)], fill=OUTLINE_DARK)
        d.line([(0, 21), (19, 21)], fill=OUTLINE_DARK)
        # Ornate Medieval Gold top/bottom trim rails
        d.line([(0, 1), (19, 1)], fill=GOLD_MID)
        d.line([(0, 2), (19, 2)], fill=GOLD_DARK)
        d.line([(0, 19), (19, 19)], fill=GOLD_DARK)
        d.line([(0, 20), (19, 20)], fill=GOLD_DEEP)
        # Recessed carved stone slot interior
        d.rectangle([0, 3, 19, 18], fill=STONE_DARK)
        d.line([(0, 3), (19, 3)], fill=OUTLINE_DARK)
        d.line([(0, 18), (19, 18)], fill=STONE_MID)
        # Subtle stone texture pixels
        for sy in range(5, 17):
            for sx in range(2, 18):
                if (sx * 7 + sy * 13 + i * 3) % 19 == 0:
                    slot.putpixel((sx, sy), (28, 24, 36, 245))
        # Carved pillar divider + gold stud between slots
        if i > 0:
            d.line([(0, 3), (0, 18)], fill=OUTLINE_DARK)
            d.line([(1, 4), (1, 17)], fill=STONE_MID)
            slot.putpixel((0, 1), GOLD_BRIGHT)
            slot.putpixel((0, 20), GOLD_MID)
        save_tex(slot, f"hotbar_{i}")

    cap_l = Image.new("RGBA", (1, 22), (0, 0, 0, 0))
    for y in range(1, 21):
        cap_l.putpixel((0, y), GOLD_BRIGHT if y in (1, 2, 19, 20) else OUTLINE_DARK)
    save_tex(cap_l, "hotbar_start_cap")
    save_tex(cap_l, "hotbar_end_cap")

    # Ornate Golden Medieval Selected Hotbar Slot (24x24 crisp pixel art)
    sel = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sel)
    sd.rectangle([0, 0, 23, 23], outline=OUTLINE_DARK)
    sd.rectangle([1, 1, 22, 22], outline=GOLD_BRIGHT)
    sd.rectangle([2, 2, 21, 21], outline=GOLD_MID)
    sd.rectangle([3, 3, 20, 20], outline=OUTLINE_DARK)
    # Warm subtle golden interior glow
    sd.rectangle([4, 4, 19, 19], fill=(245, 215, 110, 32))
    # Bright corner jewels + top center crown ruby
    for cx, cy in [(1, 1), (22, 1), (1, 22), (22, 22)]:
        sel.putpixel((cx, cy), (255, 250, 210, 255))
    sel.putpixel((11, 1), CRIMSON_BRIGHT)
    sel.putpixel((12, 1), CRIMSON_BRIGHT)
    sel.putpixel((11, 2), CRIMSON_MAIN)
    sel.putpixel((12, 2), CRIMSON_MAIN)
    save_tex(sel, "selected_hotbar_slot")

    # Riveted Pixel RPG Emerald-Gold XP Bar (182x5)
    xp_empty = Image.new("RGBA", (182, 5), (0, 0, 0, 0))
    xd = ImageDraw.Draw(xp_empty)
    xd.rectangle([0, 0, 181, 4], fill=STONE_DARK, outline=OUTLINE_DARK)
    xd.line([(1, 1), (180, 1)], fill=(10, 8, 14, 240))
    # Gold end-caps
    for ex in (0, 1, 180, 181):
        xp_empty.putpixel((ex, 1), GOLD_MID)
        xp_empty.putpixel((ex, 2), GOLD_BRIGHT)
        xp_empty.putpixel((ex, 3), GOLD_DARK)
    save_tex(xp_empty, "experiencebarempty")

    xp_full = Image.new("RGBA", (182, 5), (0, 0, 0, 0))
    for x in range(2, 180):
        xp_full.putpixel((x, 1), EMERALD_BRIGHT)
        xp_full.putpixel((x, 2), EMERALD_MAIN)
        xp_full.putpixel((x, 3), EMERALD_DARK)
    save_tex(xp_full, "experiencebarfull")

    # Crisp gold tick marks on XP bar
    xp_nub = Image.new("RGBA", (182, 5), (0, 0, 0, 0))
    for seg in range(1, 10):
        sx = int(182 * (seg / 10.0))
        xp_nub.putpixel((sx, 1), GOLD_BRIGHT)
        xp_nub.putpixel((sx, 2), GOLD_MID)
        xp_nub.putpixel((sx, 3), OUTLINE_DARK)
    save_tex(xp_nub, "experiencenub")

    # Classic Gold & Ivory Pixel RPG Reticle Crosshair (16x16)
    cross = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for x in [4, 5, 10, 11]:
        cross.putpixel((x, 7), OUTLINE_DARK)
        cross.putpixel((x, 9), OUTLINE_DARK)
        cross.putpixel((x, 8), GOLD_BRIGHT)
    for y in [4, 5, 10, 11]:
        cross.putpixel((7, y), OUTLINE_DARK)
        cross.putpixel((9, y), OUTLINE_DARK)
        cross.putpixel((8, y), GOLD_BRIGHT)
    cross.putpixel((8, 8), (255, 250, 225, 255))
    save_tex(cross, "cross_hair")

    # Seamless Riveted Pixel RPG Status Bars: HEALTH (Crimson Ruby)
    save_tex(draw_rpg_status_bar_segment("bg", CRIMSON_BRIGHT, CRIMSON_MAIN, CRIMSON_DARK), "heart_background")
    save_tex(draw_rpg_status_bar_segment("full", CRIMSON_BRIGHT, CRIMSON_MAIN, CRIMSON_DARK), "heart_new")
    save_tex(draw_rpg_status_bar_segment("half", CRIMSON_BRIGHT, CRIMSON_MAIN, CRIMSON_DARK), "heart_half")

    # Seamless Riveted Pixel RPG Status Bars: ARMOR (Knight Steel-Azure)
    save_tex(draw_rpg_status_bar_segment("bg", AZURE_BRIGHT, AZURE_MAIN, AZURE_DARK, GOLD_BRIGHT, GOLD_MID, GOLD_DARK), "armor_empty")
    save_tex(draw_rpg_status_bar_segment("full", AZURE_BRIGHT, AZURE_MAIN, AZURE_DARK), "armor_full")
    save_tex(draw_rpg_status_bar_segment("half", AZURE_BRIGHT, AZURE_MAIN, AZURE_DARK), "armor_half")

    # Seamless Riveted Pixel RPG Status Bars: HUNGER / STAMINA (Amber-Gold, fills right-to-left)
    save_tex(draw_rpg_status_bar_segment("bg", AMBER_BRIGHT, AMBER_MAIN, AMBER_DARK, fill_from_right=True), "hunger_background")
    save_tex(draw_rpg_status_bar_segment("full", AMBER_BRIGHT, AMBER_MAIN, AMBER_DARK, fill_from_right=True), "hunger_full")
    save_tex(draw_rpg_status_bar_segment("half", AMBER_BRIGHT, AMBER_MAIN, AMBER_DARK, fill_from_right=True), "hunger_half")


def generate_pack_icon() -> None:
    """Generate a crisp 32x32 pixel-art Dark Fantasy RPG crest upscaled to 256x256 with NEAREST."""
    px = draw_rpg_panel(
        size=(32, 32),
        bg=STONE_BG,
        bg_alt=STONE_BG_ALT,
        border_outer=OUTLINE_DARK,
        border_main=GOLD_MID,
        border_hi=GOLD_BRIGHT,
        border_lo=GOLD_DARK,
        rivets=True,
    )
    d = ImageDraw.Draw(px)

    # Pixel RPG Medieval Shield emblem in center-top
    d.rectangle([10, 6, 21, 14], fill=IRON_MID, outline=OUTLINE_DARK)
    d.rectangle([11, 7, 20, 13], fill=STONE_MID, outline=GOLD_BRIGHT)
    d.rectangle([12, 8, 19, 12], fill=CRIMSON_MAIN)
    d.rectangle([13, 8, 15, 10], fill=CRIMSON_BRIGHT)
    d.rectangle([12, 15, 19, 16], fill=GOLD_MID, outline=OUTLINE_DARK)
    d.rectangle([14, 17, 17, 18], fill=GOLD_BRIGHT, outline=OUTLINE_DARK)

    # Mini Pixel RPG Health Bar & Emerald XP Bar
    d.rectangle([6, 20, 25, 23], fill=CRIMSON_MAIN, outline=OUTLINE_DARK)
    d.line([(7, 21), (20, 21)], fill=CRIMSON_BRIGHT)
    d.rectangle([21, 21, 24, 22], fill=STONE_DARK)

    d.rectangle([6, 25, 25, 27], fill=EMERALD_MAIN, outline=OUTLINE_DARK)
    d.line([(7, 26), (22, 26)], fill=EMERALD_BRIGHT)

    icon = px.resize((256, 256), Image.Resampling.NEAREST)
    icon.save(PACK_DIR / "pack_icon.png", "PNG")


def main() -> None:
    ensure_dirs()
    generate_panels_and_dialogs()
    generate_buttons_and_controls()
    generate_container_slots()
    generate_hud_assets()
    generate_pack_icon()
    png_count = len(list(UI_TEX_DIR.glob("*.png")))
    json_count = len(list(UI_TEX_DIR.glob("*.json")))
    print(f"Generated {png_count} Pixel RPG PNG textures, {json_count} 9-slice JSON files, and pack_icon.png.")


if __name__ == "__main__":
    main()
