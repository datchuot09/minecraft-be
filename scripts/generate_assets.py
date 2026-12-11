#!/usr/bin/env python3
"""
MMORPG / Fantasy RPG UI Asset Generator for Minecraft Bedrock Edition.

Faithfully matches the reference Fantasy MMORPG UI aesthetic:
- Cool Slate-Blue Steel panels (#222A35) with Burnished Antique Gold borders (#C4A462)
  and ornate diamond corner studs
- Sculpted Stone-Steel Hotbar with ornate stepped medieval brackets & crisp silver-gold selected frame
- Segmented Emerald-Lime XP bar inside a bronze-slate trough
- Crisp, richly shaded RPG Hearts, Knight Armor Chestplates, and Roasted Drumsticks
- Ornate Top-Left Portrait Frame, Angled RPG Stat Bar frames, Quest/Scoreboard Banner,
  Toast Notification banner, RPG Chat Frame, and Matching Global UI Controls
"""

import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT_DIR = Path(__file__).resolve().parent.parent
PACK_DIR = ROOT_DIR / "pack"
UI_TEX_DIR = PACK_DIR / "textures" / "ui"


# Reference MMORPG Palette (Slate-Blue Steel + Burnished Antique Gold)
INK = (12, 15, 20, 255)                 # #0C0F14 Crisp outer ink outline
SLATE_BG = (33, 41, 52, 232)            # #212934 Signature translucent steel-slate panel
SLATE_BG_DARK = (22, 28, 37, 242)       # #161C25 Deeper slate (inputs, chat, headers)
SLATE_BG_ALT = (38, 47, 60, 232)        # #262F3C Subtle slate texture variation
SLATE_LIGHT = (64, 76, 94, 255)         # #404C5E Steel highlight bevel
SLATE_MID = (48, 58, 74, 255)           # #303A4A Mid steel
SLATE_DARK = (20, 25, 34, 255)          # #141922 Recessed slot / shadow

GOLD_BRIGHT = (232, 206, 142, 255)      # #E8CE8E Bright burnished gold highlight
GOLD_MAIN = (194, 162, 96, 255)         # #C2A260 Signature antique gold trim
GOLD_DARK = (124, 98, 52, 255)          # #7C6234 Antique bronze shadow
GOLD_DEEP = (76, 58, 28, 255)           # #4C3A1C Deep bronze

STEEL_BRIGHT = (182, 194, 210, 255)     # #B6C2D2 Polished silver-steel
STEEL_MAIN = (120, 132, 148, 255)       # #788494 Mid iron
STEEL_DARK = (58, 66, 78, 255)          # #3A424E Dark iron

HP_RED_HI = (242, 92, 92, 255)          # #F25C5C Glossy heart highlight
HP_RED_MAIN = (208, 36, 46, 255)        # #D0242E Classic ruby red heart
HP_RED_DARK = (132, 18, 28, 255)        # #84121C Heart shadow

MANA_BLUE_HI = (92, 196, 248, 255)      # #5CC4F8 Mana bar highlight
MANA_BLUE_MAIN = (38, 134, 204, 255)    # #2686CC Mana bar blue

XP_GREEN_HI = (158, 238, 102, 255)      # #9EEE66 Bright lime-emerald highlight
XP_GREEN_MAIN = (82, 184, 58, 255)      # #52B83A Segmented RPG XP green
XP_GREEN_DARK = (42, 112, 34, 255)      # #2A7022 XP segment shade

MEAT_HI = (224, 148, 86, 255)           # #E09456 Drumstick highlight
MEAT_MAIN = (176, 98, 46, 255)          # #B0622E Drumstick main
MEAT_DARK = (112, 56, 26, 255)          # #70381A Drumstick shadow
BONE_COL = (232, 224, 208, 255)         # #E8E0D0 Drumstick bone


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


