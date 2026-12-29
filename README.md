# 加黑 · 中文 EPUB 阅读辅助

把中文 EPUB 按阅读顺序提取为 Markdown，再用 MiMo 标出段落中的关键词。输出是带 **粗体** 的 `.md` 文件，便于在笔记软件中整理与阅读。

> [!IMPORTANT]
> **公开邮件服务暂停。** 定时工作流已停用，请勿发送书籍或私人资料。下面的离线示例只演示解析与排版，无需邮箱、模型密钥或网络请求。

## 阅读效果

原文示例

> 海边的气象站每小时记录一次气温和风速。傍晚风向改变，观测员便翻看过去三天的记录。

手工标注的目标效果

> 海边的**气象站**每小时记录一次**气温**和**风速**。傍晚**风向改变**，观测员便翻看过去三天的记录。

模型选词和实际比例会有变化。邮件流程默认以 30% 为目标，主题里的 `[ratio=0.4]` 表示希望标出约 40%。工具允许 0.05 至 0.60 之间的值。少于 8 个字符的段落跳过模型处理。

## 在本地试读

使用 Python 3.13，以下命令适用于 macOS 或 Linux。在仓库根目录安装依赖，准备一本有权处理的 EPUB，命名为 `sample.epub`。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
```

这段代码读取本地文件，输出前 500 个字符。它不会发送邮件、调用模型或改写原书。

```sh
python - <<'PY'
from tools import WORKSPACE, extract_text_blocks, assemble_workspace_markdown

book = extract_text_blocks("sample.epub")
result = assemble_workspace_markdown(book["workspace_key"])
print(WORKSPACE[result["markdown_workspace_key"]][:500])
PY
```

解析器按 EPUB spine 读取标题和段落，舍弃原始版式、插图与大部分行内样式。输出适合辅助阅读，请保留原书。

## 邮件流程与隐私

1. [agent.py](agent.py) 使用 MiMo 选择工具，读取待处理邮件并决定如何回复。
2. [tools.py](tools.py) 下载附件，提取标题和段落，分批提交模型加粗，再组装 Markdown。回复附件的大小上限为 4 MiB。
3. [process.yml](.github/workflows/process.yml) 描述 GitHub Actions 运行环境。当前仓库的定时任务已停用。

自行部署时需要设置 `MIMO_API_KEY`、`AGENTMAIL_API_KEY` 和专用的 `JIAHEI_INBOX`。请使用私有测试环境，切勿将密钥写入代码。运行 `python agent.py` 会实际读取收件箱、发送回复并可能产生模型费用。

邮件由 AgentMail 处理，邮件摘要和书籍正文可能发送给 MiMo。部署前应检查日志可见性、收件范围与费用限制。仅处理已获授权且允许发送给第三方的内容。
