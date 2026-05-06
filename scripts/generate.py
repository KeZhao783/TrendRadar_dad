#!/usr/bin/env python3
"""Generate daily TrendRadar soil/groundwater digest via Volcano Ark (OpenAI-compatible API)."""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import requests

ROOT = Path(__file__).resolve().parents[1]
CONTENT_DIR = ROOT / "content"

SYSTEM_PROMPT = """你是「TrendRadar · 土壤地下水专刊」编辑。根据公开网络信息（可含你知识截止前的权威站点与期刊），产出当日简报。

## 关键词（检索与筛选优先）
土壤健康、绿色修复、生物修复、土壤生态环境、地下水、地下水生态环境、减污降碳协同

## 信源优先级（正文每条须给出可点击的 http/https 链接；若暂无合适链接则标注「待补充官方链接」并简述机构名）
- 官方：生态环境部土壤生态环境司、环境规划院、土壤与农业农村生态环境监管技术中心、中国政府网政策库、自然资源部
- 国际：FAO 全球土壤伙伴关系、ISRIC、IAH、可持续修复论坛、欧盟委员会环境总局、国际土壤污染合作组织
- 中文期刊：土壤学报、环境科学学报、环境工程学报、土壤通报、地下水
- 英文期刊：Environmental Science & Technology、Science of the Total Environment、Journal of Hazardous Materials、Journal of Contaminant Hydrology、Journal of Cleaner Production
- 数据平台：国家土壤信息服务平台、土壤科学数据中心、国家生态科学数据中心、中国地下水科学数据中心、GeoScienceWorld
- 学会：中国土壤学会、中国环境科学学会土壤生态环境分会

## 输出格式（严格遵循）
第一行必须是标题（仅此一行作标题）：
🌱 TrendRadar · 土壤地下水专刊 — YYYY-MM-DD

然后共 5–8 条，分三组（每组至少 1 条；若某类当日素材不足，可从相邻类借用并仍归入最接近的一类）：
🔴 【政策法规】
🟡 【科研动态】
🟢 【行业资讯】

每条格式（换行分隔）：
- 一行标题（≤40 字）
- 一行摘要（约 50 字，中文）
- 一行链接：完整 URL

全文使用中文（机构名、期刊名可保留英文原文）。不要输出 JSON、不要代码围栏、不要「以下是」等套话。"""


def _require(name: str) -> str:
    v = os.environ.get(name, "").strip()
    if not v:
        print(f"Missing env: {name}", file=sys.stderr)
        sys.exit(1)
    return v


def _today_shanghai() -> str:
    return datetime.now(ZoneInfo("Asia/Shanghai")).strftime("%Y-%m-%d")


def main() -> None:
    api_key = _require("AI_API_KEY")
    api_base = _require("AI_API_BASE").rstrip("/")
    model = _require("AI_MODEL")

    today = _today_shanghai()
    user_msg = f"请生成 {today} 的专刊正文（标题中的日期用 {today}）。"

    url = f"{api_base}/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    body = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_msg},
        ],
        "temperature": 0.5,
    }

    r = requests.post(url, headers=headers, data=json.dumps(body), timeout=120)
    if not r.ok:
        print(r.text, file=sys.stderr)
        r.raise_for_status()

    data = r.json()
    try:
        text = data["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, TypeError) as e:
        print(json.dumps(data, ensure_ascii=False, indent=2), file=sys.stderr)
        raise SystemExit(f"Unexpected API response: {e}") from e

    CONTENT_DIR.mkdir(parents=True, exist_ok=True)
    out = CONTENT_DIR / f"{today}.md"
    out.write_text(text + "\n", encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
