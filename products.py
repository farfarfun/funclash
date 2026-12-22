"""One catalog for assembly, release validation and public download links."""

import argparse
import os
from pathlib import Path
import re
import subprocess

EDITIONS = {
    "full": "一体版",
    "lite": "精简版",
    "controller": "纯管理端",
    "panel": "网页面板",
}
RESERVED = {
    "portable": "免安装桌面版",
    "service": "带系统服务安装器的后台版",
    "container": "容器镜像",
    "store": "应用商店分发版",
}
TARGETS = {
    ("macos", "arm64"): ("**macOS** · Apple Silicon", ("full", "lite", "controller"), ("dmg", "zip")),
    ("android", "arm64"): ("**Android** · ARM64", ("full", "controller"), ("apk",)),
    ("linux", "x64"): ("**Linux / NAS** · x64", ("full", "lite"), ("tar.gz",)),
    ("linux", "arm64"): ("**Linux / NAS** · ARM64", ("full", "lite"), ("tar.gz",)),
    ("web", "any"): ("Web · 通用", ("panel",), ("zip",)),
}


NATIVE = {
    ("harmony", "signed"): ("HarmonyOS · ARM64 本机 VPN 与远程管理（AppGallery 发布签名）", ("hap",)),
    ("android", "arm64"): ("Android · ARM64", ("apk",)),
    ("windows", "x64"): ("Windows · x64", ("zip",)),
    ("macos", "arm64"): ("macOS · Apple Silicon", ("dmg", "zip")),
    ("linux", "x64"): ("Linux · x64", ("tar.gz",)),
    ("linux", "arm64"): ("Linux · ARM64", ("tar.gz",)),
}


def products(version):
    if version.startswith("3."):
        for (platform, arch), (_, formats) in NATIVE.items():
            edition = "panel" if platform == "harmony" else "native"
            base = f"FunClash-{version}-{platform}-{edition}-{arch}"
            yield (platform, edition, arch), {ext: f"{base}.{ext}" for ext in formats}
        return
    for (platform, arch), (_, editions, formats) in TARGETS.items():
        for edition in editions:
            base = f"FunClash-{version}-{platform}-{edition}-{arch}"
            yield (platform, edition, arch), {ext: f"{base}.{ext}" for ext in formats}


SUPPLEMENTS = ("windows-x64", "macos-arm64")


def batch_files(version, batch, *, candidate=False):
    for (platform, _, arch), files in products(version):
        target = f"{platform}-{arch}"
        if batch == (target if target in SUPPLEMENTS else "base"):
            if candidate and platform == "harmony":
                yield "harmony-unsigned.app"
            else:
                yield from files.values()


def downloads(version, catalog, available=None):
    url = f"https://github.com/farfarfun/funclash/releases/download/v{version}"

    def link(label, name):
        return f"[{label}]({url}/{name})"

    print("## 下载\n")
    if version.startswith("3."):
        print("| 平台与架构 | 下载 |")
        print("| :--- | :--- |")
        for target, files in catalog.items():
            platform, _, arch = target
            links = " · ".join(link(ext.upper(), name) for ext, name in files.items())
            if available is not None and not available.issuperset(files.values()):
                links = "构建中，稍后补充"
            print(f"| {NATIVE[platform, arch][0]} | {links} |")
        print()
        print(" · ".join(link(name, name) for name in metadata(version) + ["SHA256SUMS"]))
        return
    print("| 设备 | 推荐安装 | 其他版本 |")
    print("| :--- | :--- | :--- |")
    for (platform, arch), (label, editions, formats) in TARGETS.items():
        if platform == "web":
            continue
        primary = formats[0]
        names = {"full": f"Full · {primary.upper()}", "lite": "Lite", "controller": "Controller"}
        links = [link(names[edition], catalog[platform, edition, arch][primary]) for edition in editions]
        print(f"| {label} | **{links[0]}** | {'　·　'.join(links[1:])} |")
    panel = link("Web 面板 · ZIP", catalog["web", "panel", "any"]["zip"])
    print(f"\n{panel}　·　{link('SHA-256 校验', 'SHA256SUMS')}　·　{link('构建版本', 'commits.txt')}")
    alternatives = [link(edition.title(), files["zip"])
                    for (platform, edition, _), files in catalog.items() if platform == "macos" and "zip" in files]
    if alternatives:
        print("\n<details>\n<summary>macOS 备用下载 · ZIP</summary>\n")
        print("　·　".join(alternatives))
        print("\n</details>")


def metadata(version):
    names = ["commits.txt"]
    if version.startswith("3."):
        names.extend(["FunClash-LICENSE", "Controller-LICENSE", "FunRoute-LICENSE"])
    return names


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["build", "list", "files", "table"])
    parser.add_argument("target", nargs="*", metavar="PLATFORM EDITION ARCH")
    parser.add_argument("--version")
    parser.add_argument("--candidate", action="store_true")
    parser.add_argument("--batch", choices=("base", *SUPPLEMENTS))
    args = parser.parse_args()
    version = args.version
    if not version:
        source = Path("apps/funclash-client/pubspec.yaml").read_text()
        version = re.search(r"^version: (\d+\.\d+\.\d+)\+", source, re.M)[1]
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        parser.error("invalid product version")
    catalog = dict(products(version))
    names = [name for files in catalog.values() for name in files.values()]
    assert len(names) == len(set(names)) and set(EDITIONS).isdisjoint(RESERVED)
    if args.command == "list":
        for target in catalog:
            print(*target)
        for edition, label in RESERVED.items():
            print(f"reserved: {edition} ({label})")
    elif args.command == "files":
        print(*metadata(version), *(batch_files(version, args.batch, candidate=args.candidate) if args.batch else names), sep="\n")
    elif args.command == "table":
        downloads(version, catalog)
    else:
        if version.startswith("3."):
            parser.error("Use the native release workflow for v3")
        key = tuple(args.target)
        if key not in catalog or args.version or os.getenv("GITHUB_ACTIONS") != "true":
            parser.error("build requires a supported platform, edition and architecture on Actions")
        platform, edition, arch = key
        script = "linux.sh" if platform in ("linux", "web") else "native.sh"
        base = f"FunClash-{version}-{platform}-{edition}-{arch}"
        Path("dist").mkdir(exist_ok=True)
        subprocess.run(["bash", Path(__file__).with_name(script), platform, edition, arch,
                        str(Path("dist", base).resolve())], check=True)
        for name in catalog[key].values():
            if not Path("dist", name).stat().st_size:
                raise SystemExit(f"empty product {name}")


if __name__ == "__main__":
    main()
