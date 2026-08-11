#!/usr/bin/env python3
"""
图片水印工具 (Image Watermark Tool)
===================================
支持自定义水印文字、透明度、字号、旋转角度、颜色、平铺间距。
支持单文件处理和批量处理。

用法示例:
  # 单个文件，使用默认水印 "仅内部使用"
  python watermark_tool.py photo.png

  # 自定义水印文字
  python watermark_tool.py document.png --text " confidential "

  # 批量处理当前目录所有图片
  python watermark_tool.py *.png --text "仅内部使用"

  # 自定义参数
  python watermark_tool.py photo.jpg --text "Sample" --opacity 80 --font-size 36 --angle 30 --color "255,0,0"

  # 指定输出目录
  python watermark_tool.py *.png --output-dir watermarked/

  # 覆盖原文件
  python watermark_tool.py *.png --overwrite

参数说明:
  --text          水印文字 (默认: 仅内部使用)
  --opacity       透明度 0-255 (默认: 60)
  --font-size     字号 (默认: 自动根据图片尺寸调整)
  --angle         旋转角度 (默认: -30)
  --color         文字颜色 R,G,B (默认: 128,128,128 灰色)
  --spacing-x     水平间距倍数 (默认: 3.0)
  --spacing-y     垂直间距倍数 (默认: 2.5)
  --font          字体文件路径 (默认: 自动检测系统中文字体)
  --output-dir    输出目录 (默认: 与原文件同目录，文件名加 _watermarked 后缀)
  --overwrite     覆盖原文件
  --position      水印位置: tile(平铺) / center(居中) / bottom-right(右下角) (默认: tile)
"""

import argparse
import os
import sys
import math
from PIL import Image, ImageDraw, ImageFont

# === 字体自动检测 ===
def find_cjk_font():
    """自动查找系统中的中文字体"""
    font_candidates = [
        r"C:\Windows\Fonts\msyh.ttc",      # 微软雅黑
        r"C:\Windows\Fonts\msyhbd.ttc",     # 微软雅黑粗体
        r"C:\Windows\Fonts\simhei.ttf",     # 黑体
        r"C:\Windows\Fonts\simsun.ttc",      # 宋体
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    ]
    for fp in font_candidates:
        if os.path.exists(fp):
            return fp
    return None

