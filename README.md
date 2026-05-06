# TrendRadar_dad

「TrendRadar · 土壤地下水专刊」：通过 GitHub Actions 在每天北京时间 6:00 调用火山方舟生成简报，并推送到飞书群。

## 本地运行

```bash
pip install -r requirements.txt
export AI_API_KEY=...
export AI_API_BASE=https://ark.cn-beijing.volces.com/api/v3
export AI_MODEL=DeepSeek-V3.2
python scripts/generate.py

export FEISHU_APP_ID=...
export FEISHU_APP_SECRET=...
export FEISHU_CHAT_ID=...
python scripts/push.py
```

生成结果写入 `content/YYYY-MM-DD.md`（目录已加入 `.gitignore`）。

## GitHub Secrets

在仓库 **Settings → Secrets and variables → Actions** 中新建：

| Secret | 说明 |
|--------|------|
| `FEISHU_APP_ID` | 飞书应用 App ID |
| `FEISHU_APP_SECRET` | 飞书应用 App Secret |
| `FEISHU_CHAT_ID` | 目标群 chat_id（`receive_id_type=chat_id`） |
| `AI_API_KEY` | 火山方舟 API Key |
| `AI_API_BASE` | `https://ark.cn-beijing.volces.com/api/v3` |
| `AI_MODEL` | 例如 `DeepSeek-V3.2` |

配置完成后，可在 Actions 里手动运行 **TrendRadar Daily**（`workflow_dispatch`）做联调。

## 定时说明

工作流使用 UTC cron `0 22 * * *`，对应北京时间 **次日 06:00** 所在时刻（与 UTC 的日期差一天属正常现象）。若需严格对齐日历日，可自行改为两次触发或使用带时区的调度方案。

## 仓库

远程：`https://github.com/KeZhao783/TrendRadar_dad`

首次推送示例：

```bash
git init
git add .
git commit -m "feat: init TrendRadar with GitHub Actions auto-push"
git branch -M main
git remote add origin https://github.com/KeZhao783/TrendRadar_dad.git
git push -u origin main
```
