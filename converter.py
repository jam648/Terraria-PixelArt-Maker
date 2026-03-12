import json
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont
import csv
import os
import io


class TerrariaConverter:
    def __init__(self, palette_path="terraria_palette.json"):
        self.palette_data = []
        self.id_map = {}
        if os.path.exists(palette_path):
            with open(palette_path, "r", encoding="utf-8") as f:
                self.palette_data = json.load(f)
                self.id_map = {item["id"]: item for item in self.palette_data}
        else:
            print(f"Warning: Palette file not found at {palette_path}")

    def convert(
        self,
        input_image_path_or_obj,
        target_width=256,
        max_colors=40,
        enhance_contrast=1.0,
        enhance_saturation=1.0,
        use_dithering=True,
        alpha_threshold=128,
    ):

        try:
            img_original = Image.open(input_image_path_or_obj).convert("RGBA")
        except Exception as e:
            return {"error": str(e)}

        w_percent = target_width / float(img_original.size[0])
        h_size = int((float(img_original.size[1]) * float(w_percent)))
        img_resized = img_original.resize(
            (target_width, h_size), Image.Resampling.LANCZOS
        )

        alpha_channel = img_resized.split()[3]

        img_rgb = Image.new("RGB", img_resized.size, (0, 0, 0))
        img_rgb.paste(img_resized, mask=img_resized.split()[3])

        if enhance_contrast != 1.0:
            img_rgb = ImageEnhance.Contrast(img_rgb).enhance(enhance_contrast)
        if enhance_saturation != 1.0:
            img_rgb = ImageEnhance.Color(img_rgb).enhance(enhance_saturation)

        full_flat_palette = []
        for i in range(256):
            if i in self.id_map:
                full_flat_palette.extend(self.id_map[i]["rgb"])
            else:
                full_flat_palette.extend([0, 0, 0])

        p_img_full = Image.new("P", (1, 1))
        p_img_full.putpalette(full_flat_palette)

        temp_quantized = img_rgb.quantize(palette=p_img_full, dither=Image.NONE)

        colors_usage = temp_quantized.getcolors(maxcolors=256 * 256)
        if not colors_usage:
            hist = temp_quantized.histogram()
            colors_usage = [(hist[i], i) for i in range(256) if hist[i] > 0]

        colors_usage.sort(key=lambda x: x[0], reverse=True)
        valid_usage = [x for x in colors_usage if x[1] in self.id_map]
        top_candidates = valid_usage[:max_colors]

        selected_blocks = []
        for idx, (count, original_id) in enumerate(top_candidates):
            info = self.id_map[original_id]
            selected_blocks.append(
                {
                    "new_id": idx + 1,
                    "original_id": original_id,
                    "name": info["name"],
                    "name_en": info.get("name_en", info["name"]),  # 英語名があれば取得
                    "rgb": info["rgb"],
                    "count": 0,
                }
            )

        subset_flat_palette = []
        for item in selected_blocks:
            subset_flat_palette.extend(item["rgb"])

        current_len = len(selected_blocks)
        for _ in range(256 - current_len):
            subset_flat_palette.extend([0, 0, 0])

        p_img_subset = Image.new("P", (1, 1))
        p_img_subset.putpalette(subset_flat_palette)

        dither_mode = Image.FLOYDSTEINBERG if use_dithering else Image.NONE
        final_img = img_rgb.quantize(palette=p_img_subset, dither=dither_mode)

        width, height = final_img.size
        pixels = final_img.load()
        alpha_pixels = alpha_channel.load()

        csv_grid = []
        block_counts = {item["new_id"]: 0 for item in selected_blocks}

        BLOCK_PX = 24
        bp_w, bp_h = width * BLOCK_PX, height * BLOCK_PX
        blueprint_image = Image.new("RGB", (bp_w, bp_h), (255, 255, 255))
        draw_bp = ImageDraw.Draw(blueprint_image)

        preview_image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        preview_pixels = preview_image.load()

        font = None
        font_candidates = ["Helvetica.ttc", "Arial.ttf", "arial.ttf", "Menlo.ttc"]
        for f_name in font_candidates:
            try:
                font = ImageFont.truetype(f_name, 12)
                break
            except IOError:
                continue
        if font is None:
            font = ImageFont.load_default()

        for y in range(height):
            row_data = []
            for x in range(width):
                if alpha_pixels[x, y] < alpha_threshold:
                    idx = 0
                else:
                    p_val = pixels[x, y]
                    if p_val < len(selected_blocks):
                        idx = p_val + 1
                    else:
                        idx = 1

                if idx == 0:
                    row_data.append(-1)
                    preview_pixels[x, y] = (0, 0, 0, 0)
                else:
                    row_data.append(idx)
                    block_counts[idx] += 1

                    block_info = selected_blocks[idx - 1]
                    rgb = tuple(block_info["rgb"])

                    preview_pixels[x, y] = (rgb[0], rgb[1], rgb[2], 255)

                    x0, y0 = x * BLOCK_PX, y * BLOCK_PX
                    x1, y1 = x0 + BLOCK_PX, y0 + BLOCK_PX

                    draw_bp.rectangle([x0, y0, x1, y1], fill=rgb)

                    brightness = (rgb[0] * 299 + rgb[1] * 587 + rgb[2] * 114) / 1000
                    text_color = (255, 255, 255) if brightness < 128 else (0, 0, 0)
                    draw_bp.text((x0 + 6, y0 + 6), str(idx), fill=text_color, font=font)

            csv_grid.append(row_data)

        for x in range(0, bp_w, BLOCK_PX):
            draw_bp.line([(x, 0), (x, bp_h)], fill=(200, 200, 200), width=1)
        for y in range(0, bp_h, BLOCK_PX):
            draw_bp.line([(0, y), (bp_w, y)], fill=(200, 200, 200), width=1)

        CHUNK = 16 * BLOCK_PX
        for x in range(0, bp_w, CHUNK):
            draw_bp.line([(x, 0), (x, bp_h)], fill=(255, 0, 0), width=2)
        for y in range(0, bp_h, CHUNK):
            draw_bp.line([(0, y), (bp_w, y)], fill=(255, 0, 0), width=2)

        for item in selected_blocks:
            item["count"] = block_counts[item["new_id"]]

        preview_scale = 4
        preview_large = preview_image.resize(
            (width * preview_scale, height * preview_scale), Image.Resampling.NEAREST
        )

        return {
            "preview_image": preview_large,
            "blueprint_image": blueprint_image,
            "csv_data": csv_grid,
            "block_list": selected_blocks,
        }
