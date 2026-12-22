"""Publish a verified initial batch or extend the same stable release."""

from contextlib import redirect_stdout
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

from products import SUPPLEMENTS, batch_files, downloads, metadata, products


def gh(*args):
    return subprocess.check_output(["gh", *args], text=True)


def merge(version, batch, existing, incoming):
    base = set(metadata(version)) | set(batch_files(version, "base"))
    catalog = {name for files in dict(products(version)).values() for name in files.values()}
    if not base.issubset(existing) or existing.keys() - catalog - base:
        raise ValueError("Unexpected release inventory")
    if batch not in SUPPLEMENTS or incoming.keys() != set(metadata(version)) | set(batch_files(version, batch)):
        raise ValueError("Unexpected supplemental files")
    for name in existing.keys() & incoming.keys():
        if existing[name] != incoming[name]:
            raise ValueError(f"Refusing to overwrite {name}")
    return existing | incoming


def verify_manifest(text, existing, incoming):
    recorded = set()
    for line in text.splitlines():
        digest, _, name = line.partition("  ")
        if name in recorded or existing.get(name) != digest:
            raise ValueError("Published checksum mismatch")
        recorded.add(name)
    # An interrupted upload can leave part of this batch ahead of its manifest.
    for name in existing.keys() - recorded:
        if incoming.get(name) != existing[name]:
            raise ValueError("Unrecorded release asset")


def published(tag):
    release = json.loads(gh("api", f"repos/{os.environ['GITHUB_REPOSITORY']}/releases/tags/{tag}"))
    if release["tag_name"] != tag or release["draft"] or release["prerelease"] or release.get("immutable"):
        raise ValueError("Expected a mutable stable release")
    assets = {}
    for asset in release["assets"]:
        if asset["name"] == "SHA256SUMS":
            continue
        digest = asset.get("digest") or ""
        if asset["state"] != "uploaded" or not asset["size"] or not re.fullmatch("sha256:[0-9a-f]{64}", digest):
            raise ValueError("Incomplete release asset")
        assets[asset["name"]] = digest[7:]
    return assets


def main():
    tag, batch = os.environ["TAG"], os.environ["BATCH"]
    version = tag[1:]
    dist = Path("dist")
    sums = dist / "SHA256SUMS"
    incoming = {}
    for file in dist.iterdir():
        if file != sums:
            with file.open("rb") as source:
                incoming[file.name] = hashlib.file_digest(source, "sha256").hexdigest()
    expected = set(metadata(version)) | set(batch_files(version, batch))
    if incoming.keys() != expected:
        raise ValueError("Batch catalog mismatch")
    if batch == "base":
        combined = incoming
    else:
        existing = published(tag)
        combined = merge(version, batch, existing, incoming)
        manifest = gh("release", "download", tag, "--pattern", "SHA256SUMS", "--output", "-")
        verify_manifest(manifest, existing, {name: incoming[name] for name in batch_files(version, batch)})
        missing = sorted(incoming.keys() - existing.keys())
        if missing:
            gh("release", "upload", tag, *(str(dist / name) for name in missing))
        if published(tag) != combined:
            raise ValueError("Unexpected uploaded asset digests")
    sums.write_text("".join(f"{digest}  {name}\n" for name, digest in sorted(combined.items())))
    with Path("release.md").open("w") as output, redirect_stdout(output):
        downloads(version, dict(products(version)), set(combined))
        print()
        print(Path("notes.md").read_text().rstrip())
    if batch == "base":
        gh("release", "create", tag, *map(str, dist.iterdir()), "--verify-tag", "--latest",
           "--title", f"FunClash {tag}", "--notes-file", "release.md")
    else:
        gh("release", "upload", tag, str(sums), "--clobber")
        gh("release", "edit", tag, "--notes-file", "release.md")


if __name__ == "__main__":
    main()