def draw_mmorpg_panel(
    size: tuple[int, int],
    fill: tuple[int, int, int, int] = SLATE_BG,
    gold_hi: tuple[int, int, int, int] = GOLD_BRIGHT,
    gold_mid: tuple[int, int, int, int] = GOLD_MAIN,
    gold_lo: tuple[int, int, int, int] = GOLD_DARK,
    corner_studs: bool = True,
) -> Image.Image:
    """Draw a signature Slate-Blue Steel panel with crisp Burnished Gold border & corner studs."""
    w, h = size
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Translucent cool slate interior with subtle vertical depth
    for y in range(2, h - 2):
        for x in range(2, w - 2):
            c = fill
            if y < 6:
                c = (min(255, fill[0] + 6), min(255, fill[1] + 7), min(255, fill[2] + 9), fill[3])
            elif y > h - 7:
                c = (max(0, fill[0] - 5), max(0, fill[1] - 5), max(0, fill[2] - 6), fill[3])
            img.putpixel((x, y), c)

    # Outer 1px crisp dark iron outline
    for x in range(1, w - 1):
        img.putpixel((x, 0), INK)
        img.putpixel((x, h - 1), INK)
    for y in range(1, h - 1):
        img.putpixel((0, y), INK)
        img.putpixel((w - 1, y), INK)

    # Clean 1px burnished gold frame inside outline
    for x in range(1, w - 1):
        img.putpixel((x, 1), gold_hi)
        img.putpixel((x, h - 2), gold_lo)
    for y in range(1, h - 1):
        img.putpixel((1, y), gold_mid)
        img.putpixel((w - 2, y), gold_lo)

    # Subtle inner recessed dark line (2px inset)
    for x in range(2, w - 2):
        img.putpixel((x, 2), INK)
        img.putpixel((x, h - 3), SLATE_MID)
    for y in range(2, h - 2):
        img.putpixel((2, y), INK)
        img.putpixel((w - 3, y), SLATE_MID)

    # Ornate diamond/square gold corner studs
    if corner_studs and w >= 16 and h >= 16:
        for cx, cy in [(1, 1), (w - 2, 1), (1, h - 2), (w - 2, h - 2)]:
            img.putpixel((cx, cy), gold_hi)
        for cx, cy in [(2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3)]:
            img.putpixel((cx, cy), gold_mid)
        for cx, cy in [(3, 3), (w - 4, 3), (3, h - 4), (w - 4, h - 4)]:
            img.putpixel((cx, cy), gold_lo)

    return img


def draw_mmorpg_button(
    size: tuple[int, int],
    fill: tuple[int, int, int, int],
    top_bevel: tuple[int, int, int, int],
    bot_bevel: tuple[int, int, int, int],
    rim: tuple[int, int, int, int],
    corner_dot: tuple[int, int, int, int] | None = None,
    pressed: bool = False,
) -> Image.Image:
    """Draw a crisp Slate-Gold MMORPG button."""
    w, h = size
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    d.rectangle([1, 1, w - 2, h - 2], fill=fill)
    # Outer ink border
    for x in range(1, w - 1):
        img.putpixel((x, 0), INK)
        img.putpixel((x, h - 1), INK)
    for y in range(1, h - 1):
        img.putpixel((0, y), INK)
        img.putpixel((w - 1, y), INK)

    # Gold/steel 1px rim
    d.rectangle([1, 1, w - 2, h - 2], outline=rim)

    # Inner bevel
    hi = bot_bevel if pressed else top_bevel
    lo = top_bevel if pressed else bot_bevel
    d.line([(2, 2), (w - 3, 2)], fill=hi)
    d.line([(2, 2), (2, h - 3)], fill=hi)
    d.line([(2, h - 3), (w - 3, h - 3)], fill=lo)
    d.line([(w - 3, 2), (w - 3, h - 3)], fill=lo)

    if corner_dot is not None and w >= 12 and h >= 12:
        for cx, cy in [(2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3)]:
            img.putpixel((cx, cy), corner_dot)
    return img


