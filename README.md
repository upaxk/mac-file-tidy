# mac-file-tidy

一个零依赖的 macOS 文件整理小工具：把下载文件夹里乱七八糟的文件，一键按类型（可叠加按日期）归类。

## 功能

- 按文件类型归类：图片、视频、音频、文档、压缩包、安装包、代码、其他
- `--dry-run` 只预览不动手，安全放心
- `--by-date` 在类型文件夹下再按 `年-月` 分目录
- 重名自动加序号，不覆盖已有文件
- 只用 Python 3 标准库，不需要安装任何依赖

## 使用

```bash
# 整理默认目录 ~/Downloads
python3 tidy.py

# 先看看会怎么整理（推荐）
python3 tidy.py --dry-run

# 整理指定目录，并按年月分组
python3 tidy.py ~/Desktop --by-date
```

## 示例

整理前：

```
Downloads/
├── 截图 2026-12-01.png
├── 电影.mp4
├── 发票.pdf
└── 资料.zip
```

执行 `python3 tidy.py` 后：

```
Downloads/
├── 图片/截图 2026-12-01.png
├── 视频/电影.mp4
├── 文档/发票.pdf
└── 压缩包/资料.zip
```

## 注意

- 只处理目标文件夹顶层文件，不会动子文件夹里的内容
- 隐藏文件（如 `.DS_Store`）会被跳过
- 建议先执行 `--dry-run` 确认后再实际移动

## License

MIT
