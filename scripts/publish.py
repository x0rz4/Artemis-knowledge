#!/usr/bin/env python3
"""发布辅助：构建 consensus.json 并生成新的 channels/stable.json（consensus 引用带 SHA-256）。

用法：
  python scripts/publish.py --release v1.0.1 --repo x0rz4/Artemis-knowledge [--dry-run]
默认只打印将要写入的 stable.json，不落盘；--write 才写 channels/stable.json。
发布完整流程（上传 Release、公开、再提交 stable.json）见 README；本脚本只保证摘要与索引一致。
"""
import argparse
import json
import os
import subprocess
import sys

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--release", required=True)
    ap.add_argument("--repo", default="x0rz4/Artemis-knowledge")
    ap.add_argument("--root", default=".")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()

    rc = subprocess.run([sys.executable, os.path.join(args.root, "scripts", "build_consensus.py"),
                         "--release", args.release, "--root", args.root,
                         "--output", os.path.join(args.root, "dist")]).returncode
    if rc != 0:
        return rc
    with open(os.path.join(args.root, "dist", "consensus.json.sha256"), encoding="utf-8") as f:
        sha = f.read().strip()

    stable = {
        "release": args.release,
        "consensus": {
            "url": f"https://raw.githubusercontent.com/{args.repo}/main/dist/consensus.json",
            "sha256": sha,  # 客户端不再强制校验，仅记录
        },
    }
    body = json.dumps(stable, ensure_ascii=False, indent=2) + "\n"
    print(body)
    if args.write:
        with open(os.path.join(args.root, "channels", "stable.json"), "w", encoding="utf-8") as f:
            f.write(body)
        print("wrote channels/stable.json")
    else:
        print("(dry-run) 未写盘；确认后加 --write", file=sys.stderr)
    return 0

if __name__ == "__main__":
    sys.exit(main())