# === 水印核心 ===
def add_tiled_watermark(image, text, opacity=60, font_size=None, angle=-30,
                        color=(128, 128, 128), spacing_x=3.0, spacing_y=2.5,
                        font_path=None):
    """
    在图片上添加平铺旋转水印
    """
    img = image.convert("RGBA")
    w, h = img.size

    # 自动字号
    if font_size is None:
        font_size = max(24, int(min(w, h) / 18))

    # 加载字体
    if font_path and os.path.exists(font_path):
        font = ImageFont.truetype(font_path, font_size)
    else:
        auto_font = find_cjk_font()
        if auto_font:
            font = ImageFont.truetype(auto_font, font_size)
        else:
            font = ImageFont.load_default()

    # 测量文字尺寸
    temp_draw = ImageDraw.Draw(img)
    bbox = temp_draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]

    # 计算平铺间距
    gap_x = int(text_w * spacing_x)
    gap_y = int(text_h * spacing_y)

    # 创建足够大的水印图层（旋转后需要覆盖整个图片）
    # 计算旋转后的对角线长度
    diag = int(math.sqrt(w**2 + h**2)) + gap_x + gap_y
    layer_size = diag * 2

    # 创建水印透明图层
    watermark_layer = Image.new("RGBA", (layer_size, layer_size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(watermark_layer)

    # 填充文字颜色 (R, G, B, Alpha)
    fill_color = (color[0], color[1], color[2], opacity)

    # 平铺绘制水印文字
    y = 0
    row = 0
    while y < layer_size:
        x = 0
        # 交替偏移，形成交错效果
        x_offset = (gap_x // 2) if row % 2 == 1 else 0
        x = -x_offset
        while x < layer_size:
            draw.text((x, y), text, font=font, fill=fill_color)
            x += gap_x
        y += gap_y
        row += 1

    # 旋转水印图层
    watermark_layer = watermark_layer.rotate(angle, resample=Image.BICUBIC, expand=False)

    # 裁剪到原图尺寸并居中
    left = (layer_size - w) // 2
    top = (layer_size - h) // 2
    watermark_layer = watermark_layer.crop((left, top, left + w, top + h))

    # 合成
    result = Image.alpha_composite(img, watermark_layer)
    return result.convert("RGB")


def add_center_watermark(image, text, opacity=60, font_size=None, angle=-30,
                         color=(128, 128, 128), font_path=None):
    """居中单个水印"""
    img = image.convert("RGBA")
    w, h = img.size

    if font_size is None:
        font_size = max(36, int(min(w, h) / 8))

    if font_path and os.path.exists(font_path):
        font = ImageFont.truetype(font_path, font_size)
    else:
        auto_font = find_cjk_font()
        if auto_font:
            font = ImageFont.truetype(auto_font, font_size)
        else:
            font = ImageFont.load_default()

    # 创建透明图层
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)

    fill_color = (color[0], color[1], color[2], opacity)

    # 测量并居中
    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    x = (w - text_w) // 2
    y = (h - text_h) // 2

    draw.text((x, y), text, font=font, fill=fill_color)

    # 旋转
    layer = layer.rotate(angle, resample=Image.BICUBIC, expand=False, center=(w//2, h//2))

    result = Image.alpha_composite(img, layer)
    return result.convert("RGB")


def add_bottom_right_watermark(image, text, opacity=80, font_size=None,
                               color=(128, 128, 128), font_path=None,
                               margin=20):
    """右下角水印"""
    img = image.convert("RGBA")
    w, h = img.size

    if font_size is None:
        font_size = max(20, int(min(w, h) / 25))

    if font_path and os.path.exists(font_path):
        font = ImageFont.truetype(font_path, font_size)
    else:
        auto_font = find_cjk_font()
        if auto_font:
            font = ImageFont.truetype(auto_font, font_size)
        else:
            font = ImageFont.load_default()

    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)

    fill_color = (color[0], color[1], color[2], opacity)

    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]

    x = w - text_w - margin
    y = h - text_h - margin

    draw.text((x, y), text, font=font, fill=fill_color)

    result = Image.alpha_composite(img, layer)
    return result.convert("RGB")


def process_image(input_path, text="仅内部使用", opacity=60, font_size=None,
                  angle=-30, color=(128, 128, 128), spacing_x=3.0, spacing_y=2.5,
                  font_path=None, output_dir=None, overwrite=False,
                  position="tile"):
    """处理单个图片"""
    try:
        img = Image.open(input_path)
    except Exception as e:
        print(f"  [ERROR] 无法打开 {input_path}: {e}")
        return False

    # 添加水印
    if position == "tile":
        result = add_tiled_watermark(img, text, opacity, font_size, angle,
                                     color, spacing_x, spacing_y, font_path)
    elif position == "center":
        result = add_center_watermark(img, text, opacity, font_size, angle,
                                      color, font_path)
    elif position == "bottom-right":
        result = add_bottom_right_watermark(img, text, opacity, font_size,
                                            color, font_path)
    else:
        print(f"  [ERROR] 未知位置: {position}")
        return False

    # 确定输出路径
    if overwrite:
        output_path = input_path
    elif output_dir:
        os.makedirs(output_dir, exist_ok=True)
        filename = os.path.basename(input_path)
        name, ext = os.path.splitext(filename)
        output_path = os.path.join(output_dir, f"{name}_watermarked{ext}")
    else:
        dirname = os.path.dirname(input_path)
        filename = os.path.basename(input_path)
        name, ext = os.path.splitext(filename)
        output_path = os.path.join(dirname, f"{name}_watermarked{ext}")

    # 保存
    ext = os.path.splitext(output_path)[1].lower()
    if ext in ['.jpg', '.jpeg']:
        result.save(output_path, "JPEG", quality=95)
    elif ext == '.png':
        result.save(output_path, "PNG")
    elif ext == '.webp':
        result.save(output_path, "WEBP", quality=95)
    else:
        result.save(output_path)

    print(f"  [OK] {input_path} -> {output_path}")
    return True


def main():
    parser = argparse.ArgumentParser(
        description="图片水印工具 - 支持自定义水印文字、平铺/居中/角落位置",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python watermark_tool.py photo.png
  python watermark_tool.py *.png --text "仅内部使用"
  python watermark_tool.py photo.jpg --text "Confidential" --opacity 80 --angle 45
  python watermark_tool.py *.png --output-dir watermarked/ --position center
  python watermark_tool.py image.png --overwrite --text "Sample"
        """
    )
    parser.add_argument("images", nargs="+", help="图片文件路径(支持多个)")
    parser.add_argument("--text", default="仅内部使用", help="水印文字 (默认: 仅内部使用)")
    parser.add_argument("--opacity", type=int, default=60, help="透明度 0-255 (默认: 60)")
    parser.add_argument("--font-size", type=int, default=None, help="字号 (默认: 自动)")
    parser.add_argument("--angle", type=float, default=-30, help="旋转角度 (默认: -30)")
    parser.add_argument("--color", default="128,128,128", help="文字颜色 R,G,B (默认: 128,128,128)")
    parser.add_argument("--spacing-x", type=float, default=3.0, help="水平间距倍数 (默认: 3.0)")
    parser.add_argument("--spacing-y", type=float, default=2.5, help="垂直间距倍数 (默认: 2.5)")
    parser.add_argument("--font", default=None, help="字体文件路径 (默认: 自动检测)")
    parser.add_argument("--output-dir", default=None, help="输出目录")
    parser.add_argument("--overwrite", action="store_true", help="覆盖原文件")
    parser.add_argument("--position", default="tile",
                        choices=["tile", "center", "bottom-right"],
                        help="水印位置: tile(平铺) / center(居中) / bottom-right(右下角) (默认: tile)")

    args = parser.parse_args()

    # 解析颜色
    try:
        color = tuple(int(c.strip()) for c in args.color.split(","))
        if len(color) != 3:
            raise ValueError
    except ValueError:
        print(f"[ERROR] 颜色格式错误: {args.color}，应为 R,G,B 格式，如 128,128,128")
        sys.exit(1)

    print(f"水印工具 v1.0")
    print(f"  水印文字: {args.text}")
    print(f"  透明度: {args.opacity}")
    print(f"  位置: {args.position}")
    print(f"  旋转角度: {args.angle}°")
    print(f"  颜色: RGB{color}")
    print()

    # 处理图片 (支持通配符扩展)
    import glob
    files = []
    for pattern in args.images:
        expanded = glob.glob(pattern)
        if expanded:
            files.extend(expanded)
        elif os.path.exists(pattern):
            files.append(pattern)
        else:
            print(f"  [WARN] 文件不存在: {pattern}")

    if not files:
        print("[ERROR] 没有找到可处理的图片文件")
        sys.exit(1)

    # 去重
    files = list(dict.fromkeys(files))
    print(f"共 {len(files)} 个文件待处理:\n")

    success = 0
    for fp in files:
        ok = process_image(
            fp,
            text=args.text,
            opacity=args.opacity,
            font_size=args.font_size,
            angle=args.angle,
            color=color,
            spacing_x=args.spacing_x,
            spacing_y=args.spacing_y,
            font_path=args.font,
            output_dir=args.output_dir,
            overwrite=args.overwrite,
            position=args.position,
        )
        if ok:
            success += 1

    print(f"\n完成: {success}/{len(files)} 成功")


if __name__ == "__main__":
    main()
