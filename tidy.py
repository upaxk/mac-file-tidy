#!/usr/bin/env python3
"""下载文件夹整理工具：把杂乱的文件按类型（可选按日期）自动归类。"""

import argparse
import shutil
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

CATEGORIES = {
    "图片": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".heic", ".bmp", ".tiff", ".svg", ".raw", ".cr2", ".nef", ".arw"},
    "视频": {".mp4", ".mov", ".mkv", ".avi", ".wmv", ".flv", ".webm", ".m4v", ".ts", ".mts"},
    "音频": {".mp3", ".wav", ".flac", ".aac", ".m4a", ".ogg", ".aiff"},
    "文档": {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".md", ".pages", ".numbers", ".key", ".csv", ".rtf", ".epub"},
    "压缩包": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"},
    "安装包": {".dmg", ".pkg", ".iso"},
    "代码": {".py", ".js", ".ts", ".html", ".css", ".json", ".yaml", ".yml", ".sh", ".java", ".go", ".rs", ".c", ".cpp", ".h"},
}


def category_of(path: Path) -> str:
    suffix = path.suffix.lower()
    for name, suffixes in CATEGORIES.items():
        if suffix in suffixes:
            return name
    return "其他"


def unique_dest(dest_dir: Path, filename: str) -> Path:
    """目标已存在时自动追加序号，不覆盖原文件。"""
    dest = dest_dir / filename
    if not dest.exists():
        return dest
    stem, suffix = Path(filename).stem, Path(filename).suffix
    index = 1
    while True:
        candidate = dest_dir / f"{stem} ({index}){suffix}"
        if not candidate.exists():
            return candidate
        index += 1


def plan_moves(source_dir: Path, by_date: bool) -> list[tuple[Path, Path]]:
    moves = []
    for item in sorted(source_dir.iterdir()):
        if not item.is_file() or item.name.startswith("."):
            continue
        category = category_of(item)
        dest_dir = source_dir / category
        if dest_dir.exists() and not dest_dir.is_dir():
            print(f"跳过：{item.name}（{category} 已被一个同名文件占用）", file=sys.stderr)
            continue
        if by_date:
            mtime = datetime.fromtimestamp(item.stat().st_mtime)
            dest_dir = dest_dir / mtime.strftime("%Y-%m")
        moves.append((item, unique_dest(dest_dir, item.name)))
    return moves


def main() -> int:
    parser = argparse.ArgumentParser(description="按文件类型整理文件夹（默认 ~/Downloads）")
    parser.add_argument("directory", nargs="?", default=str(Path.home() / "Downloads"), help="要整理的文件夹")
    parser.add_argument("--dry-run", action="store_true", help="只预览，不实际移动")
    parser.add_argument("--by-date", action="store_true", help="在类型文件夹下再按 年-月 分组")
    args = parser.parse_args()

    source_dir = Path(args.directory).expanduser()
    if not source_dir.is_dir():
        print(f"目录不存在：{source_dir}", file=sys.stderr)
        return 1

    moves = plan_moves(source_dir, args.by_date)
    if not moves:
        print("没有需要整理的文件。")
        return 0

    prefix = "[预览] " if args.dry_run else ""
    counts = Counter()
    for src, dest in moves:
        print(f"{prefix}{src.name} -> {dest.relative_to(source_dir)}")
        if not args.dry_run:
            try:
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(src), str(dest))
            except OSError as exc:
                print(f"移动失败：{src.name}（{exc}）", file=sys.stderr)
                continue
        counts[dest.relative_to(source_dir).parts[0]] += 1

    print("\n完成：" + "，".join(f"{name} {num} 个" for name, num in counts.items()))
    if args.dry_run:
        print("（预览模式，未移动任何文件）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
