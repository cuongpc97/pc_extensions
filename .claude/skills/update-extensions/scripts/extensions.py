#!/usr/bin/env python3
"""Kiểm tra và nâng cấp nguồn truyện theo bản gốc.

  extensions.py check               so sánh với bản gốc, không sửa file nào
  extensions.py update <folder>...  nâng cấp các folder được nêu
"""
import io
import json
import re
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
ROOT = SKILL.parents[2]
CATALOG = ROOT / "plugin.json"
README = ROOT / "README.md"
MAX_BYTES = 16 * 1024 * 1024  # leech_js cũng chỉ nhận ZIP tới 16 MB


def read_package(data):
    """Trả về (manifest, {tên file: nội dung}), báo lỗi nếu app không dùng được gói này."""
    files = {}
    with zipfile.ZipFile(io.BytesIO(data)) as package:
        for name in package.namelist():
            if name in ("plugin.json", "icon.png") or re.fullmatch(r"src/[\w.-]+\.js", name):
                files[name] = package.read(name)
    manifest = json.loads(files["plugin.json"])
    if type(manifest["metadata"]["version"]) is not int:
        raise ValueError("version không phải số nguyên")
    scripts = manifest["script"]
    if not {"toc", "chap"} <= scripts.keys():
        raise ValueError("thiếu script toc hoặc chap")
    missing = [s for s in scripts.values() if f"src/{s}" not in files]
    if missing:
        raise ValueError(f"thiếu file {', '.join(missing)}")
    return manifest, files


def download(url):
    with urllib.request.urlopen(url, timeout=20) as response:
        data = response.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("ZIP quá lớn")
    return data


def inspect(folder, url, entry):
    """So sánh một nguồn với bản gốc."""
    result = {"folder": folder, "name": entry["name"], "author": entry["author"],
              "website": entry["source"], "current": entry["version"], "upstream_url": url}
    try:
        data = download(url)
        manifest, files = read_package(data)
    except Exception as error:  # Một nguồn lỗi thì vẫn kiểm tra tiếp các nguồn khác
        return result | {"status": "error", "error": f"{type(error).__name__}: {error}"}, None

    old_manifest, old_files = read_package((ROOT / folder / "plugin.zip").read_bytes())
    old, new = old_manifest["metadata"], manifest["metadata"]
    changed = sorted(n for n in old_files.keys() | files.keys() if old_files.get(n) != files.get(n))
    if new["version"] > entry["version"]:
        status = "update"
    elif new["version"] < entry["version"]:
        status = "older"
    else:
        status = "changed_same_version" if changed else "latest"
    return result | {
        "latest": new["version"],
        "status": status,
        "encrypted": new.get("encrypt") is True,
        "nsfw": new.get("nsfw") is True,
        "changed_files": changed,
        "metadata_changes": {
            key: [old.get(key), new.get(key)]
            for key in sorted((old.keys() | new.keys()) - {"version"})
            if old.get(key) != new.get(key)
        },
    }, (data, files)


def load():
    sources = json.loads((SKILL / "sources.json").read_text("utf-8"))
    catalog = json.loads(CATALOG.read_text("utf-8"))
    entries = {e["path"].split("/")[-2]: e for e in catalog["data"]}
    if sources.keys() != entries.keys():
        sys.exit(f"sources.json và plugin.json không khớp: {sorted(sources.keys() ^ entries.keys())}")
    return sources, catalog, entries


def apply(folder, entry, version, package):
    data, files = package
    target = ROOT / folder
    shutil.rmtree(target / "src")
    (target / "src").mkdir()
    (target / "plugin.zip").write_bytes(data)
    for name, content in files.items():
        (target / name).write_bytes(content)
    # Chỉ sửa version, tên hiển thị và link là của app nên phải giữ nguyên
    entry["version"] = version


def update_readme(folder, version):
    text = README.read_text("utf-8")
    text, count = re.subn(rf"(\| `{re.escape(folder)}` \| )\d+( \|)", rf"\g<1>{version}\g<2>", text)
    README.write_text(text, "utf-8")
    if count != 1:
        print(f"Không thấy {folder} trong bảng của README.md, cần sửa tay", file=sys.stderr)


def main():
    command, *folders = sys.argv[1:] or [""]
    if command not in ("check", "update") or (command == "update") != bool(folders):
        sys.exit(__doc__)
    sources, catalog, entries = load()
    folders = list(dict.fromkeys(folders)) or list(sources)
    if unknown := [f for f in folders if f not in sources]:
        sys.exit(f"Không có nguồn: {', '.join(unknown)}")
    if command == "update":
        dirty = subprocess.run(["git", "status", "--porcelain", "--", *folders], cwd=ROOT,
                               capture_output=True, text=True, check=True).stdout
        if dirty:
            sys.exit(f"Có thay đổi chưa commit, dừng lại để không ghi đè:\n{dirty}")

    with ThreadPoolExecutor(8) as pool:
        results = list(pool.map(lambda f: inspect(f, sources[f], entries[f]), folders))
    if command == "check":
        print(json.dumps([r for r, _ in results], ensure_ascii=False, indent=2))
        return

    if bad := [r for r, _ in results if r["status"] != "update"]:
        sys.exit("Không nâng cấp nguồn nào vì có nguồn không có bản mới hoặc bị lỗi:\n"
                 + "\n".join(f"{r['folder']}: {r.get('error', r['status'])}" for r in bad))
    for result, package in results:
        folder, version = result["folder"], result["latest"]
        apply(folder, entries[folder], version, package)
        CATALOG.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", "utf-8")
        update_readme(folder, version)
        print(f"{result['name']}: {result['current']} -> {version}")


if __name__ == "__main__":
    main()
