# 图片水印工具 (Image Watermark Tool)

批量给图片添加自定义水印，支持平铺、居中、右下角三种布局，支持中文字体自动检测。

## 功能特性

- **三种水印布局**：平铺（tile）、居中（center）、右下角（bottom-right）
- **自定义水印文字**：支持中文、英文及混合
- **全参数可调**：透明度、字号、旋转角度、颜色、间距
- **批量处理**：支持通配符一次处理多张图片
- **中文字体自动检测**：Windows/macOS/Linux 自动查找系统字体
- **不覆盖原图**：默认输出 `_watermarked` 后缀文件，也可选择覆盖

## 安装

```bash
pip install Pillow
```

## 用法

### 基本用法

```bash
# 默认水印 "仅内部使用"，平铺模式
python watermark_tool.py photo.png

# 批量处理当前目录所有 PNG
python watermark_tool.py *.png
```

### 自定义水印

```bash
# 自定义文字
python watermark_tool.py photo.png --text "Confidential"

# 自定义透明度（0-255，数值越小越透明）
python watermark_tool.py photo.png --text "机密" --opacity 80

# 自定义旋转角度
python watermark_tool.py photo.png --text "Sample" --angle 45

# 自定义颜色（R,G,B）
python watermark_tool.py photo.png --text "Draft" --color "255,0,0"
```

### 输出控制

```bash
# 指定输出目录
python watermark_tool.py *.png --output-dir output/

# 覆盖原文件（谨慎使用）
python watermark_tool.py *.png --overwrite
```

### 水印位置

```bash
# 平铺水印（默认）- 全图覆盖，防截图裁剪
python watermark_tool.py photo.png --position tile

# 居中单个水印
python watermark_tool.py photo.png --position center --text "Confidential" --font-size 48

# 右下角水印
python watermark_tool.py photo.png --position bottom-right --text "仅内部使用"
```

## 参数说明

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `images` | (必填) | 图片文件路径，支持多个和通配符 |
| `--text` | `仅内部使用` | 水印文字 |
| `--opacity` | `60` | 透明度 0-255 |
| `--font-size` | 自动 | 字号，默认按图片尺寸自适应 |
| `--angle` | `-30` | 旋转角度（度） |
| `--color` | `128,128,128` | 文字颜色 R,G,B |
| `--spacing-x` | `3.0` | 水平间距倍数（平铺模式） |
| `--spacing-y` | `2.5` | 垂直间距倍数（平铺模式） |
| `--font` | 自动 | 指定字体文件路径 |
| `--output-dir` | 同目录 | 输出目录 |
| `--overwrite` | 否 | 覆盖原文件 |
| `--position` | `tile` | 水印位置：tile / center / bottom-right |

## 使用场景

- 证件照加水印（身份证、学历证等）
- 证书图片防滥用
- 内部文档水印标记
- 任何需要标注用途限制的图片

## 注意事项

1. 需要安装 Pillow 库（`pip install Pillow`）
2. 中文字体自动检测顺序：微软雅黑 > 黑体 > 宋体 > Noto Sans CJK > PingFang SC
3. 默认不覆盖原文件，生成 `xxx_watermarked.xxx` 后缀文件
4. 支持 PNG / JPG / JPEG / WEBP 格式

## License

[MIT](../LICENSE)
