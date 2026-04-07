#!/usr/bin/env python3
"""
Professional Folder Logger - Single File Edition

Logs detailed information about all files and folders in the current directory.
Features:
- Efficient recursive scan with error handling
- File metadata: size, hash, permissions, timestamps, type, emoji
- Folder structure tree
- Python introspection (classes/functions)
- Progress indicator for large folders
- Optional JSON export
- CLI arguments for customization
- Clean, robust, and well-documented code
"""

import os
import sys
import hashlib
import json
import argparse
from datetime import datetime
import ast
from typing import List, Tuple, Dict, Any, Optional

# --- Utility Functions ---

def get_file_type(file_path: str) -> str:
    ext = os.path.splitext(file_path)[1].lower()
    types = {
        '.py': 'Python Source Code',
        '.js': 'JavaScript Source Code',
        '.html': 'HTML Source Code',
        '.css': 'CSS Source Code',
        '.json': 'JSON Data',
        '.xml': 'XML Data',
        '.txt': 'Text Document',
        '.md': 'Markdown Document',
        '.wav': 'Audio Asset',
        '.mp3': 'Audio Asset',
        '.png': 'Image Asset',
        '.jpg': 'Image Asset',
        '.jpeg': 'Image Asset',
        '.gif': 'Image Asset',
        '.zip': 'Archive File',
        '.exe': 'Executable File',
        '.dll': 'Library File',
        '.csv': 'CSV Data',
        '.yml': 'YAML Data',
        '.yaml': 'YAML Data',
        '.bat': 'Batch Script',
        '.sh': 'Shell Script',
        '.pdf': 'PDF Document',
        '.docx': 'Word Document',
        '.xlsx': 'Excel Spreadsheet',
        '.pptx': 'PowerPoint Presentation'
    }
    return types.get(ext, 'Unknown File Type')

def get_file_emoji(file_path: str) -> str:
    ext = os.path.splitext(file_path)[1].lower()
    emojis = {
        '.py': '🐍',
        '.js': '📜',
        '.html': '🌐',
        '.css': '🎨',
        '.json': '📊',
        '.xml': '🗂️',
        '.txt': '📄',
        '.md': '📝',
        '.wav': '🎵',
        '.mp3': '🎵',
        '.png': '🖼️',
        '.jpg': '🖼️',
        '.jpeg': '🖼️',
        '.gif': '🖼️',
        '.zip': '📦',
        '.exe': '⚙️',
        '.dll': '📚',
        '.csv': '📑',
        '.yml': '🗒️',
        '.yaml': '🗒️',
        '.bat': '🖥️',
        '.sh': '🖥️',
        '.pdf': '📕',
        '.docx': '📄',
        '.xlsx': '📊',
        '.pptx': '📈'
    }
    return emojis.get(ext, '📄')

def format_size(size_bytes: int) -> str:
    if size_bytes == 0:
        return "0 bytes"
    for unit in ['bytes', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} PB"

def is_text_file(file_path: str) -> bool:
    ext = os.path.splitext(file_path)[1].lower()
    text_extensions = {
        '.py', '.js', '.html', '.css', '.json', '.xml', '.txt', '.md',
        '.csv', '.log', '.ini', '.cfg', '.conf', '.yaml', '.yml', '.bat', '.sh'
    }
    if ext in text_extensions:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                f.read(100)
            return True
        except Exception:
            return False
    return False

def get_permissions(file_path: str) -> str:
    perms = []
    if os.access(file_path, os.R_OK):
        perms.append("read")
    if os.access(file_path, os.W_OK):
        perms.append("write")
    if os.access(file_path, os.X_OK):
        perms.append("execute")
    return ", ".join(perms) if perms else "none"

def get_file_hash(file_path: str, algo: str = "sha256") -> str:
    try:
        hasher = hashlib.new(algo)
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hasher.update(chunk)
        return hasher.hexdigest()
    except Exception:
        return "N/A"

