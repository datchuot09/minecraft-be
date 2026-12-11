#!/usr/bin/env python3
"""
Validator and .mcpack packager for GlassUI Minecraft Bedrock Resource Pack.
"""

import json
import sys
import uuid
import zipfile
from pathlib import Path
from PIL import Image

ROOT_DIR = Path(__file__).resolve().parent.parent
PACK_DIR = ROOT_DIR / "pack"
DIST_DIR = ROOT_DIR / "dist"
OUTPUT_FILE = DIST_DIR / "PixelRPG-Bedrock.mcpack"


def validate_pack() -> list[str]:
    errors: list[str] = []

    manifest_path = PACK_DIR / "manifest.json"
    if not manifest_path.exists():
        return ["Missing pack/manifest.json"]

    # 1. Validate all JSON files parse cleanly
    json_files = sorted(PACK_DIR.rglob("*.json"))
    parsed_json: dict[Path, object] = {}
    for jf in json_files:
        try:
            parsed_json[jf] = json.loads(jf.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in {jf.relative_to(ROOT_DIR)}: {exc}")

    # 2. Validate manifest.json structure and UUIDs
    manifest = parsed_json.get(manifest_path)
    if isinstance(manifest, dict):
        if manifest.get("format_version") != 2:
            errors.append("manifest.json: format_version must be 2")
        header = manifest.get("header", {})
        modules = manifest.get("modules", [])
        seen_uuids: set[str] = set()
        for label, uid in [("header.uuid", header.get("uuid"))] + [
            (f"modules[{i}].uuid", m.get("uuid")) for i, m in enumerate(modules)
        ]:
            try:
                uuid.UUID(str(uid))
            except ValueError:
                errors.append(f"manifest.json: invalid UUID for {label}: {uid}")
            if uid in seen_uuids:
                errors.append(f"manifest.json: duplicate UUID {uid}")
            seen_uuids.add(str(uid))

        for subpack in manifest.get("subpacks", []):
            folder = PACK_DIR / "subpacks" / subpack.get("folder_name", "")
            if not folder.is_dir():
                errors.append(f"manifest.json: missing subpack folder {folder.relative_to(ROOT_DIR)}")

    # 3. Validate _ui_defs.json references
    ui_defs_path = PACK_DIR / "ui" / "_ui_defs.json"
    ui_defs = parsed_json.get(ui_defs_path)
    if isinstance(ui_defs, dict):
        for rel in ui_defs.get("ui_defs", []):
            if not (PACK_DIR / rel).exists():
                errors.append(f"_ui_defs.json references missing file: {rel}")

    # 4. Validate 9-slice metadata matches PNG dimensions
    ui_tex_dir = PACK_DIR / "textures" / "ui"
    for meta_path in sorted(ui_tex_dir.glob("*.json")):
        png_path = meta_path.with_suffix(".png")
        if not png_path.exists():
            errors.append(f"9-slice JSON without PNG: {meta_path.relative_to(ROOT_DIR)}")
            continue
        meta = parsed_json.get(meta_path)
        if isinstance(meta, dict) and "base_size" in meta:
            with Image.open(png_path) as im:
                if list(im.size) != meta["base_size"]:
                    errors.append(
                        f"base_size mismatch in {meta_path.name}: "
                        f"JSON={meta['base_size']} vs PNG={list(im.size)}"
                    )

    # 5. Ensure pack_icon.png exists
    if not (PACK_DIR / "pack_icon.png").exists():
        errors.append("Missing pack/pack_icon.png")

    return errors


def build_mcpack() -> None:
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUTPUT_FILE, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for file_path in sorted(PACK_DIR.rglob("*")):
            if file_path.is_file():
                arcname = file_path.relative_to(PACK_DIR).as_posix()
                zf.write(file_path, arcname)


def main() -> int:
    errors = validate_pack()
    if errors:
        print("Validation FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1

    build_mcpack()
    size_kb = OUTPUT_FILE.stat().st_size / 1024
    file_count = sum(1 for p in PACK_DIR.rglob("*") if p.is_file())
    print(f"Validation PASSED ({file_count} files).")
    print(f"Built {OUTPUT_FILE.relative_to(ROOT_DIR)} ({size_kb:.1f} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
