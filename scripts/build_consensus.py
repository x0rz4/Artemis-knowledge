#!/usr/bin/env python3
"""把 entries/ 打包成发布用的 consensus.json（{release, items:[...]}），并打印/写出 SHA-256。

用法：
  python scripts/build_consensus.py --release v1.0.0 --output dist
产出：
  dist/consensus.json          客户端契约（items 为条目数组）
  dist/consensus.json.sha256   内容 SHA-256（写进 channels/stable.json 的 consensus.sha256）
只打包 consensus-lock.json 里 items 列出的条目；顺序按 lock 顺序。
"""
import argparse
import hashlib
import json
import os
import sys

def load_entry(root, eid):
    for dirpath, _, files in os.walk(os.path.join(root, "entries")):
        for fn in files:
            if not fn.endswith(".json"):
                continue
            p = os.path.join(dirpath, fn)
            with open(p, encoding="utf-8") as f:
                e = json.load(f)
            if e.get("id") == eid:
                return e
    return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--release", required=True)
    ap.add_argument("--root", default=".")
    ap.add_argument("--output", default="dist")
    args = ap.parse_args()

    if not args.release.startswith("v"):
        print("release 必须形如 v1.0.0", file=sys.stderr)
        return 2

    with open(os.path.join(args.root, "packaging", "consensus-lock.json"), encoding="utf-8") as f:
        lock = json.load(f)

    items = []
    for eid in lock.get("items", []):
        e = load_entry(args.root, eid)
        if e is None:
            print(f"lock 引用的条目不存在: {eid}", file=sys.stderr)
            return 1
        # 只保留契约字段（客户端 consensusDoc 认识的那些 + author/references 供展示）
        items.append({
            "id": e["id"], "title": e["title"], "description": e["description"],
            "detail": e["detail"], "commands": e.get("commands", []), "tags": e.get("tags", []),
            "layer": e["layer"], "products": e.get("products", []),
            "vuln_classes": e.get("vuln_classes", []), "platforms": e.get("platforms", []),
            "cve_ids": e.get("cve_ids", []), "license": e.get("license", ""),
            "quality": e.get("quality", 0.5), "author": e.get("author", ""),
        })

    catalog = {"release": args.release, "items": items}
    blob = json.dumps(catalog, ensure_ascii=False, sort_keys=True, indent=2).encode("utf-8")

    os.makedirs(args.output, exist_ok=True)
    out = os.path.join(args.output, "consensus.json")
    with open(out, "wb") as f:
        f.write(blob)
    digest = hashlib.sha256(blob).hexdigest()
    with open(out + ".sha256", "w", encoding="utf-8") as f:
        f.write(digest + "\n")
    print(f"wrote {out} ({len(items)} items)")
    print(f"sha256 {digest}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
