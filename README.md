# GlassUI — Glassmorphism UI/UX Resource Pack cho Minecraft Bedrock Edition

Resource Pack thay đổi toàn diện **UI/UX** cho **Minecraft Bedrock Edition (1.20+ / 1.21+)** theo phong cách **Trong suốt / Glassmorphism** — tối ưu đồng thời cho cả **Mobile (Android / iOS - Pocket UI)** và **PC (Windows - Classic UI)**.

![GlassUI — Glassmorphism UI/UX Preview](preview/glassui_preview.png)

## Tính năng nổi bật

- **Phong cách Glassmorphism đồng bộ toàn hệ thống**:
  - Nền kính mờ bán trong suốt có viền sáng sắc nét và ánh highlight cạnh trên, giúp bạn vẫn nhìn xuyên được thế giới Minecraft phía sau khi mở menu hoặc rương đồ.
  - Bảng màu chữ trắng sáng & xanh cyan (`_global_variables.json`) đảm bảo độ tương phản và dễ đọc tuyệt đối trên nền kính tối.
- **3 chế độ độ trong suốt (Subpacks)** có thể đổi trực tiếp trong game (biểu tượng bánh răng ở mục Resource Packs):
  1. **Crystal Frosted Glass** *(Mặc định)*: Cân bằng hoàn hảo giữa độ trong suốt và độ dễ đọc.
  2. **Dark Smoked Glass**: Kính khói tối, độ tương phản cao (phù hợp khi chơi ban ngày/vùng tuyết sáng).
  3. **Ultra Clear Glass**: Siêu trong suốt, tối ưu tầm nhìn thế giới khi mở Pause/Inventory/Chat.
- **HUD trong game được làm mới hoàn toàn (Neon Sci-Fi + Aurora)**:
  - **Máu, Giáp & Đói dạng Neon Sci-Fi Segments (4x HD)**: Các vạch năng lượng nghiêng phát sáng đối xứng (Máu đỏ hồng neon, Giáp xanh cyan, Đói hổ phách vàng) thay thế hoàn toàn biểu tượng cổ điển.
  - **Thanh XP dạng ống phát sáng Aurora (2x HD)**: Gradient **Xanh Cyan → Chàm → Tím Neon** có vạch chia mức tinh tế và số level ánh tím lavender.
  - **Ô chứa đồ & Hotbar kiểu Corner-Glow Glass**: Nền kính mờ sâu có 4 góc sáng chữ L (Cyan → Tím) và khung chọn/hover viền gradient Aurora nổi bật (`selected_hotbar_slot`, `highlight_slot`).
  - **Khung Chat, Crosshair & Tọa độ (Coordinates)** dạng thẻ kính bo tròn (`glass_pill` / `glass_card`) dễ đọc trên mọi loại địa hình.
- **Màn hình chính, Menu tạm dừng, Kho đồ & Cài đặt**:
  - **Start Screen**: Thẻ menu kính nổi trên nền panorama 3D cùng dải ánh sáng cyan và badge phiên bản.
  - **Pause Screen**: Nền mờ nhẹ giữ nguyên tầm nhìn thế giới phía sau.
  - **Inventory / Chest / Crafting / Furnace / Settings**: Hỗ trợ cả **Classic UI (PC)** lẫn **Pocket UI (Mobile)**, ô đồ kính mờ với hiệu ứng hover xanh cyan (`highlight_slot`).
- **Hệ thống Global UI**: Nút bấm (default / hover / pressed / locked), thanh cuộn, thanh trượt (slider), công tắc (pill toggle), ô nhập văn bản và tab chuyển trang đều được thiết kế lại đồng bộ với 9-slice chuẩn xác.

## Cấu trúc dự án

```text
minecraft-be/
├── pack/                     # Mã nguồn Resource Pack
│   ├── manifest.json         # Khai báo pack & 3 subpacks
│   ├── pack_icon.png         # Biểu tượng pack 256x256
│   ├── subpacks/             # 3 preset độ trong suốt (crystal_frosted, dark_smoked, ultra_clear)
│   ├── texts/                # Bản địa hóa Tiếng Việt (vi_VN) & Tiếng Anh (en_US)
│   ├── textures/ui/          # 74 texture PNG + 47 file 9-slice JSON
│   └── ui/                   # Hệ thống JSON UI (HUD, Start, Pause, Inventory, Chest, Crafting, Furnace, Settings)
├── scripts/
│   ├── generate_assets.py    # Script sinh toàn bộ texture PNG, 9-slice JSON & pack_icon.png
│   └── build_mcpack.py       # Script kiểm tra hợp lệ JSON & đóng gói file .mcpack
└── dist/
    └── GlassUI-Bedrock.mcpack
```

## Cách cài đặt vào Minecraft BE

1. Tải file **`dist/GlassUI-Bedrock.mcpack`**.
2. **Trên Windows / Android / iOS**:
   - Chạm hoặc nhấp đúp trực tiếp vào file `GlassUI-Bedrock.mcpack` để mở bằng Minecraft.
   - Hoặc copy thư mục `pack/` vào thư mục `resource_packs/GlassUI/` của Minecraft.
3. Trong Minecraft: vào **Settings → Global Resources → My Packs → kích hoạt `GlassUI — Glassmorphism UI/UX`**.
4. *(Tùy chọn)* Nhấn biểu tượng **bánh răng (Settings)** trên pack trong mục *Active* để kéo thanh chọn giữa 3 chế độ kính: **Ultra Clear**, **Dark Smoked**, hoặc **Crystal Frosted**.

## Tùy biến & đóng gói lại (dành cho developer)

Nếu bạn muốn chỉnh màu sắc, độ mờ hoặc thay đổi texture:

```bash
# 1. Sinh lại toàn bộ texture PNG, 9-slice JSON và pack_icon.png
python3 scripts/generate_assets.py

# 2. Kiểm tra lỗi JSON & đóng gói lại dist/GlassUI-Bedrock.mcpack
python3 scripts/build_mcpack.py
```