def generate_panels_and_dialogs() -> None:
    """Generate Slate-Gold MMORPG panels, quest box, chat box, portrait frame, and tooltips."""
    dialog = draw_mmorpg_panel((32, 32), fill=SLATE_BG, corner_studs=True)
    save_tex(dialog, "dialog_background_opaque", nineslice=6)

    for idx in range(1, 5):
        hollow = draw_mmorpg_panel((32, 32), fill=(33, 41, 52, 210), corner_studs=True)
        save_tex(hollow, f"dialog_background_hollow_{idx}", nineslice=6)

    # Reusable MMORPG panels
    card = draw_mmorpg_panel((32, 32), fill=SLATE_BG, corner_studs=True)
    save_tex(card, "glass_card", nineslice=6)

    card_dark = draw_mmorpg_panel((32, 32), fill=SLATE_BG_DARK, gold_hi=GOLD_MAIN, gold_mid=GOLD_DARK, gold_lo=GOLD_DEEP, corner_studs=True)
    save_tex(card_dark, "glass_card_dark", nineslice=6)

    # Location / Coordinates / Toast plaque (matching "Whispering Valley - Day 142" & "+250 EXP | Quest Updated")
    plaque = draw_mmorpg_panel((24, 16), fill=(26, 32, 42, 232), corner_studs=True)
    save_tex(plaque, "glass_pill", nineslice=5)
    save_tex(plaque, "hud_tip_text_background", nineslice=5)

    # Top-Left Character Portrait Frame (40x40 square ornate gold-bronze frame)
    portrait = draw_mmorpg_panel((40, 40), fill=(24, 30, 40, 210), gold_hi=GOLD_BRIGHT, gold_mid=GOLD_MAIN, gold_lo=GOLD_DARK, corner_studs=True)
    pd = ImageDraw.Draw(portrait)
    # Extra inner steel bezel for portrait depth
    pd.rectangle([3, 3, 36, 36], outline=STEEL_DARK)
    save_tex(portrait, "rpg_portrait_frame", nineslice=6)

    # Gold ornate divider line with center diamond gem
    accent = Image.new("RGBA", (32, 5), (0, 0, 0, 0))
    for x in range(32):
        accent.putpixel((x, 2), GOLD_MAIN if 1 <= x <= 30 else GOLD_DARK)
        if 4 <= x <= 27:
            accent.putpixel((x, 1), GOLD_DARK)
    # Center turquoise/gold compass diamond gem
    for dx, dy, col in [
        (15, 0, GOLD_BRIGHT), (16, 0, GOLD_BRIGHT),
        (14, 1, GOLD_MAIN), (15, 1, MANA_BLUE_HI), (16, 1, MANA_BLUE_HI), (17, 1, GOLD_MAIN),
        (13, 2, GOLD_BRIGHT), (14, 2, MANA_BLUE_HI), (15, 2, (220, 248, 255, 255)), (16, 2, MANA_BLUE_MAIN), (17, 2, GOLD_BRIGHT), (18, 2, GOLD_BRIGHT),
        (14, 3, GOLD_DARK), (15, 3, MANA_BLUE_MAIN), (16, 3, MANA_BLUE_MAIN), (17, 3, GOLD_DARK),
        (15, 4, GOLD_DARK), (16, 4, GOLD_DARK),
    ]:
        accent.putpixel((dx, dy), col)
    save_tex(accent, "glass_accent_line")

    # Tooltip
    tooltip = draw_mmorpg_panel((24, 24), fill=(20, 26, 36, 244), corner_studs=True)
    save_tex(tooltip, "purpleBorder", nineslice=6)


