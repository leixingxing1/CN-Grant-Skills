<div align="center">

<img src="assets/banner.svg" alt="CN-Grant-Skills 中文基金本子写作技能包" width="100%">

# CN-Grant-Skills · 中文基金本子写作技能包

**先判断题目值不值得写，再把它写好。**

<!--N:funds-->14<!--/N--> 个口、<!--N:disciplines-->29<!--/N--> 个学科档案、<!--N:prompts-->168<!--/N--> 份专业 Prompt、<!--N:skills-->7<!--/N--> 个技能。国自然、国社科、教育部、省基金、博士后、重点研发、揭榜挂帅都能用，任何大模型都能用。

[![License: MIT](https://img.shields.io/badge/License-MIT-2ea44f)](LICENSE)
[![NSFC 2027](https://img.shields.io/badge/NSFC-2027%20season-1f6feb)](docs/policy-2027.md)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-8250df)](#skills)
[![Any LLM](https://img.shields.io/badge/prompts-any%20LLM-f0883e)](prompts/README.md)

[快速开始](#quickstart) · [写作](#writing) · [提高命中率](#hit-rate) · [按口找 Prompt](#prompts) · [七个技能](#skills) · [常见问题](#faq) · [English](README.en.md)

<a href="https://YOUR_GITHUB_ID.github.io/cn-grant-skills/"><img src="assets/workbench.png" alt="基金本子写作台：选口、选学科、填材料、复制 Prompt" width="92%"></a>

**[打开网页写作台](https://YOUR_GITHUB_ID.github.io/cn-grant-skills/)**：选口、选学科、填材料、一键复制。不安装、不注册，内容只留在你自己的浏览器里。<br>也可以下载仓库，双击根目录的 `index.html`。

</div>

<a id="quickstart"></a>

## 🚀 快速开始

**第一次用，三步就够。**

1. **选口和学科**：在[写作台](https://YOUR_GITHUB_ID.github.io/cn-grant-skills/)里选，或在[下面的表格](#prompts)里点开。
2. **复制 Prompt，粘贴给大模型**：DeepSeek、Kimi、豆包、通义千问、智谱清言、腾讯元宝、ChatGPT、Claude、Gemini 都可以。
3. **把材料接在后面一起发**：照这个格式写几句，空着的它会来问你。

```text
我现在的情况：只有方向／有想法／有草稿／去年没中
研究对象：
我看到的现象或需求：
最接近的工作做到了哪一步：
我的猜想：
手里已有的证据：
```

它收到后会**先洗掉文字里的 AI 味和防御性写作**，再按你这个学科的规矩往下写。

**不知道从哪一步开始？对号入座：**

| 你的情况 | 先用这个 | 会得到什么 |
|---|---|---|
| 只有方向，没有题目 | [选题体检](prompts/cards/18-topic-check.md) | 继续、调整还是暂缓的判断，和收窄后的科学问题 |
| 有想法，还没动笔 | [你的学科版 Prompt](#prompts) | 一张科学问题工作表，然后逐节成文 |
| 有草稿，读着像 AI 写的 | [清洗草稿](prompts/cards/10-clean-draft.md) | 清洗稿、改动对照、需要你补的内容 |
| 写完了，想先被挑毛病 | [函评模拟](prompts/cards/09-review.md) | 分级的问题清单，和最值得改的三处 |
| 去年没中 | [落选复盘](prompts/cards/21-resubmit.md) | 落选主因，和至少一项实质改动 |
| 马上要提交 | [学科硬规则核查](prompts/cards/19-discipline-check.md)、[限项自查](prompts/cards/17-quota.md) | 可能导致不予受理的问题 |

想看一次完整的对话是什么样，读[新手上手](docs/quickstart.md)。

<details>
<summary><b>用 Claude Code、Codex、Cursor、Gemini CLI 等工具：一条命令安装</b></summary>

<br>

需要 Node.js：

```bash
npx skills add YOUR_GITHUB_ID/cn-grant-skills
```

Claude Code 也可以从插件市场安装：

```text
/plugin marketplace add YOUR_GITHUB_ID/cn-grant-skills
/plugin install cn-grant-skills@cn-grant-skills
```

装好后直接说需求，例如：“这个题目值不值得写？”“帮我写国自然青C的立项依据，材料如下。”

</details>

<details>
<summary><b>用 Claude 网页版或桌面版：上传技能</b></summary>

<br>

1. 设置 → 功能（Settings → Capabilities）中打开“代码执行与文件创建”；
2. 自定义 → 技能（Customize → Skills）→ “+” → 创建技能 → 上传技能；
3. 上传 [`dist/claude-ai/`](dist/claude-ai/) 中的 zip，至少传 `cn-grant-writer.zip` 和 `cn-grant-strategy.zip`。

扣子、Dify、GPTs 等平台见[各平台用法](docs/platforms.md)。

</details>

<a id="writing"></a>

## ✍️ 写作

### 从想法到提交，一共七步

| 步骤 | 直接这样说 | 做到什么程度算完成 |
|---|---|---|
| 1 选题关 | “给这个题目做体检，先别写正文” | 说得清问题、最接近的三项工作和一项起点证据 |
| 2 一页纸 | “写成一页纸，我拿去给同行看” | 外行能复述你要弄清什么 |
| 3 工作表 | “填科学问题工作表，缺的问我” | 对象、缺口、猜想、内容、证据连成一条线 |
| 4 写正文 | “按工作表写研究内容” | 每一块都能指回工作表里的一行 |
| 5 函评 | “像严格的评审一样挑毛病” | 致命问题清零，重要问题有对应改动 |
| 6 清洗 | “去掉AI味和防御性写作，对照表给我” | 每句话都有信息，不再处处留退路 |
| 7 合规 | “提交前帮我查一遍” | 【待核】清零，限项、代码、材料、AI 声明都确认 |

第 1 到 3 步决定上限，别跳过。

### 逐节写：评审在这里看什么

| 章节 | 评审在这里看什么 | 卡片 |
|---|---|---|
| 题目 | 一眼看出对象和科学问题，大小与年限相称 | [题目](prompts/cards/01-title.md) |
| 摘要 | 读完能复述问题、猜想和做法 | [摘要](prompts/cards/02-abstract.md) |
| 立项依据 | 为什么非研究这个不可；缺口具体，前两页就看得到 | [立项依据](prompts/cards/03-rationale.md) |
| 科学问题 | 是“不知道什么”，而不是“要做什么” | [科学问题](prompts/cards/04-question.md) |
| 研究内容 | 几块内容围绕同一个问题，块与块之间真的有关系 | [一致性](prompts/cards/05-alignment.md)、[技术路线图](prompts/cards/06-roadmap.md) |
| 特色与创新 | 与最接近的工作差在哪里，能不能检验 | [创新点](prompts/cards/07-innovation.md) |
| 研究基础 | 直接相关的证据，不是论文总数 | [可行性](prompts/cards/08-feasibility.md) |

在写作台的“写作”页里，这些章节都是填空式的：工作表填一次，写每一节都会自动带上。

### 改前改后（虚构示例）

| 问题 | 改前 | 改后 |
|---|---|---|
| 宏大开场 | 随着新能源产业的快速发展，析锂问题受到广泛关注 | 快充后期，石墨负极电位可低于 0 V（相对于锂），金属锂开始析出[1] |
| 层层限定 | 初步结果可能在一定程度上提示该分子或许参与调控 | 预实验（n=3）提示该分子参与这一调控 |
| 处处留退路 | 若实验结果不理想，将改用其他方法 | 若信噪比低于【阈值】，改用离线滴定，时间分辨率下降，但仍能回答第二个问题 |
| 自我降级 | 本研究具有一定的创新性 | 已有判据只适用于新电池；本项目检验老化后判据失效的原因 |

不是所有限定都要删：指向具体样本、条件或证据的要保留。判断方法见[防御性写作](skills/cn-grant-humanizer/references/defensive-writing.md)。

<a id="hit-rate"></a>

## 🎯 怎样提高命中率

没有工具能保证中标，但力气花在哪里，差别很大。公开资料给出的顺序是：

- **问题**：自然科学基金委工作人员分析了 20348 份评议意见，只有 24.1% 认为申请人准确提出了科学问题（[陈越等，2006](https://www.sciengine.com/doi/pdf/866a9ee5875043cfb2ad93903ae5bd42)）。
- **创新、方案、基础**：两项对落选意见的统计里，创新性不足分别约占 78% 和 90%，方案问题约占 75% 和 68%；表达问题排在后面（[来源与局限](ACKNOWLEDGMENTS.md)）。
- **重投**：2026 年集中接收期受理 469429 项、资助 69563 项，约 14.8%（[官方通告](https://www.nsfc.gov.cn/p1/3381/2822/141011.html)）。多数人要投不止一次，关键是每次改的是问题和证据，还是只改了措辞。

所以这个仓库把力气放在四件事上：动笔前的选题关、写作时的学科规矩、提交前的模拟函评、落选后的实质改动。具体方法见[选题与命中诊断](skills/cn-grant-strategy/SKILL.md)和[落选复盘与重投](skills/cn-grant-resubmit/SKILL.md)。

<a id="prompts"></a>

## 📚 按口找 Prompt

点开你的口，再选学科版。学科版写入了硬规则、好题目的样子、设计要点和扣分点；文科按国家社科基金 2026 年的 25 个学科和研究领域编排，任务型项目按技术领域编排，重点是指标怎么写。

<!-- PROMPT_TABLE:START -->
| 资助类别 | 打开 | 可选学科版 |
|---|---|---|
| 🧭 不确定选哪个 | [通用入口](prompts/00-universal.md) | — |
| 🌱 国家自然科学基金 · 青年科学基金项目（C类） | [青C](prompts/nsfc-qn-c.md) | 15 个 |
| 🌳 国家自然科学基金 · 面上项目 | [面上](prompts/nsfc-mianshang.md) | 14 个 |
| 🏔️ 国家自然科学基金 · 地区科学基金项目 | [地区](prompts/nsfc-diqu.md) | 14 个 |
| 🏅 国家自然科学基金 · 青年科学基金项目（A类／B类） | [青A／青B](prompts/nsfc-qn-ab.md) | 15 个 |
| 🎯 国家自然科学基金 · 重点项目 | [重点](prompts/nsfc-zhongdian.md) | 14 个 |
| 🤝 国家自然科学基金 · 联合基金项目 | [联合基金](prompts/nsfc-lianhe.md) | 14 个 |
| 🎓 国家自然科学基金 · 青年学生基础研究项目（博士研究生） | [博士生项目](prompts/nsfc-xuesheng.md) | 14 个 |
| 📜 国家社会科学基金 · 年度项目（重点／一般／青年／西部） | [国社科](prompts/nssfc.md) | 9 个 |
| 🏛️ 教育部人文社会科学研究一般项目（规划基金／青年基金等） | [教育部人文社科](prompts/moe-hss.md) | 9 个 |
| 🗺️ 省／市自然科学基金（通用适配） | [省基金](prompts/provincial-nsf.md) | 14 个 |
| 🧪 中国博士后科学基金及各类博士后／青年人才小额项目（通用） | [博士后基金](prompts/postdoc.md) | 23 个 |
| 🚀 科技部 · 国家重点研发计划（项目／课题／青年科学家项目） | [重点研发](prompts/most-nkrd.md) | 5 个 |
| 🏭 工业和信息化部 · 工业和信息化领域创新任务揭榜挂帅 | [工信部揭榜挂帅](prompts/miit-jbgs.md) | 4 个 |
| ⚙️ 工业和信息化部 · 产业基础再造和制造业高质量发展专项等（项目申请报告类） | [产业专项](prompts/miit-industrial-base.md) | 4 个 |
<!-- PROMPT_TABLE:END -->

想按学科找，看[学科与口的对照表](prompts/README.md)。只处理某一步，用 <!--N:cards-->21<!--/N--> 张[单任务卡片](prompts/cards/README.md)。

<a id="skills"></a>

## 🧰 七个技能

| 技能 | 什么时候用 | 可以这样说 |
|---|---|---|
| [`cn-grant-strategy`](skills/cn-grant-strategy/) 🆕 | 动笔之前：选题体检、问题收窄、查新、选口选代码、预实验排序、一页纸 | “这个题目能不能中”“今年投还是明年投” |
| [`cn-grant-writer`](skills/cn-grant-writer/) | 写正文：定口、立表、按学科规则和当年提纲逐节写 | “帮我写青C的研究内容” |
| [`cn-grant-reviewer`](skills/cn-grant-reviewer/) | 写完之后：函评、会评、答辩模拟 | “帮我挑毛病”“模拟答辩” |
| [`cn-grant-humanizer`](skills/cn-grant-humanizer/) | 任何时候：去 AI 味和防御性写作，<!--N:patterns-->48<!--/N--> 类模式，附自检脚本 | “太像 AI 写的”“总在留退路” |
| [`cn-grant-compliance`](skills/cn-grant-compliance/) | 提交之前：限项、形式审查、伦理、预算、AI 声明 | “提交前帮我查一遍” |
| [`cn-grant-figures`](skills/cn-grant-figures/) | 需要图的时候：技术路线图、甘特图、组图检查 | “画技术路线图和甘特图” |
| [`cn-grant-resubmit`](skills/cn-grant-resubmit/) 🆕 | 落选之后：读懂意见、决定去向、设计实质改动、查换皮重投 | “没中，明年怎么改” |

只装一个，装 `cn-grant-writer`；装两个，加上 `cn-grant-strategy`。

<details>
<summary><b>2027 年申请有哪些变化（截至 2026-12-22）</b></summary>

<br>

- 国自然青C、青B、面上、重点、联合基金的管理办法在 2026 年修订；青C 期限固定 3 年，青B、重点、联合基金进入会评必须答辩。
- 2027 年 1 月 1 日起，项目资金不得列支论文润色翻译费、通用办公用品等。
- 国自然申请人同年度不能申报国家社科基金；国社科论证 7000 字含图表。
- 参考文献新国标 GB/T 7714—2025 已实施。
- 国自然 2027 年度通告和指南尚未发布：先按 2026 版提纲写初稿，发布后校准。

详见 [2027 年变化速查](docs/policy-2027.md)和[限项规则速查](docs/quota-rules.md)。

</details>

<details>
<summary><b>完整示例（虚构）</b></summary>

<br>

[examples/qnc-demo](examples/qnc-demo/) 演示一份青C：科学问题工作表、题目与摘要、模拟函评、清洗对照、AI 使用说明，以及由脚本生成的甘特图。

<img src="examples/qnc-demo/gantt.png" alt="甘特图示例（虚构）" width="80%">

</details>

<details>
<summary><b>仓库结构</b></summary>

```text
cn-grant-skills/
├── index.html      网页写作台（自动生成，单文件，可直接双击打开）
├── prompts/        网页用 Prompt：按口、按学科（自动生成）和单任务卡片
├── skills/         七个技能，所有规则的源头
├── templates/      申请书骨架（自动同步）
├── examples/       虚构示例
├── docs/           新手上手、各平台用法、常见问题、2027 变化、维护者指南
├── scripts/        生成、校验、打包脚本
└── dist/claude-ai/ 可上传到 Claude 的技能 zip
```

</details>

<a id="faq"></a>

## ❓ 常见问题

**用它会违规吗？** 国家自然科学基金 2026 年通告要求如实声明并标识生成式人工智能的使用，禁止使用由其直接生成的申请书，或未经核实的生成内容。本项目的定位是帮你想清楚、写清楚和查清楚：思想、数据和文献来自你，生成内容由你核实并声明。模板见 [AI 使用说明](prompts/cards/11-ai-declaration.md)。

**能降 AIGC 检测率吗？** 不承诺。同一篇文章在不同平台的检测结果可能差很多。清洗的目的是让文字具体、有底气，像你自己想清楚之后写的。

**没有我的学科或口怎么办？** 用[通用入口](prompts/00-universal.md)，或选最接近的一个。也欢迎[提交 Issue](https://github.com/YOUR_GITHUB_ID/cn-grant-skills/issues)。

**材料安全吗？** 网页写作台不上传任何内容；但你粘贴给大模型的文字会经过对应平台。未公开的关键数据、涉密内容和患者信息不要粘贴。

更多问题见 [docs/faq.md](docs/faq.md)。

## 使用边界与贡献

本项目不代写、不编造、不承诺中标。规则以当年官方通告、指南和系统提纲为准，详见[使用边界](DISCLAIMER.md)。欢迎补充学科经验、纠正过时规则、分享脱敏后的好写法，见[贡献指南](CONTRIBUTING.md)。参考过的项目和资料见[致谢](ACKNOWLEDGMENTS.md)。

[MIT License](LICENSE)
