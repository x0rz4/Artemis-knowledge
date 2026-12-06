# Artemis Knowledge — 社区共识知识库

Artemis 官方「社区共识知识库（共识库）」的独立发布仓，独立于主程序发布。

它承载**经审核的渗透测试方法论、工具使用技巧、处置经验与优化办法**，以结构化条目沉淀；
客户端（Artemis）读取公开稳定索引 `channels/stable.json` 的 `consensus` 引用，校验 SHA-256 后
把条目写入本地知识库（`origin='community'`、`status='approved'`），供 Agent 检索与决策。

> 与 [Artemis-registry](https://github.com/x0rz4/Artemis-registry)（工具/Skill/MCP 的二进制与打包分发）
> 分工：本仓只放**知识内容（纯文本 + 结构化 JSON）**，不分发任何可执行体，不引入第三方计费托管服务。

## 目录

| 路径 | 作用 |
| --- | --- |
| `entries/<domain>/<slug>.json` | 单条共识条目（真源，人工审校后入库） |
| `packaging/consensus-lock.json` | 当前发布快照：条目清单 + 版本 + 内容 SHA-256 |
| `channels/stable.json` | 稳定索引：`{release, consensus:{url,sha256}}`，客户端只读这一个文件 |
| `scripts/build_consensus.py` | 校验+打包 `consensus.json`（内容摘要、字段白名单、去重、无凭据扫描） |
| `scripts/validate.py` | 本地/CI 校验（含真实凭据/公网 IP/破坏性内容扫描） |
| `scripts/publish.py` | 发布辅助（写 lock、算摘要） |
| `.github/workflows/release.yml` | 打 tag 时校验并产出 Release 资产 |

## 条目结构（entries/*.json）

```json
{
  "id": "nmapping-top-ports-first",
  "title": "先 top-ports 快扫再全端口，降低噪声与耗时",
  "description": "一句话摘要（<=200 字）",
  "detail": "完整方法论：适用场景 / 步骤 / 判定标准 / 失败处置 / 证据要点",
  "commands": ["nmap -sT --top-ports 100 -T4 <host>"],
  "tags": ["nmap", "扫描节奏", "OPSEC"],
  "layer": "general",
  "products": ["nmap"],
  "vuln_classes": [],
  "platforms": ["linux"],
  "cve_ids": [],
  "license": "",
  "quality": 0.8,
  "author": "handle-or-anon"
}
```

- `id`：全库稳定唯一键（跨 Release 不变；同 id = 同一条目的更新）。
- `layer` ∈ `general | object | infra | weakness | evidence`。
- `quality`：0..1，人工评估的可信/可用度，客户端按它排序。
- 条目**不得**含真实凭据、目标私有数据、公网 IP 列表或可执行载荷；`validate.py` 会拦截。

## 发布

1. 新增/修改 `entries/**` 与本仓 `packaging/consensus-lock.json` 中对应条目；
2. `python scripts/validate.py`（本地），`python -m unittest discover -s scripts -p 'test_*.py' -v`；
3. 提交，打语义版本 tag（如 `v1.0.1`），推送 tag；
4. Actions 校验并打包：生成 `consensus.json`（`{release, items:[...]}`）与内容摘要，产出 Release；
5. 重新下载比对摘要，公开 Release，最后提交 `channels/stable.json` 的 `consensus.{url,sha256}`。

客户端协议见 `docs/PROTOCOL.md`；对齐主程序契约见主仓
[packaging/REGISTRY-CONTENT.md](https://github.com/x0rz4/Artemis/blob/main/packaging/REGISTRY-CONTENT.md)。

## 许可

条目文本以 AGPL-3.0 发布（与 Artemis 主程序一致）；引用第三方资料的条目须在 `references` 标注
来源与许可。工具仅用于获得授权的环境。

## 贡献

欢迎提交条目：Fork → 新增 `entries/<domain>/<slug>.json` → 通过 `validate.py` → PR。审核通过后
进入下一个 Release，所有 Artemis 实例即可云同步到该共识。
