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


def draw_corner_glow_slot(
    size: tuple[int, int],
    radius: int,
    fill: tuple[int, int, int, int],
    border: tuple[int, int, int, int],
    corner_tl: tuple[int, int, int, int],
    corner_br: tuple[int, int, int, int],
    aurora_border: bool = False,
    supersample: int = 4,
) -> Image.Image:
    """Draw a translucent glass slot with luminous 4-corner Sci-Fi glow brackets."""
    w, h = size
    sw, sh = w * supersample, h * supersample
    sr = radius * supersample
    sbw = supersample

    img = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Frosted dark glass fill
    draw.rounded_rectangle([0, 0, sw - 1, sh - 1], radius=sr, fill=fill)

    # Subtle diagonal glass sheen
    sheen = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sheen)
    for y in range(sh // 2):
        a = int(26 * (1.0 - y / max(1, sh // 2)) ** 1.5)
        sd.line([(0, y), (sw, y)], fill=(255, 255, 255, a))
    mask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, sw - 1, sh - 1], radius=sr, fill=255)
    sheen.putalpha(Image.composite(sheen.split()[3], Image.new("L", (sw, sh), 0), mask))
    img = Image.alpha_composite(img, sheen)

    # Base border (solid or Aurora Cyan->Purple gradient)
    if aurora_border:
        grad = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        for y in range(sh):
            for x in range(sw):
                t = (x / max(1, sw - 1) + y / max(1, sh - 1)) * 0.5
                r = int(34 * (1 - t) + 192 * t)
                g = int(211 * (1 - t) + 132 * t)
                b = int(238 * (1 - t) + 252 * t)
                grad.putpixel((x, y), (r, g, b, 245))
        bmask = Image.new("L", (sw, sh), 0)
        ImageDraw.Draw(bmask).rounded_rectangle([0, 0, sw - 1, sh - 1], radius=sr, outline=255, width=sbw * 2)
        grad.putalpha(Image.composite(grad.split()[3], Image.new("L", (sw, sh), 0), bmask))
        img = Image.alpha_composite(img, grad)
    else:
        bl = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        ImageDraw.Draw(bl).rounded_rectangle([0, 0, sw - 1, sh - 1], radius=sr, outline=border, width=sbw)
        img = Image.alpha_composite(img, bl)

    # 4-Corner luminous L-brackets (Corner-Glow Glass signature)
    cl = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cl)
    arm = max(sbw * 3, int(min(sw, sh) * 0.24))
    inset = sbw
    bw = max(sbw, int(sbw * 1.4))

    # Top-left (Cyan)
    cd.line([(inset, inset), (inset + arm, inset)], fill=corner_tl, width=bw)
    cd.line([(inset, inset), (inset, inset + arm)], fill=corner_tl, width=bw)
    # Top-right (Cyan-Indigo blend)
    c_mid = (
        (corner_tl[0] + corner_br[0]) // 2,
        (corner_tl[1] + corner_br[1]) // 2,
        (corner_tl[2] + corner_br[2]) // 2,
        min(255, (corner_tl[3] + corner_br[3]) // 2),
    )
    cd.line([(sw - 1 - inset - arm, inset), (sw - 1 - inset, inset)], fill=c_mid, width=bw)
    cd.line([(sw - 1 - inset, inset), (sw - 1 - inset, inset + arm)], fill=c_mid, width=bw)
    # Bottom-left (Cyan-Indigo blend)
    cd.line([(inset, sh - 1 - inset), (inset + arm, sh - 1 - inset)], fill=c_mid, width=bw)
    cd.line([(inset, sh - 1 - inset - arm), (inset, sh - 1 - inset)], fill=c_mid, width=bw)
    # Bottom-right (Neon Purple)
    cd.line([(sw - 1 - inset - arm, sh - 1 - inset), (sw - 1 - inset, sh - 1 - inset)], fill=corner_br, width=bw)
    cd.line([(sw - 1 - inset, sh - 1 - inset - arm), (sw - 1 - inset, sh - 1 - inset)], fill=corner_br, width=bw)

    img = Image.alpha_composite(img, cl)
    return img.resize((w, h), Image.Resampling.LANCZOS)


def generate_container_slots() -> None:
    """Generate Corner-Glow Glass Inventory, Chest, Crafting, and Furnace slots."""
    slot_normal = draw_corner_glow_slot(
        size=(24, 24),
        radius=4,
        fill=(10, 16, 30, 138),
        border=(255, 255, 255, 42),
        corner_tl=(125, 211, 252, 165),
        corner_br=(192, 132, 252, 155),
    )
    slot_invert = draw_corner_glow_slot(
        size=(24, 24),
        radius=4,
        fill=(45, 35, 85, 115),
        border=(125, 211, 252, 200),
        corner_tl=(56, 189, 248, 250),
        corner_br=(216, 180, 254, 250),
        aurora_border=True,
    )
    slot_lock = draw_corner_glow_slot(
        size=(24, 24),
        radius=4,
        fill=(15, 23, 42, 72),
        border=(255, 255, 255, 22),
        corner_tl=(148, 163, 184, 70),
        corner_br=(148, 163, 184, 70),
    )
    slot_red = draw_corner_glow_slot(
        size=(24, 24),
        radius=4,
        fill=(127, 29, 29, 135),
        border=GLASS_BORDER_RED,
        corner_tl=(254, 202, 202, 240),
        corner_br=(248, 113, 113, 240),
    )
    slot_highlight = draw_corner_glow_slot(
        size=(24, 24),
        radius=4,
        fill=(56, 189, 248, 52),
        border=(186, 230, 253, 240),
        corner_tl=(186, 230, 253, 255),
        corner_br=(233, 213, 255, 255),
        aurora_border=True,
    )

    for name in ["cell_image", "cell_image_normal", "item_cell"]:
        save_tex(slot_normal, name, nineslice=5)
    save_tex(slot_invert, "cell_image_invert", nineslice=5)
    save_tex(slot_lock, "cell_image_lock", nineslice=5)
    save_tex(slot_red, "cell_image_red", nineslice=5)
    save_tex(slot_highlight, "highlight_slot", nineslice=5)


def draw_neon_segment(
    mode: str,
    color_main: tuple[int, int, int],
    color_core: tuple[int, int, int],
    slant_right: bool = True,
    size: int = 36,
) -> Image.Image:
    """
    Draw a 4x HD (36x36 -> renders cleanly into 9x9 logical HUD slot)
    Sci-Fi Neon Energy Segment for Health, Armor, or Hunger.
    mode: 'bg' (empty glass pod), 'full' (lit neon energy cell), 'half' (half-lit cell).
    """
    s = size * 2  # 72x72 supersampled
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))

    # Slanted parallelogram coordinates (futuristic energy cell)
    slant = 12 if slant_right else -12
    pad_y = 14
    pad_x = 10
    if slant_right:
        outer = [
            (pad_x + slant, pad_y),
            (s - pad_x, pad_y),
            (s - pad_x - slant, s - pad_y),
            (pad_x, s - pad_y),
        ]
        inner = [
            (pad_x + slant + 5, pad_y + 6),
            (s - pad_x - 6, pad_y + 6),
            (s - pad_x - slant - 5, s - pad_y - 6),
            (pad_x + 6, s - pad_y - 6),
        ]
    else:
        outer = [
            (pad_x, pad_y),
            (s - pad_x + slant, pad_y),
            (s - pad_x, s - pad_y),
            (pad_x - slant, s - pad_y),
        ]
        inner = [
            (pad_x + 6, pad_y + 6),
            (s - pad_x + slant - 5, pad_y + 6),
            (s - pad_x - 6, s - pad_y - 6),
            (pad_x - slant + 5, s - pad_y - 6),
        ]

    if mode == "bg":
        draw = ImageDraw.Draw(img)
        draw.polygon(outer, fill=(10, 16, 30, 168), outline=(255, 255, 255, 85))
        # Subtle inner cavity
        draw.polygon(inner, fill=(6, 10, 20, 130))
        return img.resize((size, size), Image.Resampling.LANCZOS)

    # Outer neon bloom
    glow = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.polygon(outer, fill=(color_main[0], color_main[1], color_main[2], 145))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=6))

    # Solid neon core cell
    cell = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cell)
    cd.polygon(outer, fill=(color_main[0], color_main[1], color_main[2], 235), outline=(255, 255, 255, 210))
    cd.polygon(inner, fill=(color_core[0], color_core[1], color_core[2], 245))

    # Glossy top highlight strip inside the energy cell
    mid_y = (pad_y + 6 + s - pad_y - 6) // 2
    cd.line([(inner[0][0] + 4, pad_y + 10), (inner[1][0] - 4, pad_y + 10)], fill=(255, 255, 255, 220), width=4)
    cd.line([(inner[0][0] + 2, mid_y), (inner[1][0] - 8, mid_y)], fill=(255, 255, 255, 70), width=2)

    combined = Image.alpha_composite(glow, cell)

    if mode == "half":
        # Keep lit half (left half for Health/Armor, right half for Hunger)
        mask = Image.new("L", (s, s), 0)
        md = ImageDraw.Draw(mask)
        if slant_right:
            md.rectangle([0, 0, s // 2, s], fill=255)
        else:
            md.rectangle([s // 2, 0, s, s], fill=255)
        empty = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        combined = Image.composite(combined, empty, mask)

    return combined.resize((size, size), Image.Resampling.LANCZOS)


def generate_hud_assets() -> None:
    """Generate Corner-Glow Glass Hotbar, Aurora XP Tube, Neon Segment Health/Armor/Hunger, and Crosshair."""
    # Hotbar slots (2x HD: 40x44, vanilla aspect 20x22) with Corner-Glow Glass aesthetic
    for i in range(9):
        slot = Image.new("RGBA", (40, 44), (0, 0, 0, 0))
        d = ImageDraw.Draw(slot)
        # Deep frosted glass dock
        d.rectangle([0, 2, 39, 41], fill=(10, 16, 32, 152))
        # Subtle Aurora-tinted top specular edge
        t = i / 8.0
        top_r = int(125 * (1 - t) + 192 * t)
        top_g = int(211 * (1 - t) + 132 * t)
        top_b = int(252 * (1 - t) + 252 * t)
        d.line([(0, 2), (39, 2)], fill=(top_r, top_g, top_b, 145), width=2)
        d.line([(0, 4), (39, 4)], fill=(255, 255, 255, 34), width=1)
        d.line([(0, 41), (39, 41)], fill=(255, 255, 255, 65), width=1)
        # Corner-glow micro ticks inside each slot
        d.line([(3, 6), (8, 6)], fill=(125, 211, 252, 110), width=1)
        d.line([(3, 6), (3, 11)], fill=(125, 211, 252, 110), width=1)
        d.line([(31, 37), (36, 37)], fill=(192, 132, 252, 110), width=1)
        d.line([(36, 32), (36, 37)], fill=(192, 132, 252, 110), width=1)
        # Crisp divider between slots
        if i > 0:
            d.line([(0, 8), (0, 35)], fill=(255, 255, 255, 42), width=1)
        save_tex(slot, f"hotbar_{i}")

    cap = Image.new("RGBA", (2, 44), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cap)
    cd.rectangle([0, 3, 1, 40], fill=(125, 211, 252, 135))
    save_tex(cap, "hotbar_start_cap")
    cap_end = Image.new("RGBA", (2, 44), (0, 0, 0, 0))
    ImageDraw.Draw(cap_end).rectangle([0, 3, 1, 40], fill=(192, 132, 252, 135))
    save_tex(cap_end, "hotbar_end_cap")

    # Selected hotbar slot (48x48 2x HD — Aurora Cyan->Purple Corner-Glow Frame)
    selected = draw_corner_glow_slot(
        size=(48, 48),
        radius=8,
        fill=(56, 189, 248, 48),
        border=(186, 230, 253, 250),
        corner_tl=(186, 230, 253, 255),
        corner_br=(233, 213, 255, 255),
        aurora_border=True,
        supersample=2,
    )
    save_tex(selected, "selected_hotbar_slot")

    # Aurora Neon Tube XP Bar (364x10 — 2x HD of vanilla 182x5)
    xp_w, xp_h = 364, 10
    xp_empty = Image.new("RGBA", (xp_w, xp_h), (0, 0, 0, 0))
    xd = ImageDraw.Draw(xp_empty)
    xd.rounded_rectangle([0, 0, xp_w - 1, xp_h - 1], radius=5, fill=(10, 16, 30, 170), outline=(255, 255, 255, 92), width=1)
    # Subtle glass tube inner reflection
    xd.line([(6, 2), (xp_w - 7, 2)], fill=(255, 255, 255, 42), width=1)
    save_tex(xp_empty, "experiencebarempty")

    xp_full = Image.new("RGBA", (xp_w, xp_h), (0, 0, 0, 0))
    for x in range(xp_w):
        t = x / max(1, xp_w - 1)
        # Aurora gradient: Cyan (#22D3EE) -> Indigo (#6366F1) -> Neon Purple (#C084FC)
        if t < 0.5:
            k = t * 2.0
            r = int(34 * (1 - k) + 99 * k)
            g = int(211 * (1 - k) + 102 * k)
            b = int(238 * (1 - k) + 241 * k)
        else:
            k = (t - 0.5) * 2.0
            r = int(99 * (1 - k) + 192 * k)
            g = int(102 * (1 - k) + 132 * k)
            b = int(241 * (1 - k) + 252 * k)
        for y in range(1, xp_h - 1):
            if y == 2:
                # Luminous white-tinted neon core highlight
                xp_full.putpixel((x, y), (min(255, r + 95), min(255, g + 85), min(255, b + 65), 255))
            elif y in (3, 4, 5):
                xp_full.putpixel((x, y), (min(255, r + 35), min(255, g + 25), min(255, b + 20), 250))
            else:
                xp_full.putpixel((x, y), (r, g, b, 215))
    # Clip XP fill to rounded pill shape
    xp_mask = Image.new("L", (xp_w, xp_h), 0)
    ImageDraw.Draw(xp_mask).rounded_rectangle([1, 1, xp_w - 2, xp_h - 2], radius=4, fill=255)
    xp_full.putalpha(Image.composite(xp_full.split()[3], Image.new("L", (xp_w, xp_h), 0), xp_mask))
    save_tex(xp_full, "experiencebarfull")

    # Subtle glowing segment notches for XP nub
    xp_nub = Image.new("RGBA", (xp_w, xp_h), (0, 0, 0, 0))
    nd = ImageDraw.Draw(xp_nub)
    for seg in range(1, 10):
        sx = int(xp_w * (seg / 10.0))
        nd.line([(sx, 2), (sx, xp_h - 3)], fill=(255, 255, 255, 48), width=1)
    save_tex(xp_nub, "experiencenub")

    # Crisp Aurora Crosshair (16x16)
    cross = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    crd = ImageDraw.Draw(cross)
    halo = (10, 16, 30, 155)
    fg = (240, 249, 255, 235)
    for x in [3, 4, 5, 10, 11, 12]:
        crd.point((x, 7), fill=halo)
        crd.point((x, 9), fill=halo)
        crd.point((x, 8), fill=fg)
    for y in [3, 4, 5, 10, 11, 12]:
        crd.point((7, y), fill=halo)
        crd.point((9, y), fill=halo)
        crd.point((8, y), fill=fg)
    crd.point((8, 8), fill=(192, 132, 252, 255))
    save_tex(cross, "cross_hair")

    # Sci-Fi Neon Segment HEALTH (Crimson-Rose Neon, slant right)
    save_tex(draw_neon_segment("bg", (255, 46, 99), (255, 138, 168), slant_right=True), "heart_background")
    save_tex(draw_neon_segment("full", (255, 46, 99), (255, 150, 178), slant_right=True), "heart_new")
    save_tex(draw_neon_segment("half", (255, 46, 99), (255, 150, 178), slant_right=True), "heart_half")

    # Sci-Fi Neon Segment ARMOR (Electric Cyan Neon, slant right)
    save_tex(draw_neon_segment("bg", (0, 212, 255), (186, 230, 253), slant_right=True), "armor_empty")
    save_tex(draw_neon_segment("full", (14, 195, 255), (186, 240, 255), slant_right=True), "armor_full")
    save_tex(draw_neon_segment("half", (14, 195, 255), (186, 240, 255), slant_right=True), "armor_half")

    # Sci-Fi Neon Segment HUNGER (Amber-Gold Neon, mirrored slant left for HUD symmetry!)
    save_tex(draw_neon_segment("bg", (255, 159, 28), (253, 230, 138), slant_right=False), "hunger_background")
    save_tex(draw_neon_segment("full", (255, 159, 28), (254, 240, 138), slant_right=False), "hunger_full")
    save_tex(draw_neon_segment("half", (255, 159, 28), (254, 240, 138), slant_right=False), "hunger_half")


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
