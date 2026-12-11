#!/usr/bin/env python3
"""
Procedural Glassmorphism UI Asset Generator for Minecraft Bedrock Edition.

Generates crisp, anti-aliased frosted-glass textures, 9-slice metadata JSONs,
HUD icons (hotbar, hearts, armor, hunger, XP bar, crosshair), container slots,
global buttons, toggles, sliders, tabs, and pack_icon.png.
"""

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT_DIR = Path(__file__).resolve().parent.parent
PACK_DIR = ROOT_DIR / "pack"
UI_TEX_DIR = PACK_DIR / "textures" / "ui"


# Glassmorphism Design Tokens (RGBA)
GLASS_BG_PANEL = (15, 23, 42, 168)         # Frosted deep slate glass
GLASS_BG_DARK = (10, 15, 30, 195)          # Darker frosted glass (inputs/headers)
GLASS_BG_LIGHT = (240, 248, 255, 42)       # Light frosted glass button
GLASS_BG_HOVER = (56, 189, 248, 72)        # Cyan-tinted hover glass
GLASS_BG_PRESSED = (14, 165, 233, 115)     # Active pressed cyan glass
GLASS_BG_LOCKED = (15, 23, 42, 90)         # Disabled glass

GLASS_BORDER_LIGHT = (255, 255, 255, 88)   # Crisp glass rim
GLASS_BORDER_TOP = (255, 255, 255, 145)    # Specular top edge highlight
GLASS_BORDER_CYAN = (125, 211, 252, 215)   # Focus / active cyan rim
GLASS_BORDER_BRIGHT = (224, 242, 254, 240) # Selected slot rim
GLASS_BORDER_SUBTLE = (255, 255, 255, 45)  # Subtle divider/slot rim
GLASS_BORDER_RED = (248, 113, 113, 210)    # Error / invalid red rim

ACCENT_CYAN = (56, 189, 248, 255)
ACCENT_CYAN_SOFT = (56, 189, 248, 175)
ACCENT_MINT = (52, 211, 153, 255)


def ensure_dirs() -> None:
    UI_TEX_DIR.mkdir(parents=True, exist_ok=True)


def save_tex(img: Image.Image, name: str, nineslice=None) -> None:
    """Save PNG texture and optional Bedrock 9-slice JSON metadata."""
    png_path = UI_TEX_DIR / f"{name}.png"
    img.save(png_path, "PNG")
    if nineslice is not None:
        meta = {
            "nineslice_size": nineslice,
            "base_size": [img.width, img.height],
        }
        json_path = UI_TEX_DIR / f"{name}.json"
        json_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")


