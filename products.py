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
    ("macos", "arm64"): ("Mac · Apple Silicon", ("full", "lite", "controller"), ("dmg", "zip")),
    ("android", "arm64"): ("Android 8+ · ARM64", ("full", "controller"), ("apk",)),
    ("linux", "x64"): ("Linux / NAS · x64", ("full", "lite"), ("tar.gz",)),
    ("linux", "arm64"): ("Linux / NAS · ARM64", ("full", "lite"), ("tar.gz",)),
    ("web", "any"): ("Web · 通用", ("panel",), ("zip",)),
}


def products(version):
    for (platform, arch), (_, editions, formats) in TARGETS.items():
        for edition in editions:
            base = f"FunClash-{version}-{platform}-{edition}-{arch}"
            yield (platform, edition, arch), {ext: f"{base}.{ext}" for ext in formats}


def downloads(version, catalog):
    url = f"https://github.com/farfarfun/funclash/releases/download/v{version}"
    print(f"## 下载 v{version}\n")
    print("| 平台 | " + " | ".join(f"{label} `{key}`" for key, label in EDITIONS.items()) + " |")
    print("| --- " * (1 + len(EDITIONS)) + "|")
    for (platform, arch), (label, _, _) in TARGETS.items():
        row = [label]
        for edition in EDITIONS:
            files = catalog.get((platform, edition, arch), {})
            row.append(" · ".join(f"[{ext.upper()}]({url}/{name})" for ext, name in files.items()) or "—")
        print("| " + " | ".join(row) + " |")
    print(f"\n[SHA-256 校验]({url}/SHA256SUMS) · [源码版本]({url}/commits.txt) · "
          "[所有版本](https://github.com/farfarfun/funclash/releases)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["build", "list", "files", "table"])
    parser.add_argument("target", nargs="*", metavar="PLATFORM EDITION ARCH")
    parser.add_argument("--version")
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
        print("commits.txt", *names, sep="\n")
    elif args.command == "table":
        downloads(version, catalog)
    else:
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
