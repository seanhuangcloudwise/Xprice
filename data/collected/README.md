# Agent采集数据存储

## 目录结构

```
collected/
├── competitor/          # 竞品市调数据
│   ├── direct/         # 直接竞争对手（AI巡检机器人）
│   ├── indirect/       # 间接竞争/替代方案（外包服务、CCTV等）
│   └── competitors-summary.yaml
│
├── market/             # 市场规模数据
│   ├── commercial-idc.yaml
│   ├── financial-edc.yaml
│   └── market-sizing-summary.yaml
│
├── industry/           # 行业基准数据
│   ├── benchmarks.yaml
│   └── sources.yaml
│
└── pricing/            # 定价推导数据
    ├── wtp-summary.yaml
    └── derivation-log.yaml
```

## 数据格式约定

### 必需meta字段（所有采集文件）

```yaml
_metadata:
  collected_at: "2026-04-08T10:30:00Z"    # ISO 8601
  collected_by: "Collector Agent"          # Agent名称
  source_type: "public"                    # public | manual | inference
  confidence: 0.75                         # 0-1 信心分数
  valid_from: "2026-04-01"                 # 数据有效期 (可选)
  valid_to: "2026-07-01"
```

### 推荐字段

```yaml
source_url: "https://..."
source_channel: "official website | news | report"
methodology: "采集方法描述"
notes: "备注"
analyst_notes: "分析师评语"
```

## 落盘规范

| 目录 | 文件命名 | 更新频率 | 负责Agent |
|------|---------|---------|-----------|
| competitor/direct/ | `{company}-{product}.yaml` | 按需 | Collector |
| competitor/indirect/ | `{solution-type}.yaml` | 按需 | Collector |
| market/ | `{segment-id}.yaml` | 季度 | Collector |
| industry/ | `benchmarks.yaml` | 季度 | Collector |
| pricing/ | `wtp-summary.yaml` | 每次推导 | Strategist |

## 集成流程

```
User Input (raw/) + Collected Data (collected/)
    ↓
    Strategist Agent reads both
    ↓
    Consolidate into market-context
    ↓
    Validate against schema
    ↓
    Generate artifacts/market-context.json
```

## 质量检查

采集完成后验证：
- [ ] 所有文件都有_metadata字段
- [ ] confidence >= 0.70（高质量期望）
- [ ] source_url指向真实来源
- [ ] 数据与schema定义一致
- [ ] 无硬编码路径（相对路径优先）

## 示例

参见各目录下的 `.template.yaml` 文件获取完整模板。