def get_python_defs(file_path: str) -> Tuple[List[str], List[str]]:
    """Return (classes, functions) defined in a Python file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            tree = ast.parse(f.read(), filename=file_path)
        classes = [node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
        funcs = [node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
        return classes, funcs
    except Exception:
        return [], []

def build_folder_tree(root_folder: str) -> str:
    """Return a string representing the folder structure tree."""
    tree_lines = []
    for dirpath, dirnames, filenames in os.walk(root_folder):
        level = dirpath.replace(root_folder, '').count(os.sep)
        indent = '    ' * level
        folder_name = os.path.basename(dirpath) if dirpath != root_folder else '.'
        tree_lines.append(f"{indent}{folder_name}/")
        subindent = '    ' * (level + 1)
        for f in sorted(filenames):
            tree_lines.append(f"{subindent}{f}")
    return '\n'.join(tree_lines)

def scan_files(root_folder: str, skip_files: Optional[List[str]] = None, show_progress: bool = True) -> Tuple[List[Dict[str, Any]], int]:
    """Recursively scan all files in root_folder, skipping files in skip_files."""
    files = []
    total_size = 0
    skip_files = set(os.path.abspath(f) for f in (skip_files or []))
    file_count = sum(len(files) for _, _, files in os.walk(root_folder))
    scanned = 0

    for dirpath, dirnames, filenames in os.walk(root_folder):
        for fname in filenames:
            fpath = os.path.join(dirpath, fname)
            abs_fpath = os.path.abspath(fpath)
            if abs_fpath in skip_files:
                continue
            try:
                stat = os.stat(fpath)
                size = stat.st_size
                rel_path = os.path.relpath(fpath, root_folder)
                files.append({
                    'name': fname,
                    'rel_path': rel_path,
                    'path': fpath,
                    'size': size,
                    'type': get_file_type(fpath),
                    'emoji': get_file_emoji(fpath),
                    'is_text': is_text_file(fpath),
                    'modified': datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S'),
                    'created': datetime.fromtimestamp(stat.st_ctime).strftime('%Y-%m-%d %H:%M:%S'),
                    'permissions': get_permissions(fpath),
                    'hash': get_file_hash(fpath)
                })
                total_size += size
            except Exception as e:
                files.append({
                    'name': fname,
                    'rel_path': os.path.relpath(fpath, root_folder),
                    'path': fpath,
                    'size': 0,
                    'type': 'Unreadable',
                    'emoji': '❌',
                    'is_text': False,
                    'modified': 'N/A',
                    'created': 'N/A',
                    'permissions': 'none',
                    'hash': 'N/A',
                    'error': str(e)
                })
            scanned += 1
            if show_progress and scanned % 100 == 0:
                print(f" Scanned {scanned}/{file_count} files...", end='\r')
    if show_progress:
        print(f" Scanned {scanned}/{file_count} files. Done.      ")
    files.sort(key=lambda x: x['rel_path'].lower())
    return files, total_size

def preview_text_file(file_path: str, lines: int = 10) -> Tuple[str, str]:
    """Return (preview, full_content) for a text file."""
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            all_lines = f.readlines()
            preview = ''.join(all_lines[:lines]).strip()
            full_content = ''.join(all_lines).strip()
            return preview, full_content
    except Exception as e:
        return f"[ERROR READING FILE: {e}]", ""

# --- Main Logic ---

def main():
    parser = argparse.ArgumentParser(description="Professional Folder Logger")
    parser.add_argument(
        "-j", "--json", action="store_true", help="Also export log as JSON"
    )
    parser.add_argument(
        "-o", "--output", type=str, default=None, help="Output log file name"
    )
    parser.add_argument(
        "-d", "--directory", type=str, default=os.getcwd(), help="Directory to log"
    )
    parser.add_argument(
        "--no-progress", action="store_true", help="Disable progress indicator"
    )
    args = parser.parse_args()

    current_folder = os.path.abspath(args.directory)
    folder_name = os.path.basename(current_folder)
    print(f"🔍 Analyzing folder: {folder_name}")
    print(f"📁 Location: {current_folder}")

    script_path = os.path.abspath(__file__)
    files, total_size = scan_files(
        current_folder, skip_files=[script_path], show_progress=not args.no_progress
    )
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = (
        args.output
        if args.output
        else f"{folder_name}_log_{timestamp}.txt"
    )
    json_file = output_file.replace(".txt", ".json")

    report = []
    report.append("=" * 100)
    report.append(f"{folder_name.upper()} - FOLDER LOG")
    report.append("=" * 100)
    report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append(f"Location: {current_folder}")
    report.append(f"Total Files: {len(files)}")
    report.append(f"Total Size: {format_size(total_size)}")
    report.append("=" * 100)
    report.append("")

    # Folder structure tree
    report.append("📂 FOLDER STRUCTURE:")
    report.append("-" * 60)
    report.append(build_folder_tree(current_folder))
    report.append("")

    report.append("📁 FILES IN THIS FOLDER AND SUBFOLDERS:")
    report.append("-" * 60)
    for file_info in files:
        report.append(
            f"{file_info['emoji']} {file_info['rel_path']} ({format_size(file_info['size'])}) | Modified: {file_info['modified']} | Permissions: {file_info['permissions']}"
        )
    report.append("")

    report.append("=" * 100)
    report.append("📄 FILE DETAILS & PREVIEWS:")
    report.append("=" * 100)
    report.append("")

    for file_info in files:
        report.append("-" * 80)
        report.append(f"FILE: {file_info['rel_path']}")
        report.append(f"SHA256: {file_info['hash']}")
        report.append(f"Size: {format_size(file_info['size'])}")
        report.append(f"Type: {file_info['type']}")
        report.append(f"Created: {file_info['created']}")
        report.append(f"Modified: {file_info['modified']}")
        report.append(f"Permissions: {file_info['permissions']}")
        if 'error' in file_info:
            report.append(f"[ERROR: {file_info['error']}]")
        elif file_info['is_text']:
            # Python introspection
            if file_info['type'] == 'Python Source Code':
                classes, funcs = get_python_defs(file_info['path'])
                if classes:
                    report.append(f"Classes: {', '.join(classes)}")
                if funcs:
                    report.append(f"Functions: {', '.join(funcs)}")
            preview, full_content = preview_text_file(file_info['path'])
            if preview:
                report.append("Preview (first 10 lines):")
                report.append(preview)
            else:
                report.append("[EMPTY FILE]")
            report.append("Full content:")
            report.append(full_content)
        else:
            report.append(f"[BINARY FILE - Size: {format_size(file_info['size'])}]")
        report.append("")

    report.append("=" * 100)
    report.append("🎉 FOLDER LOG COMPLETE")
    report.append("=" * 100)

    try:
        with open(output_file, 'w', encoding='utf-8', errors='ignore') as f:
            f.write('\n'.join(report))
        print(f"✅ Log created: {output_file}")
        if args.json:
            with open(json_file, 'w', encoding='utf-8') as jf:
                json.dump(files, jf, indent=2, ensure_ascii=False)
            print(f"✅ JSON log created: {json_file}")
        print(f"📊 Analyzed {len(files)} files ({format_size(total_size)})")
        print("🎉 Done!")
    except Exception as e:
        print(f"❌ Error writing log: {e}")

    if sys.stdin.isatty():
        input("\nPress Enter to close...")

if __name__ == "__main__":
    main()