def generate_buttons_and_controls() -> None:
    """Generate Slate-Gold MMORPG buttons, tabs, toggles, sliders, scrollbars, and edit boxes."""
    btn_def = draw_mmorpg_button((24, 24), (40, 49, 62, 242), SLATE_LIGHT, SLATE_DARK, GOLD_DARK, GOLD_MAIN)
    btn_hov = draw_mmorpg_button((24, 24), (56, 68, 86, 250), (96, 114, 138, 255), SLATE_DARK, GOLD_BRIGHT, (255, 245, 210, 255))
    btn_prs = draw_mmorpg_button((24, 24), (78, 62, 36, 252), GOLD_MAIN, GOLD_DEEP, GOLD_BRIGHT, GOLD_BRIGHT, pressed=True)
    btn_lck = draw_mmorpg_button((24, 24), (30, 35, 44, 190), SLATE_MID, SLATE_DARK, STEEL_DARK)

    for name in ["button_borderless_light", "normal_button_default"]:
        save_tex(btn_def, name, nineslice=5)
    for name in ["button_borderless_lighthover", "normal_button_hover"]:
        save_tex(btn_hov, name, nineslice=5)
    for name in ["button_borderless_lightpressed", "button_borderless_lightpressednohover", "normal_button_pressed"]:
        save_tex(btn_prs, name, nineslice=5)
    save_tex(btn_lck, "normal_button_locked", nineslice=5)

    btn_dark = draw_mmorpg_button((24, 24), (26, 33, 44, 244), SLATE_MID, INK, STEEL_MAIN, GOLD_DARK)
    btn_dark_hov = draw_mmorpg_button((24, 24), (42, 52, 68, 250), SLATE_LIGHT, INK, GOLD_BRIGHT, GOLD_BRIGHT)
    btn_dark_prs = draw_mmorpg_button((24, 24), (20, 26, 36, 255), SLATE_MID, INK, GOLD_MAIN, pressed=True)
    save_tex(btn_dark, "button_borderless_dark", nineslice=5)
    save_tex(btn_dark_hov, "button_borderless_darkhover", nineslice=5)
    save_tex(btn_dark_prs, "button_borderless_darkpressed", nineslice=5)
    save_tex(btn_dark_prs, "button_borderless_darkpressednohover", nineslice=5)

    # Focus border
    focus = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    ImageDraw.Draw(focus).rectangle([0, 0, 23, 23], outline=GOLD_BRIGHT, width=2)
    save_tex(focus, "focus_border_white", nineslice=4)

    # Edit boxes
    edit_def = draw_mmorpg_button((24, 24), (18, 23, 31, 245), SLATE_MID, INK, STEEL_DARK, pressed=True)
    edit_hov = draw_mmorpg_button((24, 24), (22, 28, 38, 250), GOLD_DARK, INK, GOLD_BRIGHT, pressed=True)
    save_tex(edit_def, "edit_box_indent", nineslice=5)
    save_tex(edit_hov, "edit_box_indent_hover", nineslice=5)

    # Tabs
    tab_back = draw_mmorpg_button((24, 24), (28, 35, 46, 225), SLATE_MID, SLATE_DARK, STEEL_DARK)
    tab_front = draw_mmorpg_button((24, 24), (48, 58, 74, 252), GOLD_MAIN, SLATE_DARK, GOLD_BRIGHT, GOLD_BRIGHT)
    for name in ["TabTopBack", "TabTopBackLeftMost", "TabTopBackRightMost", "TabLeftBack"]:
        save_tex(tab_back, name, nineslice=5)
    for name in ["TabTopFront", "TabTopFrontLeftMost", "TabTopFrontRightMost", "TabLeftFront"]:
        save_tex(tab_front, name, nineslice=5)

    # Scrollbars
    scroll_track = draw_mmorpg_button((12, 12), (18, 23, 31, 220), SLATE_MID, INK, STEEL_DARK, pressed=True)
    scroll_box = draw_mmorpg_button((12, 12), GOLD_DARK, GOLD_BRIGHT, GOLD_DEEP, GOLD_MAIN)
    save_tex(scroll_track, "scroll_track", nineslice=4)
    save_tex(scroll_box, "scroll_box", nineslice=4)

    # RPG Gem Toggles (28x16)
    def make_toggle(on: bool, hover: bool) -> Image.Image:
        img = Image.new("RGBA", (28, 16), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        rim = GOLD_BRIGHT if hover else (GOLD_MAIN if on else STEEL_MAIN)
        track = (26, 54, 42, 255) if on else (28, 34, 44, 255)
        d.rectangle([1, 2, 26, 13], fill=track, outline=INK)
        d.rectangle([2, 3, 25, 12], outline=rim)
        kx = 15 if on else 3
        gem_m = XP_GREEN_MAIN if on else HP_RED_MAIN
        gem_h = XP_GREEN_HI if on else HP_RED_HI
        d.rectangle([kx, 1, kx + 9, 14], fill=GOLD_MAIN, outline=INK)
        d.rectangle([kx + 1, 2, kx + 8, 13], fill=gem_m, outline=GOLD_BRIGHT)
        d.rectangle([kx + 2, 3, kx + 5, 5], fill=gem_h)
        return img

    save_tex(make_toggle(True, False), "toggle_on")
    save_tex(make_toggle(True, True), "toggle_on_hover")
    save_tex(make_toggle(False, False), "toggle_off")
    save_tex(make_toggle(False, True), "toggle_off_hover")

    # Sliders (slate trough + mana-blue/gold bar + gold riveted thumb)
    slider_bg = Image.new("RGBA", (16, 8), (0, 0, 0, 0))
    sd = ImageDraw.Draw(slider_bg)
    sd.rectangle([0, 1, 15, 6], fill=SLATE_DARK, outline=INK)
    sd.line([(1, 2), (14, 2)], fill=STEEL_DARK)
    sd.line([(1, 5), (14, 5)], fill=SLATE_MID)

    slider_prog = Image.new("RGBA", (16, 8), (0, 0, 0, 0))
    pd = ImageDraw.Draw(slider_prog)
    pd.rectangle([0, 1, 15, 6], fill=GOLD_MAIN, outline=INK)
    pd.line([(1, 2), (14, 2)], fill=GOLD_BRIGHT)
    pd.line([(1, 5), (14, 5)], fill=GOLD_DARK)

    knob = draw_mmorpg_button((12, 16), GOLD_MAIN, GOLD_BRIGHT, GOLD_DARK, INK, (255, 248, 220, 255))
    knob_hov = draw_mmorpg_button((12, 16), GOLD_BRIGHT, (255, 252, 230, 255), GOLD_MAIN, INK, MANA_BLUE_HI)
    save_tex(slider_bg, "slider_background", nineslice=3)
    save_tex(slider_prog, "slider_progress", nineslice=3)
    save_tex(knob, "slider_button_default", nineslice=3)
    save_tex(knob_hov, "slider_button_hover", nineslice=3)
    save_tex(knob_hov, "slider_button_pressed", nineslice=3)


def draw_stone_steel_slot(
    size: int = 18,
    fill: tuple[int, int, int, int] = (24, 30, 40, 225),
    selected: bool = False,
    red: bool = False,
) -> Image.Image:
    """Draw a sculpted dark stone-steel MMORPG slot matching the reference hotbar."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    d.rectangle([1, 1, size - 2, size - 2], fill=fill)
    d.rectangle([0, 0, size - 1, size - 1], outline=INK)

    if selected:
        d.rectangle([1, 1, size - 2, size - 2], outline=STEEL_BRIGHT)
        d.rectangle([2, 2, size - 3, size - 3], outline=GOLD_BRIGHT)
        for cx, cy in [(1, 1), (size - 2, 1), (1, size - 2), (size - 2, size - 2)]:
            img.putpixel((cx, cy), (255, 252, 235, 255))
    elif red:
        d.rectangle([1, 1, size - 2, size - 2], outline=HP_RED_HI)
    else:
        # Carved dark stone recessed bevel
        d.line([(1, 1), (size - 2, 1)], fill=INK)
        d.line([(1, 1), (1, size - 2)], fill=INK)
        d.line([(1, size - 2), (size - 2, size - 2)], fill=STEEL_DARK)
        d.line([(size - 2, 1), (size - 2, size - 2)], fill=STEEL_DARK)
        # Subtle gold-bronze corner accents
        for cx, cy in [(1, 1), (size - 2, 1), (1, size - 2), (size - 2, size - 2)]:
            img.putpixel((cx, cy), GOLD_DARK)
    return img


def generate_container_slots() -> None:
    """Generate stone-steel MMORPG container slots."""
    slot_normal = draw_stone_steel_slot()
    slot_invert = draw_stone_steel_slot(fill=(58, 68, 84, 220), selected=True)
    slot_lock = draw_stone_steel_slot(fill=(18, 22, 30, 145))
    slot_red = draw_stone_steel_slot(fill=(88, 24, 30, 220), red=True)
    slot_highlight = draw_stone_steel_slot(fill=(232, 206, 142, 56), selected=True)

    for name in ["cell_image", "cell_image_normal", "item_cell"]:
        save_tex(slot_normal, name, nineslice=3)
    save_tex(slot_invert, "cell_image_invert", nineslice=3)
    save_tex(slot_lock, "cell_image_lock", nineslice=3)
    save_tex(slot_red, "cell_image_red", nineslice=3)
    save_tex(slot_highlight, "highlight_slot", nineslice=3)


def generate_hud_assets() -> None:
    """Generate Reference-style Stone-Steel Hotbar, Segmented Green XP Bar, Crisp RPG Hearts/Armor/Drumsticks."""
    # Sculpted Stone-Steel Hotbar (20x22)
    for i in range(9):
        slot = Image.new("RGBA", (20, 22), (0, 0, 0, 0))
        d = ImageDraw.Draw(slot)
        # Outer dark iron top & bottom
        d.line([(0, 0), (19, 0)], fill=INK)
        d.line([(0, 21), (19, 21)], fill=INK)
        # Sculpted steel-stone outer rail with subtle gold rivets
        d.line([(0, 1), (19, 1)], fill=STEEL_MAIN)
        d.line([(0, 2), (19, 2)], fill=STEEL_DARK)
        d.line([(0, 19), (19, 19)], fill=STEEL_DARK)
        d.line([(0, 20), (19, 20)], fill=SLATE_MID)
        # Deep recessed stone-slate slot cavity
        d.rectangle([0, 3, 19, 18], fill=(24, 30, 40, 232))
        d.line([(0, 3), (19, 3)], fill=INK)
        d.line([(0, 18), (19, 18)], fill=SLATE_LIGHT)
        # Stone pillar separator
        if i > 0:
            d.line([(0, 3), (0, 18)], fill=INK)
            d.line([(1, 3), (1, 18)], fill=STEEL_DARK)
            slot.putpixel((0, 1), GOLD_MAIN)
            slot.putpixel((0, 20), GOLD_DARK)
        save_tex(slot, f"hotbar_{i}")

    # Decorative medieval steel-gold end caps (1x22)
    cap = Image.new("RGBA", (1, 22), (0, 0, 0, 0))
    for y in range(1, 21):
        cap.putpixel((0, y), GOLD_BRIGHT if y in (1, 2, 19, 20) else STEEL_MAIN if y % 3 == 0 else INK)
    save_tex(cap, "hotbar_start_cap")
    save_tex(cap, "hotbar_end_cap")

    # Crisp Bright Silver-White & Gold Selected Hotbar Slot (24x24 — matches reference sword slot!)
    sel = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sel)
    sd.rectangle([0, 0, 23, 23], outline=INK)
    sd.rectangle([1, 1, 22, 22], outline=(242, 246, 252, 255))
    sd.rectangle([2, 2, 21, 21], outline=GOLD_BRIGHT)
    sd.rectangle([3, 3, 20, 20], outline=INK)
    sd.rectangle([4, 4, 19, 19], fill=(232, 206, 142, 26))
    for cx, cy in [(1, 1), (22, 1), (1, 22), (22, 22)]:
        sel.putpixel((cx, cy), GOLD_BRIGHT)
    save_tex(sel, "selected_hotbar_slot")

    # Segmented Emerald-Lime XP Bar (182x5 — exact match to reference segmented green bar!)
    xp_empty = Image.new("RGBA", (182, 5), (0, 0, 0, 0))
    xd = ImageDraw.Draw(xp_empty)
    xd.rectangle([0, 0, 181, 4], fill=(24, 28, 36, 235), outline=INK)
    # Bronze-gold end caps
    for ex in (0, 181):
        xp_empty.putpixel((ex, 1), GOLD_MAIN)
        xp_empty.putpixel((ex, 2), GOLD_BRIGHT)
        xp_empty.putpixel((ex, 3), GOLD_DARK)
    save_tex(xp_empty, "experiencebarempty")

    xp_full = Image.new("RGBA", (182, 5), (0, 0, 0, 0))
    for x in range(1, 181):
        xp_full.putpixel((x, 1), XP_GREEN_HI)
        xp_full.putpixel((x, 2), XP_GREEN_MAIN)
        xp_full.putpixel((x, 3), XP_GREEN_DARK)
    save_tex(xp_full, "experiencebarfull")

    # Crisp dark segment dividers every 18px (10 distinct glowing green capsules!)
    xp_nub = Image.new("RGBA", (182, 5), (0, 0, 0, 0))
    for seg in range(1, 10):
        sx = int(182 * (seg / 10.0))
        xp_nub.putpixel((sx, 0), INK)
        xp_nub.putpixel((sx, 1), INK)
        xp_nub.putpixel((sx, 2), INK)
        xp_nub.putpixel((sx, 3), INK)
        xp_nub.putpixel((sx, 4), INK)
        if sx + 1 < 181:
            xp_nub.putpixel((sx + 1, 1), GOLD_DARK)
    save_tex(xp_nub, "experiencenub")

    # Crisp Crosshair (16x16)
    cross = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for x in [4, 5, 10, 11]:
        cross.putpixel((x, 7), INK)
        cross.putpixel((x, 9), INK)
        cross.putpixel((x, 8), (242, 246, 252, 235))
    for y in [4, 5, 10, 11]:
        cross.putpixel((7, y), INK)
        cross.putpixel((9, y), INK)
        cross.putpixel((8, y), (242, 246, 252, 235))
    cross.putpixel((8, 8), GOLD_BRIGHT)
    save_tex(cross, "cross_hair")

    # ------------------------------------------------------------
    # CRISP CLASSIC RPG HEARTS (9x9 — exact match to reference!)
    # ------------------------------------------------------------
    heart_grid = [
        ".OO...OO.",
        "O##O.O##O",
        "O#h###M#O",
        "O#######O",
        "O######dO",
        ".O####dO.",
        "..O##dO..",
        "...OdO...",
        "....O....",
    ]

    def build_heart(mode: str) -> Image.Image:
        img = Image.new("RGBA", (9, 9), (0, 0, 0, 0))
        for y in range(9):
            for x in range(9):
                ch = heart_grid[y][x]
                if ch == ".":
                    continue
                if mode == "bg":
                    img.putpixel((x, y), INK if ch == "O" else (24, 28, 36, 210))
                else:
                    if ch == "O":
                        continue
                    if mode == "half" and x >= 5:
                        continue
                    col = HP_RED_HI if ch == "h" else HP_RED_DARK if ch == "d" else HP_RED_MAIN
                    img.putpixel((x, y), col)
        return img

    save_tex(build_heart("bg"), "heart_background")
    save_tex(build_heart("full"), "heart_new")
    save_tex(build_heart("half"), "heart_half")

    # ------------------------------------------------------------
    # CRISP KNIGHT ARMOR CHESTPLATE (9x9 — exact match to reference!)
    # ------------------------------------------------------------
    armor_grid = [
        "OOO...OOO",
        "Oh#OOO#dO",
        "Oh#####dO",
        "OOh###dOO",
        ".O#####O.",
        ".Oh###dO.",
        ".O#####O.",
        ".O####dO.",
        "..OOOOO..",
    ]

    def build_armor(mode: str) -> Image.Image:
        img = Image.new("RGBA", (9, 9), (0, 0, 0, 0))
        for y in range(9):
            for x in range(9):
                ch = armor_grid[y][x]
                if ch == ".":
                    continue
                if ch == "O":
                    img.putpixel((x, y), INK)
                elif mode == "empty":
                    img.putpixel((x, y), (30, 36, 46, 200))
                else:
                    if mode == "half" and x >= 5:
                        img.putpixel((x, y), (30, 36, 46, 200))
                    else:
                        col = STEEL_BRIGHT if ch == "h" else STEEL_DARK if ch == "d" else STEEL_MAIN
                        img.putpixel((x, y), col)
        return img

    save_tex(build_armor("empty"), "armor_empty")
    save_tex(build_armor("full"), "armor_full")
    save_tex(build_armor("half"), "armor_half")

    # ------------------------------------------------------------
    # CRISP ROASTED DRUMSTICK HUNGER (9x9 — exact match to reference!)
    # ------------------------------------------------------------
    drum_grid = [
        "....OOOO.",
        "...Oh##dO",
        "..Oh####O",
        "..O####dO",
        "..O###dO.",
        ".ObbOO...",
        "Ob#O.....",
        "O#O......",
        ".OO......",
    ]

    def build_hunger(mode: str) -> Image.Image:
        img = Image.new("RGBA", (9, 9), (0, 0, 0, 0))
        for y in range(9):
            for x in range(9):
                ch = drum_grid[y][x]
                if ch == ".":
                    continue
                if mode == "bg":
                    img.putpixel((x, y), INK if ch == "O" else (24, 28, 36, 200))
                else:
                    if ch == "O":
                        continue
                    if mode == "half" and x < 4:
                        continue
                    col = BONE_COL if ch == "b" else MEAT_HI if ch == "h" else MEAT_DARK if ch == "d" else MEAT_MAIN
                    img.putpixel((x, y), col)
        return img

    save_tex(build_hunger("bg"), "hunger_background")
    save_tex(build_hunger("full"), "hunger_full")
    save_tex(build_hunger("half"), "hunger_half")


def generate_pack_icon() -> None:
    """Generate a crisp 32x32 Slate-Gold MMORPG Knight Crest upscaled to 256x256 with NEAREST."""
    px = draw_mmorpg_panel((32, 32), fill=SLATE_BG, corner_studs=True)
    d = ImageDraw.Draw(px)

    # Knight helm silhouette in top-center
    d.rectangle([10, 6, 21, 16], fill=STEEL_MAIN, outline=INK)
    d.rectangle([11, 7, 20, 10], fill=STEEL_BRIGHT)
    d.rectangle([12, 11, 19, 13], fill=INK)
    d.rectangle([13, 11, 14, 12], fill=MANA_BLUE_HI)
    d.rectangle([17, 11, 18, 12], fill=MANA_BLUE_HI)
    d.rectangle([14, 5, 17, 7], fill=GOLD_BRIGHT, outline=INK)

    # Mini HP Red + Mana Blue + XP Green bars (Spellblade signature!)
    d.rectangle([5, 19, 26, 21], fill=HP_RED_MAIN, outline=INK)
    d.line([(6, 20), (22, 20)], fill=HP_RED_HI)
    d.rectangle([5, 22, 24, 24], fill=MANA_BLUE_MAIN, outline=INK)
    d.line([(6, 23), (19, 23)], fill=MANA_BLUE_HI)
    d.rectangle([5, 25, 22, 27], fill=XP_GREEN_MAIN, outline=INK)
    d.line([(6, 26), (17, 26)], fill=XP_GREEN_HI)

    px.resize((256, 256), Image.Resampling.NEAREST).save(PACK_DIR / "pack_icon.png", "PNG")


def main() -> None:
    ensure_dirs()
    generate_panels_and_dialogs()
    generate_buttons_and_controls()
    generate_container_slots()
    generate_hud_assets()
    generate_pack_icon()
    png_count = len(list(UI_TEX_DIR.glob("*.png")))
    json_count = len(list(UI_TEX_DIR.glob("*.json")))
    print(f"Generated {png_count} MMORPG Pixel RPG PNG textures, {json_count} 9-slice JSON files, and pack_icon.png.")


if __name__ == "__main__":
    main()
