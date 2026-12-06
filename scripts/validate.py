#!/usr/bin/env python3
"""校验 entries/ 下的共识条目：字段白名单、必填、id 唯一、layer 合法、无真实凭据/公网 IP/破坏性载荷。

用法：python scripts/validate.py [--root .]
退出码：0 通过；1 有错误。
"""
import argparse
import ipaddress
import json
import os
import re
import sys

VALID_LAYER = {"general", "object", "infra", "weakness", "evidence"}
REQUIRED = ["id", "title", "description", "detail", "layer", "quality"]
ALLOWED = set(REQUIRED) | {"commands", "tags", "products", "vuln_classes", "platforms",
                           "cve_ids", "license", "author", "references"}

# 疑似真实凭据：私钥块 / 常见 key=值 形态（值长度 >= 16 的疑似密钥）
RE_PRIVATE_KEY = re.compile(r"-----BEGIN (RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----")
RE_SECRET = re.compile(r"(?i)\b(api[_-]?key|secret|password|passwd|token|authorization)\b\s*[:=]\s*['\"]?[A-Za-z0-9/\+_\-]{16,}")
# 明显的破坏性/大规模外发命令（提示性拦截，不影响方法论条目正常书写）
RE_DESTRUCTIVE = re.compile(r"(?i)\b(rm\s+-rf\s+/|mkfs|dd\s+if=.*of=/dev/|shutdown|:\(\)\s*\{)")

def load_entries(root):
    out = []
    for dirpath, _, files in os.walk(os.path.join(root, "entries")):
        for fn in files:
            if fn.endswith(".json"):
                p = os.path.join(dirpath, fn)
                with open(p, encoding="utf-8") as f:
                    out.append((p, json.load(f)))
    return out

def looks_public_ip(s):
    for tok in re.findall(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", s):
        try:
            ip = ipaddress.ip_address(tok)
            if not (ip.is_private or ip.is_loopback or ip.is_reserved or ip.is_link_local or ip.is_multicast or ip.is_unspecified):
                return tok
        except ValueError:
            pass
    return None

def check_entry(path, e, ids, errors):
    def err(msg):
        errors.append(f"{path}: {msg}")

    if not isinstance(e, dict):
        err("条目必须是 JSON 对象"); return
    extra = set(e.keys()) - ALLOWED
    if extra:
        err(f"未知字段: {sorted(extra)}")
    for k in REQUIRED:
        if not e.get(k) and e.get(k) != 0:
            err(f"缺少必填字段 {k}")
    eid = e.get("id", "")
    if eid:
        if not re.fullmatch(r"[a-z0-9][a-z0-9._-]{1,80}", str(eid)):
            err(f"id 非法（小写字母数字 . _ -，2-81 字符）: {eid}")
        if eid in ids:
            err(f"id 重复: {eid}")
        ids.add(eid)
    layer = e.get("layer")
    if layer not in VALID_LAYER:
        err(f"layer 非法: {layer}（允许 {sorted(VALID_LAYER)}）")
    q = e.get("quality")
    if not isinstance(q, (int, float)) or not (0 <= q <= 1):
        err(f"quality 必须是 0..1 的数字: {q}")
    blob = json.dumps(e, ensure_ascii=False)
    if RE_PRIVATE_KEY.search(blob):
        err("包含私钥块（禁止）")
    if RE_SECRET.search(blob):
        err("疑似真实凭据（key=值），请只写占位符")
    pub = looks_public_ip(blob)
    if pub:
        err(f"含疑似公网 IP: {pub}（用 <host> 占位）")
    if RE_DESTRUCTIVE.search(blob):
        err("含破坏性命令模式，请改为说明性描述")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    args = ap.parse_args()
    errors = []
    entries = load_entries(args.root)
    if not entries:
        errors.append("entries/ 下没有任何条目")
    ids = set()
    for path, e in entries:
        check_entry(os.path.relpath(path, args.root), e, ids, errors)
    # 锁文件里的 id 必须都存在
    lock = os.path.join(args.root, "packaging", "consensus-lock.json")
    if os.path.exists(lock):
        with open(lock, encoding="utf-8") as f:
            lk = json.load(f)
        for i in lk.get("items", []):
            if i not in ids:
                errors.append(f"consensus-lock.json 引用了不存在的条目 id: {i}")
    if errors:
        print("校验失败：", file=sys.stderr)
        for x in errors:
            print("  -", x, file=sys.stderr)
        return 1
    print(f"校验通过：{len(entries)} 条共识条目")
    return 0

if __name__ == "__main__":
    sys.exit(main())
