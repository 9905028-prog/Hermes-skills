# Annual Reports Download Skill

用于（批量）下载中国 A 股上市公司官方年度报告 PDF 的 Codex Skill。它会从巨潮资讯网（CNInfo）披露数据中检索指定公司和年度的年度报告正文，下载 PDF，并生成包含来源链接、公告标题、公告日期、下载状态等信息的 JSON manifest。

## 功能特性

- 支持按公司名称和股票代码下载年度报告 PDF。
- 支持上交所、深交所、北交所 A 股代码。
- 支持单个公司参数或 JSON 文件批量输入。
- 自动识别股票代码后缀：`.SH`、`.SZ`、`.BJ`。
- 优先选择完整年度报告正文，排除摘要、问询函、回复、提示性公告等非正文公告。
- 生成结构化 manifest，便于后续核验、归档或数据处理。

## 目录结构

```text
annual-reports-download-skill/
├── SKILL.md
└── scripts/
    └── download_annual_reports.py
```
## 快捷使用

向你的agent发送以下prompt：
```
参考以下skill https://github.com/justinwujunhao/annual-reports-download-skill ，帮我下载XXXX公司2025年度报告。
```
或者在你的项目文件夹里面列出需要下载的公司清单、所需期间。
```
参考以下skill https://github.com/justinwujunhao/annual-reports-download-skill ，帮我下载excel指定的公司指定期间年报、半年报和季度报告。
```
## 安装（Codex）

将本仓库放到 Codex skills 目录下，例如：

```bash
git clone https://github.com/justinwujunhao/annual-reports-download-skill.git ~/.codex/skills/download-annual-reports
```


