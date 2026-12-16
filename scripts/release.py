#!/usr/bin/env python3
"""插件仓库维护脚本：同步技能副本、统一版本号、检查一致性。

子命令：
  check             只检查，不改文件；有问题时退出码为 1
  sync              把 skills/ 同步到 plugins/aihelp-bridge/skills/
  version <x.y.z>   把所有版本号改为指定值，并同步技能副本
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE_SKILLS = ROOT / "skills"
COPY_SKILLS = ROOT / "plugins" / "aihelp-bridge" / "skills"
IGNORED_NAMES = {"__pycache__", ".DS_Store"}

JSON_VERSION = re.compile(r'("version"\s*:\s*")(\d+\.\d+\.\d+)(")')
DOC_VERSION = re.compile(r"(^版本: )(\d+\.\d+\.\d+)()", re.MULTILINE)
MARKDOWN_LINK = re.compile(r"\]\(([^)\s#]+)(?:#[^)]*)?\)")

VERSION_FILES = {
    "plugin.json": JSON_VERSION,
    "gemini-extension.json": JSON_VERSION,
    ".claude-plugin/plugin.json": JSON_VERSION,
    ".claude-plugin/marketplace.json": JSON_VERSION,
    ".codex-plugin/plugin.json": JSON_VERSION,
    ".cursor-plugin/plugin.json": JSON_VERSION,
    ".cursor-plugin/marketplace.json": JSON_VERSION,
    ".grok-plugin/plugin.json": JSON_VERSION,
    ".grok-plugin/marketplace.json": JSON_VERSION,
    "plugins/aihelp-bridge/.cursor-plugin/plugin.json": JSON_VERSION,
    "使用协议.md": DOC_VERSION,
}


def read_text(path: Path) -> str:
    """按 UTF-8 读取文件并保留原有换行符。

    参数：
        path: 待读取的文件路径，必须存在。
    返回：
        文件全文。
    异常：
        文件不存在或不是 UTF-8 时抛出 OSError 或 UnicodeDecodeError。
    """
    return path.read_bytes().decode("utf-8")


def list_files(root: Path) -> dict[str, bytes]:
    """读取技能目录下的全部有效文件，用于比较两份技能。

    参数：
        root: 技能根目录；不存在时视为空目录。
    返回：
        以相对路径为键、文件内容为值的字典，不含缓存和系统文件。
    """
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in root.rglob("*")
        if path.is_file() and not IGNORED_NAMES.intersection(path.parts)
    }


def sync_skills() -> None:
    """用 skills/ 完整覆盖插件目录内的技能副本。

    副本中多出的文件会被删除，因此只应在 skills/ 中修改技能。

    异常：
        源目录不存在时抛出 FileNotFoundError，此时不会改动副本。
    """
    if not SOURCE_SKILLS.is_dir():
        raise FileNotFoundError(SOURCE_SKILLS)
    if COPY_SKILLS.exists():
        shutil.rmtree(COPY_SKILLS)
    shutil.copytree(SOURCE_SKILLS, COPY_SKILLS, ignore=shutil.ignore_patterns(*IGNORED_NAMES))


def read_version(name: str) -> str | None:
    """读取单个文件中的插件版本号。

    参数：
        name: VERSION_FILES 中登记的相对路径。
    返回：
        版本号；文件中没有或出现多个版本号时返回 None。
    """
    matches = VERSION_FILES[name].findall(read_text(ROOT / name))
    return matches[0][1] if len(matches) == 1 else None


def set_version(version: str) -> None:
    """把所有登记文件的版本号改为同一个值，只替换版本号本身。

    参数：
        version: 目标版本号，格式必须为 x.y.z。
    异常：
        格式错误或某个文件不是恰好一个版本号时抛出 ValueError，此时不写任何文件。
    """
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError(f"版本号格式应为 x.y.z：{version}")
    # 先确认全部文件可改，避免只改一部分
    invalid = [name for name in VERSION_FILES if read_version(name) is None]
    if invalid:
        raise ValueError(f"以下文件不是恰好一个版本号：{', '.join(invalid)}")
    for name, pattern in VERSION_FILES.items():
        path = ROOT / name
        updated = pattern.sub(lambda match: f"{match[1]}{version}{match[3]}", read_text(path))
        path.write_bytes(updated.encode("utf-8"))


def find_problems() -> list[str]:
    """检查版本号、技能副本和技能内的相对链接。

    返回：
        问题说明列表；全部正常时为空列表。
    """
    problems: list[str] = []

    versions = {name: read_version(name) for name in VERSION_FILES}
    if None in versions.values() or len(set(versions.values())) != 1:
        problems.extend(f"版本号不一致：{name} = {value}" for name, value in versions.items())

    source, copy = list_files(SOURCE_SKILLS), list_files(COPY_SKILLS)
    for name in sorted(source.keys() | copy.keys()):
        if source.get(name) != copy.get(name):
            problems.append(f"技能副本不一致：{name}")

    for path in SOURCE_SKILLS.rglob("*.md"):
        for target in MARKDOWN_LINK.findall(read_text(path)):
            # 外部链接不在本地检查范围内
            if "://" not in target and not (path.parent / target).exists():
                problems.append(f"链接失效：{path.relative_to(ROOT)} -> {target}")
    return problems


def main() -> int:
    """解析命令行并执行对应操作，结束前总是检查一次。

    返回：
        检查通过返回 0，存在问题返回 1。
    """
    parser = argparse.ArgumentParser(description="aihelp-bridge 维护脚本")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check", help="只检查，不改文件")
    commands.add_parser("sync", help="同步技能副本")
    commands.add_parser("version", help="统一版本号并同步技能副本").add_argument("value")
    args = parser.parse_args()

    if args.command == "version":
        set_version(args.value)
    if args.command in ("sync", "version"):
        sync_skills()

    problems = find_problems()
    for problem in problems:
        print(f"[ERROR] {problem}", file=sys.stderr)
    if not problems:
        print(f"[OK] 版本 {read_version('plugin.json')}，技能副本一致，链接有效")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