def draw_glass_rect(
    size: tuple[int, int],
    radius: int,
    fill: tuple[int, int, int, int],
    border: tuple[int, int, int, int],
    top_highlight: tuple[int, int, int, int] | None = None,
    inner_glow: tuple[int, int, int, int] | None = None,
    border_width: int = 1,
    supersample: int = 4,
) -> Image.Image:
    """Draw a supersampled anti-aliased frosted glass rectangle."""
    w, h = size
    sw, sh = w * supersample, h * supersample
    sr = radius * supersample
    sbw = max(1, border_width * supersample)

    img = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Base translucent fill
    draw.rounded_rectangle(
        [0, 0, sw - 1, sh - 1],
        radius=sr,
        fill=fill,
    )

    # Subtle vertical frost sheen (lighter at top, slightly deeper at bottom)
    sheen = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    sheen_draw = ImageDraw.Draw(sheen)
    for y in range(sh // 2):
        t = 1.0 - (y / max(1, sh // 2))
        alpha = int(28 * (t ** 1.6))
        sheen_draw.line([(0, y), (sw, y)], fill=(255, 255, 255, alpha))

    mask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, sw - 1, sh - 1], radius=sr, fill=255)
    sheen.putalpha(Image.composite(sheen.split()[3], Image.new("L", (sw, sh), 0), mask))
    img = Image.alpha_composite(img, sheen)

    # Optional inner glow (e.g., hover or active state)
    if inner_glow is not None:
        glow_layer = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        gdraw = ImageDraw.Draw(glow_layer)
        inset = sbw
        gdraw.rounded_rectangle(
            [inset, inset, sw - 1 - inset, sh - 1 - inset],
            radius=max(0, sr - inset),
            outline=inner_glow,
            width=sbw * 2,
        )
        img = Image.alpha_composite(img, glow_layer)

    # Outer crisp border
    border_layer = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    bdraw = ImageDraw.Draw(border_layer)
    bdraw.rounded_rectangle(
        [0, 0, sw - 1, sh - 1],
        radius=sr,
        outline=border,
        width=sbw,
    )
    img = Image.alpha_composite(img, border_layer)

    # Specular top rim highlight
    if top_highlight is not None:
        hl = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        hdraw = ImageDraw.Draw(hl)
        pad = max(sr, sbw * 2)
        if sw - pad > pad:
            hdraw.line(
                [(pad, sbw), (sw - 1 - pad, sbw)],
                fill=top_highlight,
                width=sbw,
            )
        img = Image.alpha_composite(img, hl)

    return img.resize((w, h), Image.Resampling.LANCZOS)


def generate_panels_and_dialogs() -> None:
    """Generate translucent frosted glass dialog and panel backgrounds."""
    # Main dialog background (Inventory, Settings, Pause, Chests)
    dialog = draw_glass_rect(
        size=(32, 32),
        radius=5,
        fill=GLASS_BG_PANEL,
        border=GLASS_BORDER_LIGHT,
        top_highlight=GLASS_BORDER_TOP,
    )
    save_tex(dialog, "dialog_background_opaque", nineslice=6)

    # Hollow dialog variants (used in some classic/pocket containers)
    for idx in range(1, 5):
        hollow = draw_glass_rect(
            size=(32, 32),
            radius=5,
            fill=(15, 23, 42, 130),
            border=GLASS_BORDER_LIGHT,
            top_highlight=GLASS_BORDER_TOP,
        )
        save_tex(hollow, f"dialog_background_hollow_{idx}", nineslice=6)

    # Custom GlassUI reusable panels
    glass_card = draw_glass_rect(
        size=(32, 32),
        radius=6,
        fill=(15, 23, 42, 152),
        border=(255, 255, 255, 95),
        top_highlight=(255, 255, 255, 165),
    )
    save_tex(glass_card, "glass_card", nineslice=7)

    glass_card_dark = draw_glass_rect(
        size=(32, 32),
        radius=6,
        fill=(8, 13, 26, 185),
        border=(125, 211, 252, 85),
        top_highlight=(255, 255, 255, 120),
    )
    save_tex(glass_card_dark, "glass_card_dark", nineslice=7)

    glass_pill = draw_glass_rect(
        size=(24, 24),
        radius=8,
        fill=(12, 19, 34, 155),
        border=(255, 255, 255, 80),
        top_highlight=(255, 255, 255, 135),
    )
    save_tex(glass_pill, "glass_pill", nineslice=8)

    # Accent divider bar (cyan gradient)
    accent = Image.new("RGBA", (32, 2), (0, 0, 0, 0))
    for x in range(32):
        # Fade at both edges
        t = math.sin((x / 31.0) * math.pi)
        a = int(220 * t)
        accent.putpixel((x, 0), (125, 211, 252, a))
        accent.putpixel((x, 1), (56, 189, 248, int(a * 0.6)))
    save_tex(accent, "glass_accent_line")

    # HUD tip / actionbar pill background
    hud_pill = draw_glass_rect(
        size=(24, 24),
        radius=6,
        fill=(12, 18, 32, 148),
        border=(255, 255, 255, 72),
        top_highlight=(255, 255, 255, 110),
    )
    save_tex(hud_pill, "hud_tip_text_background", nineslice=6)

    # Banner / tooltip popup background
    tooltip = draw_glass_rect(
        size=(24, 24),
        radius=4,
        fill=(10, 15, 28, 210),
        border=(125, 211, 252, 145),
        top_highlight=(255, 255, 255, 130),
    )
    save_tex(tooltip, "purpleBorder", nineslice=5)


def generate_buttons_and_controls() -> None:
    """Generate global buttons, tabs, toggles, sliders, scrollbars, and inputs."""
    # Standard Light Buttons (Start screen, Pause, Settings, Dialogs)
    btn_default = draw_glass_rect(
        size=(24, 24),
        radius=4,
        fill=(30, 41, 59, 150),
        border=(255, 255, 255, 92),
        top_highlight=(255, 255, 255, 145),
    )
    btn_hover = draw_glass_rect(
        size=(24, 24),
        radius=4,
        fill=(30, 64, 96, 185),
        border=GLASS_BORDER_CYAN,
        top_highlight=(224, 242, 254, 195),
        inner_glow=(56, 189, 248, 55),
    )
    btn_pressed = draw_glass_rect(
        size=(24, 24),
        radius=4,
        fill=(14, 116, 144, 205),
        border=(186, 230, 253, 240),
        top_highlight=(255, 255, 255, 110),
    )
    btn_locked = draw_glass_rect(
        size=(24, 24),
        radius=4,
        fill=GLASS_BG_LOCKED,
        border=(255, 255, 255, 35),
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

    # Dark Buttons
    btn_dark = draw_glass_rect(
        size=(24, 24),
        radius=4,
        fill=(15, 23, 42, 175),
        border=(255, 255, 255, 68),
        top_highlight=(255, 255, 255, 105),
    )
    btn_dark_hover = draw_glass_rect(
        size=(24, 24),
        radius=4,
        fill=(22, 48, 76, 195),
        border=GLASS_BORDER_CYAN,
        top_highlight=(186, 230, 253, 175),
    )
    btn_dark_pressed = draw_glass_rect(
        size=(24, 24),
        radius=4,
        fill=(12, 74, 110, 215),
        border=(125, 211, 252, 235),
    )
    save_tex(btn_dark, "button_borderless_dark", nineslice=5)
    save_tex(btn_dark_hover, "button_borderless_darkhover", nineslice=5)
    save_tex(btn_dark_pressed, "button_borderless_darkpressed", nineslice=5)
    save_tex(btn_dark_pressed, "button_borderless_darkpressednohover", nineslice=5)

    # Focus border (keyboard/controller navigation)
    focus = draw_glass_rect(
        size=(24, 24),
        radius=4,
        fill=(56, 189, 248, 22),
        border=(125, 211, 252, 240),
        border_width=2,
    )
    save_tex(focus, "focus_border_white", nineslice=5)

    # Text Edit Boxes (Chat input, World name, Search)
    edit_default = draw_glass_rect(
        size=(24, 24),
        radius=4,
        fill=(8, 13, 25, 190),
        border=(255, 255, 255, 72),
    )
    edit_hover = draw_glass_rect(
        size=(24, 24),
        radius=4,
        fill=(10, 20, 38, 205),
        border=GLASS_BORDER_CYAN,
    )
    save_tex(edit_default, "edit_box_indent", nineslice=5)
    save_tex(edit_hover, "edit_box_indent_hover", nineslice=5)

    # Tabs (Settings, Inventory Pocket, Play Screen)
    tab_back = draw_glass_rect(
        size=(24, 24),
        radius=4,
        fill=(15, 23, 42, 125),
        border=(255, 255, 255, 52),
    )
    tab_front = draw_glass_rect(
        size=(24, 24),
        radius=4,
        fill=(30, 58, 92, 185),
        border=GLASS_BORDER_CYAN,
        top_highlight=(224, 242, 254, 210),
    )
    for name in [
        "TabTopBack",
        "TabTopBackLeftMost",
        "TabTopBackRightMost",
        "TabLeftBack",
    ]:
        save_tex(tab_back, name, nineslice=5)
    for name in [
        "TabTopFront",
        "TabTopFrontLeftMost",
        "TabTopFrontRightMost",
        "TabLeftFront",
    ]:
        save_tex(tab_front, name, nineslice=5)

    # Scrollbars
    scroll_track = draw_glass_rect(
        size=(12, 12),
        radius=4,
        fill=(10, 15, 28, 110),
        border=(255, 255, 255, 35),
    )
    scroll_box = draw_glass_rect(
        size=(12, 12),
        radius=4,
        fill=(148, 163, 184, 165),
        border=(255, 255, 255, 140),
    )
    save_tex(scroll_track, "scroll_track", nineslice=4)
    save_tex(scroll_box, "scroll_box", nineslice=4)

    # Toggles (Modern pill switch 28x16)
    def make_toggle(on: bool, hover: bool) -> Image.Image:
        sw, sh = 28 * 4, 16 * 4
        img = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        track_fill = (14, 165, 233, 210) if on else (30, 41, 59, 175)
        border_col = (186, 230, 253, 235) if hover else (255, 255, 255, 110)
        draw.rounded_rectangle([2, 2, sw - 3, sh - 3], radius=sh // 2, fill=track_fill, outline=border_col, width=4)
        knob_r = sh // 2 - 10
        cx = (sw - sh // 2) if on else (sh // 2)
        cy = sh // 2
        draw.ellipse([cx - knob_r, cy - knob_r, cx + knob_r, cy + knob_r], fill=(248, 250, 252, 245))
        return img.resize((28, 16), Image.Resampling.LANCZOS)

    save_tex(make_toggle(True, False), "toggle_on")
    save_tex(make_toggle(True, True), "toggle_on_hover")
    save_tex(make_toggle(False, False), "toggle_off")
    save_tex(make_toggle(False, True), "toggle_off_hover")

    # Sliders
    slider_bg = draw_glass_rect(
        size=(16, 8),
        radius=3,
        fill=(15, 23, 42, 165),
        border=(255, 255, 255, 65),
    )
    slider_prog = draw_glass_rect(
        size=(16, 8),
        radius=3,
        fill=(56, 189, 248, 220),
        border=(186, 230, 253, 235),
    )
    slider_knob = draw_glass_rect(
        size=(12, 16),
        radius=4,
        fill=(240, 249, 255, 235),
        border=(125, 211, 252, 255),
    )
    slider_knob_hover = draw_glass_rect(
        size=(12, 16),
        radius=4,
        fill=(186, 230, 253, 250),
        border=(56, 189, 248, 255),
    )
    save_tex(slider_bg, "slider_background", nineslice=3)
    save_tex(slider_prog, "slider_progress", nineslice=3)
    save_tex(slider_knob, "slider_button_default", nineslice=3)
    save_tex(slider_knob_hover, "slider_button_hover", nineslice=3)
    save_tex(slider_knob_hover, "slider_button_pressed", nineslice=3)


def generate_container_slots() -> None:
    """Generate Inventory, Chest, Crafting, and Furnace glass slot textures."""
    slot_normal = draw_glass_rect(
        size=(18, 18),
        radius=3,
        fill=(12, 18, 32, 128),
        border=(255, 255, 255, 58),
    )
    slot_invert = draw_glass_rect(
        size=(18, 18),
        radius=3,
        fill=(56, 189, 248, 65),
        border=GLASS_BORDER_CYAN,
    )
    slot_lock = draw_glass_rect(
        size=(18, 18),
        radius=3,
        fill=(15, 23, 42, 75),
        border=(255, 255, 255, 28),
    )
    slot_red = draw_glass_rect(
        size=(18, 18),
        radius=3,
        fill=(153, 27, 27, 130),
        border=GLASS_BORDER_RED,
    )
    slot_highlight = draw_glass_rect(
        size=(18, 18),
        radius=3,
        fill=(125, 211, 252, 72),
        border=(224, 242, 254, 225),
    )

    for name in ["cell_image", "cell_image_normal", "item_cell"]:
        save_tex(slot_normal, name, nineslice=3)
    save_tex(slot_invert, "cell_image_invert", nineslice=3)
    save_tex(slot_lock, "cell_image_lock", nineslice=3)
    save_tex(slot_red, "cell_image_red", nineslice=3)
    save_tex(slot_highlight, "highlight_slot", nineslice=3)


def generate_hud_assets() -> None:
    """Generate Glassmorphism Hotbar, XP bar, Hearts, Armor, Hunger, and Crosshair."""
    # Hotbar slots (vanilla: hotbar_0..8 are 20x22, start/end caps are 1x22)
    for i in range(9):
        slot = Image.new("RGBA", (20, 22), (0, 0, 0, 0))
        d = ImageDraw.Draw(slot)
        # Translucent frosted glass background
        d.rectangle([0, 1, 19, 20], fill=(15, 23, 42, 138))
        # Subtle specular top edge & bottom border
        d.line([(0, 1), (19, 1)], fill=(255, 255, 255, 95))
        d.line([(0, 2), (19, 2)], fill=(255, 255, 255, 28))
        d.line([(0, 20), (19, 20)], fill=(255, 255, 255, 58))
        # Subtle divider between slots
        if i > 0:
            d.line([(0, 4), (0, 17)], fill=(255, 255, 255, 36))
        save_tex(slot, f"hotbar_{i}")

    cap = Image.new("RGBA", (1, 22), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cap)
    cd.line([(0, 2), (0, 19)], fill=(255, 255, 255, 95))
    save_tex(cap, "hotbar_start_cap")
    save_tex(cap, "hotbar_end_cap")

    # Selected hotbar slot (24x24 glowing cyan glass frame)
    selected = draw_glass_rect(
        size=(24, 24),
        radius=4,
        fill=(56, 189, 248, 52),
        border=(186, 230, 253, 245),
        top_highlight=(255, 255, 255, 255),
        inner_glow=(56, 189, 248, 125),
        border_width=1,
    )
    save_tex(selected, "selected_hotbar_slot")

    # XP Bar (182x5) - sleek translucent glass track + luminous cyan-mint fill
    xp_empty = Image.new("RGBA", (182, 5), (0, 0, 0, 0))
    xd = ImageDraw.Draw(xp_empty)
    xd.rounded_rectangle([0, 0, 181, 4], radius=2, fill=(15, 23, 42, 145), outline=(255, 255, 255, 75))
    save_tex(xp_empty, "experiencebarempty")

    xp_full = Image.new("RGBA", (182, 5), (0, 0, 0, 0))
    for x in range(182):
        t = x / 181.0
        r = int(56 * (1 - t) + 52 * t)
        g = int(189 * (1 - t) + 211 * t)
        b = int(248 * (1 - t) + 153 * t)
        for y in range(1, 4):
            alpha = 245 if y == 2 else 210
            xp_full.putpixel((x, y), (r, g, b, alpha))
    # Highlight top pixel of XP bar
    for x in range(1, 181):
        r, g, b, _ = xp_full.getpixel((x, 2))
        xp_full.putpixel((x, 1), (min(255, r + 55), min(255, g + 45), min(255, b + 35), 235))
    save_tex(xp_full, "experiencebarfull")

    # Minimal subtle XP nub (invisible / ultra subtle so bar looks sleek)
    xp_nub = Image.new("RGBA", (182, 5), (0, 0, 0, 0))
    save_tex(xp_nub, "experiencenub")

    # Crisp Modern Crosshair (16x16)
    cross = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    crd = ImageDraw.Draw(cross)
    # Soft dark outer halo for visibility on bright skies/snow
    halo = (15, 23, 42, 140)
    fg = (240, 249, 255, 230)
    # Horizontal & vertical arms with 2px center gap + 1px dot
    for x in [3, 4, 5, 10, 11, 12]:
        crd.point((x, 7), fill=halo)
        crd.point((x, 9), fill=halo)
        crd.point((x, 8), fill=fg)
    for y in [3, 4, 5, 10, 11, 12]:
        crd.point((7, y), fill=halo)
        crd.point((9, y), fill=halo)
        crd.point((8, y), fill=fg)
    crd.point((8, 8), fill=(125, 211, 252, 240))
    save_tex(cross, "cross_hair")

    # Crisp Glass-styled Hearts (9x9 pixel art with modern glossy palette)
    heart_shape = [
        "011000110",
        "111101111",
        "111111111",
        "111111111",
        "011111110",
        "001111100",
        "000111000",
        "000010000",
        "000000000",
    ]
    heart_inner = [
        "000000000",
        "011000110",
        "011111110",
        "011111110",
        "001111100",
        "000111000",
        "000010000",
        "000000000",
        "000000000",
    ]

    def build_heart(mode: str) -> Image.Image:
        img = Image.new("RGBA", (9, 9), (0, 0, 0, 0))
        for y in range(9):
            for x in range(9):
                if heart_shape[y][x] == "1":
                    if mode == "bg":
                        col = (15, 23, 42, 150) if heart_inner[y][x] == "1" else (255, 255, 255, 90)
                        img.putpixel((x, y), col)
                    elif heart_inner[y][x] == "1":
                        if mode == "half" and x >= 5:
                            continue
                        # Glossy rose-crimson heart
                        if (x, y) in [(2, 2), (2, 3)]:
                            img.putpixel((x, y), (254, 205, 211, 255))
                        elif y <= 3:
                            img.putpixel((x, y), (251, 113, 133, 255))
                        else:
                            img.putpixel((x, y), (225, 29, 72, 255))
        return img

    save_tex(build_heart("bg"), "heart_background")
    save_tex(build_heart("full"), "heart_new")
    save_tex(build_heart("half"), "heart_half")

    # Crisp Glass-styled Armor (9x9)
    armor_shape = [
        "011111110",
        "111111111",
        "111111111",
        "111111111",
        "111111111",
        "011111110",
        "001111100",
        "000111000",
        "000010000",
    ]
    armor_inner = [
        "000000000",
        "011111110",
        "011111110",
        "011111110",
        "011111110",
        "001111100",
        "000111000",
        "000010000",
        "000000000",
    ]

    def build_armor(mode: str) -> Image.Image:
        img = Image.new("RGBA", (9, 9), (0, 0, 0, 0))
        for y in range(9):
            for x in range(9):
                if armor_shape[y][x] == "1":
                    if mode == "empty":
                        col = (15, 23, 42, 130) if armor_inner[y][x] == "1" else (255, 255, 255, 75)
                        img.putpixel((x, y), col)
                    else:
                        if armor_inner[y][x] == "0":
                            img.putpixel((x, y), (186, 230, 253, 210))
                        else:
                            if mode == "half" and x >= 5:
                                img.putpixel((x, y), (15, 23, 42, 130))
                            elif x <= 3 and y <= 3:
                                img.putpixel((x, y), (224, 242, 254, 255))
                            else:
                                img.putpixel((x, y), (56, 189, 248, 255))
        return img

    save_tex(build_armor("empty"), "armor_empty")
    save_tex(build_armor("full"), "armor_full")
    save_tex(build_armor("half"), "armor_half")


def generate_pack_icon() -> None:
    """Generate a vibrant 256x256 Glassmorphism pack_icon.png."""
    w, h = 256, 256
    img = Image.new("RGBA", (w, h), (15, 23, 42, 255))

    # Rich sky-to-indigo Minecraft twilight gradient background
    for y in range(h):
        for x in range(w):
            tx = x / (w - 1)
            ty = y / (h - 1)
            r = int(12 + 26 * tx + 10 * ty)
            g = int(28 + 85 * (1 - ty) + 25 * tx)
            b = int(68 + 125 * (1 - ty * 0.5) + 40 * tx)
            img.putpixel((x, y), (min(255, r), min(255, g), min(255, b), 255))

    # Glowing bokeh orbs behind glass card
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([18, 18, 138, 138], fill=(56, 189, 248, 165))
    gd.ellipse([128, 118, 242, 232], fill=(99, 102, 241, 165))
    gd.ellipse([140, 20, 235, 115], fill=(52, 211, 153, 120))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=22))
    img = Image.alpha_composite(img, glow)

    # Frosted glass card in center
    card = draw_glass_rect(
        size=(192, 164),
        radius=24,
        fill=(15, 23, 42, 132),
        border=(255, 255, 255, 165),
        top_highlight=(255, 255, 255, 230),
        border_width=2,
        supersample=2,
    )
    img.alpha_composite(card, (32, 46))

    # Minimal UI wireframe elements inside the glass card
    ui_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ud = ImageDraw.Draw(ui_layer)
    # Header bar
    ud.rounded_rectangle([54, 68, 202, 86], radius=6, fill=(255, 255, 255, 55))
    ud.rounded_rectangle([54, 68, 120, 86], radius=6, fill=(125, 211, 252, 210))
    # 3 glass UI buttons
    ud.rounded_rectangle([54, 102, 202, 126], radius=7, fill=(56, 189, 248, 165), outline=(224, 242, 254, 220), width=2)
    ud.rounded_rectangle([54, 136, 124, 160], radius=7, fill=(255, 255, 255, 45), outline=(255, 255, 255, 120), width=2)
    ud.rounded_rectangle([132, 136, 202, 160], radius=7, fill=(255, 255, 255, 45), outline=(255, 255, 255, 120), width=2)
    # Mini hotbar at bottom of card
    for i in range(5):
        x0 = 56 + i * 29
        is_sel = i == 2
        ud.rounded_rectangle(
            [x0, 174, x0 + 24, 196],
            radius=5,
            fill=(56, 189, 248, 140) if is_sel else (15, 23, 42, 130),
            outline=(224, 242, 254, 245) if is_sel else (255, 255, 255, 95),
            width=2 if is_sel else 1,
        )
    img = Image.alpha_composite(img, ui_layer)
    img.save(PACK_DIR / "pack_icon.png", "PNG")


def main() -> None:
    ensure_dirs()
    generate_panels_and_dialogs()
    generate_buttons_and_controls()
    generate_container_slots()
    generate_hud_assets()
    generate_pack_icon()
    png_count = len(list(UI_TEX_DIR.glob("*.png")))
    json_count = len(list(UI_TEX_DIR.glob("*.json")))
    print(f"Generated {png_count} UI PNG textures, {json_count} 9-slice JSON files, and pack_icon.png.")


if __name__ == "__main__":
    main()
