# XPrice Feishu Exporter 增强功能 Spec

## 1. 功能定位

`Feishu Exporter` 是“报告生成后”的可选增强功能，不是默认必经步骤。

核心原则：

1. 先生成本地报告（Markdown + 图资源）
2. 再提示用户是否生成飞书文档
3. 用户明确同意后才执行飞书 API 写入

## 2. 触发时机

当 `pricing-report.md` 生成完成后，系统进入 `post_report_actions`。

必须提示：

`报告已生成，是否同步生成飞书文档？`

可选项：

1. `是，立即生成`
2. `否，仅保留本地文件`

默认推荐选项：`否，仅保留本地文件`

## 3. 输入与输出

### 3.1 输入

必需输入：

1. `data/reference/pricing-report.md`
2. `data/reference/pricing-report-assets/*.png` 或 `*.svg`

可选输入：

1. `data/reference/pricing-report-mermaid.md`
2. `data/artifacts/final-recommendation.json`

运行配置输入：

1. 飞书应用 `app_id`
2. 飞书应用 `app_secret`
3. 目标文档空间或目标父节点 ID

### 3.2 输出

生成成功后输出：

1. 飞书文档 URL
2. 文档 token
3. 导出日志：`data/reference/feishu-export-log.json`

日志最小字段：

1. `exported_at`
2. `report_path`
3. `document_token`
4. `document_url`
5. `status`
6. `errors`

## 4. 运行流程

1. 校验本地报告文件存在
2. 扫描图资源并建立映射
3. 弹出/返回用户确认提示
4. 若用户选择“否”，直接结束，不调用任何飞书 API
5. 若用户选择“是”，执行鉴权
6. 创建飞书文档
7. 将报告内容按块写入（标题、段落、表格、图片）
8. 回填导出日志
9. 返回飞书链接

## 5. 文档块映射规则

将 `pricing-report.md` 按段落解析为块：

1. `#` 映射为一级标题块
2. `##` 映射为二级标题块
3. 普通文本映射为正文段落块
4. Markdown 表格映射为飞书表格块
5. 图片引用映射为“上传文件 + 图片块”
6. 代码块默认映射为代码块；Mermaid 代码块默认跳过（由图片替代）

## 6. 错误处理与回退

1. 鉴权失败：终止并返回错误，不重试写文档
2. 图片上传失败：保留正文，图片位置插入“图片上传失败占位说明”
3. 单个块写入失败：记录错误并继续写后续块，最终状态标记 `partial_success`
4. 如果用户未确认，不允许自动重试导出

## 7. 配置建议

建议新增配置项（可放环境变量或配置文件）：

1. `XPRICE_FEISHU_ENABLED`：是否启用增强功能
2. `XPRICE_FEISHU_APP_ID`
3. `XPRICE_FEISHU_APP_SECRET`
4. `XPRICE_FEISHU_PARENT_NODE`
5. `XPRICE_FEISHU_TIMEOUT_SECONDS`（默认 30）

## 8. 交互契约（必须）

报告生成完成后，必须返回如下文案之一：

1. `报告已生成：{path}。是否同步生成飞书文档？[是/否]`
2. `报告已生成：{path}。飞书增强功能未启用，跳过导出。`

如果用户回复：

1. `是`：进入导出
2. `否`：结束并提示本地文件路径

## 9. 最小实现接口（建议）

```python
def generate_pricing_report(...) -> Path:
    """生成本地报告并返回路径。"""


def maybe_export_to_feishu(report_path: Path, *, ask_user: bool = True) -> dict:
    """在报告生成后询问用户是否导出飞书；仅在确认后执行。"""
```

返回字典建议字段：

1. `prompted`: bool
2. `user_choice`: `yes` / `no` / `not_asked`
3. `exported`: bool
4. `document_url`: str
5. `errors`: list[str]

## 10. 验收标准

1. 报告生成后一定会出现“是否生成飞书文档”提示（启用增强功能时）
2. 用户选择“否”时，不触发飞书 API 调用
3. 用户选择“是”时，能返回可访问的飞书文档链接
4. 导出日志文件存在且字段完整
5. 导出失败不会影响本地报告产出