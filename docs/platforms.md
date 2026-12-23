# 各平台使用方法

## 一、网页或 App 对话（最简单）

适用于 DeepSeek、Kimi、豆包、通义千问、智谱清言、腾讯元宝、文心、ChatGPT、Claude、Gemini 等。

1. 打开网页写作台（仓库根目录 `index.html`，或发布后的 GitHub Pages），选口、选学科、填材料，点“复制 Prompt”；也可以在 [Prompt 索引](../prompts/README.md) 里直接复制；
2. 新建对话，粘贴后发送；
3. 没填材料的，按它的提问补充。

建议：

- 每个口、每个阶段开一个新对话；整本修改用长上下文模型。
- 上传 PDF 或 Word 草稿时，先说明“只基于文件内容，不要补充我没写的数据”。
- 开启联网搜索时，要求模型给每篇文献附可点击的链接，并自己逐条核对。
- 平台如果提供“不将对话用于训练”之类的选项，按需开启；未发表数据不要上传。

## 二、自定义智能体平台

适用于扣子（Coze）、Dify、GPTs，以及其他支持“系统提示词／人设”的平台。

- 把对应口的 Prompt 粘贴到“人设与回复逻辑”或系统提示词中。
- 部分平台对指令长度有上限（例如 GPTs 的指令约为 8000 字符），这时用“精简版”（控制在约 7500 字以内），并把 `skills/cn-grant-writer/references/` 中需要的文件（口文件、`disciplines/` 中你的学科档案、章节指南）作为知识库上传。
- 想做一个覆盖所有口的智能体，用 [通用入口](../prompts/00-universal.md)，平台允许的话再把全部口文件作为知识库。

## 三、读取 SKILL.md 的智能体和编程工具

一条命令安装（需要 Node.js），工具会自动识别 `skills/` 中的 <!--N:skills-->7<!--/N--> 个技能：

```bash
npx skills add leixingxing1/CN-Grant-Skills
```

常用参数：

| 需求 | 参数 |
|---|---|
| 只装到某个工具 | `-a claude-code`、`-a codex`、`-a cursor`、`-a gemini-cli`、`-a qwen-code`、`-a kimi-cli` 等 |
| 装到用户目录（所有项目可用） | `-g` |
| 只装部分技能 | `--skill cn-grant-writer --skill cn-grant-humanizer` |
| 先看看有哪些技能 | `--list` |
| 跳过确认 | `-y` |

完整的工具列表和参数以 skills 命令行工具的文档为准。

**Claude Code 插件市场**（仓库里要有 `.claude-plugin/marketplace.json` 这个隐藏文件才能用；没有就用上面的命令）：

```text
/plugin marketplace add leixingxing1/CN-Grant-Skills
/plugin install cn-grant-skills@cn-grant-skills
```

**手动安装**：把 `skills/` 下的文件夹复制到工具的技能目录，例如 Claude Code 为 `~/.claude/skills/`（个人）或项目内的 `.claude/skills/`。

**直接在本仓库里用**：把仓库克隆到本地，在仓库目录里运行 Codex、Claude Code 等工具；`AGENTS.md` 和 `CLAUDE.md` 会告诉它去读取 `skills/`。

## 四、Claude 网页版、桌面版

1. 设置 → 功能（Settings → Capabilities）：打开“代码执行与文件创建”；
2. 自定义 → 技能（Customize → Skills）→ “+” → 创建技能 → 上传技能；
3. 上传 [`dist/claude-ai/`](../dist/claude-ai/) 中的 zip，每个 zip 是一个技能，压缩包的顶层就是技能文件夹；
4. 在技能列表里打开开关。对话时直接说需求，也可以点名“用 cn-grant-reviewer 帮我模拟函评”。

自己修改技能后，运行 `python scripts/package_skills.py` 重新打包。团队版、企业版的组织级技能管理，以 Claude 帮助中心的说明为准。

## 五、本地脚本（可选）

| 脚本 | 用途 | 依赖 |
|---|---|---|
| `skills/cn-grant-strategy/scripts/landscape.py` | 分析你检索到的已立项项目，找出最相似的几项 | 标准库 |
| `skills/cn-grant-resubmit/scripts/diff_proposals.py` | 新旧两版对比，提示换皮重投 | 标准库（读 docx 需 python-docx） |
| `skills/cn-grant-humanizer/scripts/consistency_check.py` | 全文一致性：同义重复、术语漂移、字数上限 | 标准库 |
| `skills/cn-grant-compliance/scripts/quota_check.py` | 限项与资格自查 | 标准库 |
| `skills/cn-grant-humanizer/scripts/ai_tells_check.py` | AI味与防御性写作自检，支持修改前后对比 | 标准库（读 docx 需 python-docx） |
| `skills/cn-grant-figures/scripts/gantt.py` | 年度计划甘特图 | matplotlib |
| `skills/cn-grant-figures/scripts/roadmap_to_mermaid.py` | 研究内容转技术路线图 | 标准库 |
