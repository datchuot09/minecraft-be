# PixelRPG — Dark Fantasy & Medieval Gold UI/UX cho Minecraft Bedrock Edition

Resource Pack thay đổi toàn diện **UI/UX** cho **Minecraft Bedrock Edition (1.20+ / 1.21+)** theo phong cách **16-bit Pixel RPG Dark Fantasy / Medieval Gold** (nền đá hầm ngục & gỗ tối, viền vàng đồng đinh tán sắc nét, không mờ nhòe) — tối ưu đồng thời cho cả **Mobile (Android / iOS - Pocket UI)** và **PC (Windows - Classic UI)**.

![PixelRPG — Dark Fantasy UI/UX Preview](preview/pixelrpg_preview.png)

## Tính năng nổi bật

- **Nghệ thuật Pixel Art 16-bit chuẩn sắc nét (Nearest-Neighbor)**:
  - Khung hộp thoại đá tối có vân pixel nhẹ, viền vàng cổ điển 3D (bevel) cùng 4 đinh tán vàng góc.
  - Bảng màu chữ trắng ngà giấy da (`Parchment Ivory`), tiêu đề vàng kim (`Medieval Gold`) và số level xanh ngọc lục bảo (`Emerald`).
- **3 chế độ hiển thị (Subpacks)** có thể chuyển trực tiếp trong game (biểu tượng bánh răng ở mục Resource Packs):
  1. **Dark Fantasy Gold** *(Mặc định)*: Nền đá/gỗ tối cổ điển (`96%`), sắc nét và dịu mắt.
  2. **Dungeon Translucent**: Nền bán trong suốt (`80%`) giúp vẫn nhìn thấy thế giới phía sau.
  3. **Obsidian Deep**: Nền tối sâu (`100%`) tương phản tối đa cho hầm ngục & ban đêm.
- **HUD MMORPG chuẩn phong cách ảnh mẫu**:
  - **Khung Slate-Blue Steel & Viền Vàng Đồng Cổ**: Áp dụng đồng bộ cho Chat Box (góc dưới trái), Bảng Nhiệm Vụ / Scoreboard (`scoreboard.json`), Thông báo Actionbar/Toast, Bảng Tọa Độ (góc dưới phải) và Khung Chân Dung (`rpg_portrait_frame`) bọc Paper Doll 3D ở góc trên trái.
  - **Biểu tượng Giáp, Tim & Đùi Gà Pixel sắc nét**: Áo giáp sắt hiệp sĩ, tim đỏ ruby đổ bóng, đùi gà nướng chi tiết.
  - **Thanh Kinh Nghiệm (XP Bar)**: Thanh xanh lá ngọc chia 10 đốt rõ nét bọc đầu vàng đồng.
  - **Hotbar & Ô chứa đồ Đá Thép**: Ô đá thép chìm 3D với khung chọn bạc-vàng nổi bật (`selected_hotbar_slot`, `highlight_slot`).
- **Hệ thống Global UI đồng bộ**: Nút gỗ tối / sắt đen vát cạnh 3D, tab sách trung cổ, công tắc đá quý (ngọc lục bảo ON / hồng ngọc OFF), thanh trượt vàng nóng chảy và tooltip viền vàng kép.

## Cấu trúc dự án

```text
minecraft-be/
├── pack/                     # Mã nguồn Resource Pack PixelRPG v2.0
│   ├── manifest.json         # Khai báo pack & 3 subpacks RPG
│   ├── pack_icon.png         # Biểu tượng khiên Pixel RPG 256x256
│   ├── subpacks/             # 3 preset: dark_fantasy_gold, dungeon_translucent, obsidian_deep
│   ├── texts/                # Bản địa hóa Tiếng Việt (vi_VN) & Tiếng Anh (en_US)
│   ├── textures/ui/          # 77 texture Pixel Art PNG + 47 file 9-slice JSON
│   └── ui/                   # Hệ thống JSON UI (HUD, Start, Pause, Inventory, Chest, Crafting, Furnace, Settings)
├── preview/
│   └── pixelrpg_preview.png  # Ảnh xem trước UI dựng từ texture thật
├── scripts/
│   ├── generate_assets.py    # Script sinh toàn bộ texture Pixel RPG, 9-slice JSON & pack_icon.png
│   ├── build_mcpack.py       # Script kiểm tra hợp lệ JSON & đóng gói dist/PixelRPG-Bedrock.mcpack
│   └── render_preview.py     # Script dựng ảnh xem trước preview/pixelrpg_preview.png
└── dist/
    └── PixelRPG-Bedrock.mcpack
```

## Cách cài đặt vào Minecraft BE

1. Tải file **`dist/PixelRPG-Bedrock.mcpack`**.
2. **Trên Windows / Android / iOS**:
   - Chạm hoặc nhấp đúp trực tiếp vào file `PixelRPG-Bedrock.mcpack` để mở bằng Minecraft.
   - Hoặc copy thư mục `pack/` vào thư mục `resource_packs/PixelRPG/` của Minecraft.
3. Trong Minecraft: vào **Settings → Global Resources → My Packs → kích hoạt `PixelRPG — Dark Fantasy UI/UX`**.
4. *(Tùy chọn)* Nhấn biểu tượng **bánh răng (Settings)** trên pack trong mục *Active* để chọn giữa 3 chế độ: **Dark Fantasy Gold**, **Dungeon Translucent**, hoặc **Obsidian Deep**.

## Tùy biến & đóng gói lại

```bash
# 1. Sinh lại toàn bộ texture Pixel RPG, 9-slice JSON và pack_icon.png
python3 scripts/generate_assets.py

# 2. Kiểm tra lỗi JSON & đóng gói dist/PixelRPG-Bedrock.mcpack
python3 scripts/build_mcpack.py

# 3. Dựng lại ảnh xem trước UI
python3 scripts/render_preview.py
```
