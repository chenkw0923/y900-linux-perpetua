#!/usr/bin/env python3
"""Build a privacy-sanitized public copy of the Y900 handoff bundle.

The original bundle stays untouched.  Excluded: device serial/MAC/Wi-Fi/IP
logs, stock partition images, generated boot/kernel binaries, and vendor
firmware/calibration directories.

Usage: python3 make-public-package.py SRC_DIR OUT_DIR
"""
import shutil
import sys
from pathlib import Path

EXCLUDE_NAMES = {
    "bootconfig.txt",            # serial + MAC addresses
    "getprop.txt",               # serial + MAC + device properties
    "HARDWARE_READONLY_SURVEY.txt",  # serial + SSID + IP + MACs
    "SHA256SUMS.txt",            # serial in header
}
EXCLUDE_DIRS = {"stock-images", "fw", ".git"}
EXCLUDE_PREFIXES = ("Image-", "boot-", "y900-perpetua-port.tar")
EXCLUDE_SUFFIXES = (".img", ".tar.gz", ".tgz")


def keep(path: Path) -> bool:
    rel = path.as_posix()
    if any(part in EXCLUDE_DIRS for part in path.parts):
        return False
    if path.name in EXCLUDE_NAMES:
        return False
    if path.name.startswith(EXCLUDE_PREFIXES) or path.name.endswith(EXCLUDE_SUFFIXES):
        return False
    return True


def main():
    if len(sys.argv) != 3:
        sys.exit("usage: make-public-package.py SRC_DIR OUT_DIR")
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    copied = 0
    for item in src.rglob("*"):
        if not keep(item):
            continue
        target = out / item.relative_to(src)
        if item.is_dir():
            target.mkdir(parents=True, exist_ok=True)
        elif item.is_file():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target)
            copied += 1
    # GitHub-facing README: keep the historical report as an appendix.
    if (src / "README_GITHUB.md").is_file():
        (out / "README.md").write_text(
            (src / "README_GITHUB.md").read_text(encoding="utf-8"), encoding="utf-8"
        )
        (out / "README_ORIGINAL.md").write_text(
            (src / "README.md").read_text(encoding="utf-8"), encoding="utf-8"
        )
        (out / "README_GITHUB.md").unlink(missing_ok=True)

    (out / ".gitignore").write_text(
        "# Never commit device-specific or vendor binaries\n"
        "stock-images/\n"
        "fw/\n"
        "*.img\n"
        "Image-*\n"
        "boot-*\n"
        "*.tar.gz\n"
        "handoff-data/core/getprop.txt\n"
        "handoff-data/core/bootconfig.txt\n"
        "handoff-data/HARDWARE_READONLY_SURVEY.txt\n",
        encoding="utf-8",
    )
    (out / "PUBLIC_README.md").write_text(
        "# Y900 (TB522FU) linux-perpetua 公开交接包（已脱敏）\n\n"
        "本目录由 `scripts/make-public-package.py` 从原始交接包生成。\n\n"
        "## 已移除的内容\n\n"
        "- 设备序列号、Wi-Fi/蓝牙 MAC、Wi-Fi SSID、IP、BSSID 等日志\n"
        "  （`getprop.txt`、`bootconfig.txt`、`HARDWARE_READONLY_SURVEY.txt`）\n"
        "- 厂商 stock 分区镜像与派生 boot.img / Image 二进制\n"
        "- 厂商固件与校准数据 `fw/`\n\n"
        "## 保留的内容\n\n"
        "- 交接文档、SOP、安全规则、硬件矩阵\n"
        "- 移植 patch（含坐实后的 handoff 配置）\n"
        "- handoff 解析/验证脚本、验证结果、脱敏后的 stock.dtb 与 DTB 变体\n"
        "- 打包/注入脚本（不含二进制产物）\n\n"
        "上传前请再次自行检查：`grep -aRInE '<YOUR_SERIAL>|([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}' .`\n",
        encoding="utf-8",
    )
    print(f"copied {copied} files to {out}")


if __name__ == "__main__":
    main()
