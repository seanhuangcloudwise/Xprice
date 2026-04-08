"""Feishu exporter for pricing report markdown.

Usage:
  XPRICE_FEISHU_APP_ID=... \
  XPRICE_FEISHU_APP_SECRET=... \
  XPRICE_FEISHU_PARENT_NODE=... \
  /path/to/python src/reporting/feishu_exporter.py
"""

from __future__ import annotations

import json
import os
from datetime import datetime, UTC
from pathlib import Path
from urllib import request
from urllib.error import HTTPError


def _post_json(url: str, payload: dict, headers: dict[str, str] | None = None) -> dict:
    req = request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", **(headers or {})},
        method="POST",
    )
    try:
        with request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except HTTPError as exc:
        body = exc.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"HTTP {exc.code} {url}: {body}") from exc


def _put_json(url: str, payload: dict, headers: dict[str, str] | None = None) -> dict:
    req = request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", **(headers or {})},
        method="PUT",
    )
    try:
        with request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except HTTPError as exc:
        body = exc.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"HTTP {exc.code} {url}: {body}") from exc


def _tenant_token(app_id: str, app_secret: str) -> str:
    res = _post_json(
        "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",
        {"app_id": app_id, "app_secret": app_secret},
    )
    if res.get("code") != 0:
        raise RuntimeError(f"tenant_access_token failed: {res}")
    return res["tenant_access_token"]


def _create_doc(token: str, parent_node: str, title: str) -> tuple[str, str | None]:
    res = _post_json(
        "https://open.feishu.cn/open-apis/docx/v1/documents",
        {"folder_token": parent_node, "title": title},
        headers={"Authorization": f"Bearer {token}"},
    )
    if res.get("code") != 0:
        raise RuntimeError(f"create document failed: {res}")
    data = res.get("data", {}).get("document", {})
    return data.get("document_id", ""), data.get("url")


def _put_raw_content(token: str, document_id: str, content: str) -> dict:
    res = _put_json(
        f"https://open.feishu.cn/open-apis/docx/v1/documents/{document_id}/raw_content",
        {"content": content},
        headers={"Authorization": f"Bearer {token}"},
    )
    return res


def export_report_to_feishu(report_path: Path) -> dict:
    app_id = os.getenv("XPRICE_FEISHU_APP_ID", "")
    app_secret = os.getenv("XPRICE_FEISHU_APP_SECRET", "")
    parent_node = os.getenv("XPRICE_FEISHU_PARENT_NODE", "")

    if not app_id or not app_secret or not parent_node:
        raise RuntimeError("Missing XPRICE_FEISHU_APP_ID / XPRICE_FEISHU_APP_SECRET / XPRICE_FEISHU_PARENT_NODE")

    content = report_path.read_text(encoding="utf-8")
    title = f"XPrice 定价报告 {datetime.now(UTC).strftime('%Y-%m-%d %H:%M UTC')}"

    tenant_token = _tenant_token(app_id, app_secret)
    document_id, document_url = _create_doc(tenant_token, parent_node, title)
    raw_res = _put_raw_content(tenant_token, document_id, content)

    exported = raw_res.get("code") == 0
    errors: list[str] = []
    if not exported:
        errors.append(f"raw_content failed: {raw_res}")

    result = {
        "exported_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "report_path": str(report_path),
        "document_token": document_id,
        "document_url": document_url or f"https://open.feishu.cn/document/{document_id}",
        "status": "success" if exported else "partial_success",
        "errors": errors,
    }
    return result


def main() -> None:
    report = Path("data/reference/pricing-report.md")
    if not report.exists():
        raise FileNotFoundError(f"Report not found: {report}")

    try:
        out = export_report_to_feishu(report)
    except Exception as exc:
        out = {
            "exported_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "report_path": str(report),
            "document_token": "",
            "document_url": "",
            "status": "failed",
            "errors": [str(exc)],
        }

    log_path = Path("data/reference/feishu-export-log.json")
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    print("✅ Feishu export finished")
    print(f"status={out['status']}")
    print(f"document_token={out['document_token']}")
    print(f"document_url={out['document_url']}")
    if out["errors"]:
        print(f"errors={out['errors']}")


if __name__ == "__main__":
    main()
