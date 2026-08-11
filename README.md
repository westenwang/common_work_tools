# common_work_tools

日常工作中常用的工具集合。

## 工具列表

| 工具 | 说明 | 目录 |
|------|------|------|
| 图片水印工具 | 批量给图片添加自定义水印（平铺/居中/角落），支持中文 | [watermark/](./watermark/) |

## 快速开始

```bash
# 克隆仓库
git clone git@github.com:westenwang/common_work_tools.git

# 进入水印工具目录
cd common_work_tools/watermark

# 处理单张图片
python watermark_tool.py photo.png

# 批量处理
python watermark_tool.py *.png --text "仅内部使用" --opacity 60

# 查看完整参数
python watermark_tool.py --help
```

## 依赖

- Python 3.8+
- Pillow (`pip install Pillow`)

## License

[MIT](./LICENSE)
