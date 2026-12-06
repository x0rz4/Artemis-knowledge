# 客户端协议：consensus 清单

Artemis 主程序通过本仓的稳定索引消费共识库。

## 1. 稳定索引 `channels/stable.json`

客户端只读这一个公开文件（无需 GitHub Token）：

```json
{
  "release": "v1.0.1",
  "consensus": {
    "url": "https://github.com/x0rz4/Artemis-knowledge/releases/download/v1.0.1/consensus.json",
    "sha256": "<64hex>"
  }
}
```

- `url` 必须是同一 Release 的资产；`sha256` 是该资产内容的 SHA-256。
- 客户端校验：URL 与 release 匹配、SHA-256 相符、清单内 `release` 与索引一致，才写入。

## 2. 清单 `consensus.json`

```json
{
  "release": "v1.0.1",
  "items": [
    { "id": "…", "title": "…", "description": "…", "detail": "…",
      "commands": ["…"], "tags": ["…"], "layer": "general",
      "products": [], "vuln_classes": [], "platforms": [], "cve_ids": [],
      "license": "", "quality": 0.8, "author": "" }
  ]
}
```

## 3. 客户端落库语义

- 条目写入本地知识库：`origin='community'`、`status='approved'`、`source='consensus:<id>'`。
- 同 `id` 视为同一条目更新：以云端为准覆盖正文/命令/tags，保留本地 `uses` 与已审核状态。
- 撞本地人工条目（title 归一化后冲突但来源不同）：新建条目加 `~community-N` 后缀避让，不覆盖用户手写知识。
- `quality` 用于排序（同步取 `GREATEST(本地, 云端)`），不回退既有评分。
- 官方尚未发布 `consensus` 引用的旧索引：客户端视为「未发布」，零改动、不报错。

## 4. 排除边界

本清单只含方法论文本，不含真实凭据、目标私有数据、公网 IP 列表或可执行载荷。`validate.py`
与 CI 会拦截私钥块、疑似真实凭据、公网 IP 与破坏性命令模式。
