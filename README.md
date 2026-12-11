<div align="center">

<img src="assets/banner.svg" alt="CN-Grant-Skills 中文基金本子写作技能包" width="100%">

# CN-Grant-Skills · 中文基金本子写作技能包

**按“口”写本子：一张工作表贯穿全文，三道审查把关成稿。**

国自然（青C · 面上 · 地区 · 青A/B · 重点 · 联合基金 · 博士生项目）· 国社科 · 教育部人文社科 · 省市基金 · 博士后 · 科技部重点研发 · 工信部揭榜挂帅

[![License: MIT](https://img.shields.io/badge/License-MIT-2ea44f)](LICENSE)
[![NSFC 2026](https://img.shields.io/badge/NSFC-2026%20outline%20ready-1f6feb)](docs/policy-2026.md)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-8250df)](#agent)
[![Any LLM](https://img.shields.io/badge/prompts-any%20LLM-f0883e)](prompts/README.md)

[快速开始](#quickstart) · [按口找 Prompt](#prompts) · [五个技能](#skills) · [完整示例](examples/) · [常见问题](#faq) · [English](README.en.md)

</div>

> [!IMPORTANT]
> 本项目辅助申请人**本人**写作：不代写、不编造。国家自然科学基金2026年通告要求如实声明并标识生成式人工智能的使用，禁止使用由其直接生成的申请书或未经核实的生成内容。仓库内置了 AI 使用说明模板和【待核】核查机制，详见[使用边界](DISCLAIMER.md)。

## ✨ 为什么用它

| | CN-Grant-Skills | 常见的基金写作提示词 |
|---|---|---|
| **覆盖** | 14 个口：国自然 7 类，国社科、教育部、省基金、博士后，科技部重点研发、工信部揭榜挂帅与产业专项 | 一两类 |
| **新提纲** | 已按 2026 年面上、青C“立项依据｜研究内容｜研究基础”三段式重写 | 旧版五小节 |
| **逻辑一致** | “科学问题工作表”是全文唯一事实源，从题目到年度计划逐项可追踪 | 各章节各写各的 |
| **质量把关** | 写完还有函评模拟、去模板腔、合规检查三道审查 | 写完即止 |
| **模型兼容** | 每个口一份可直接粘贴的 Prompt（完整版＋精简版），同时是标准 Agent Skills | 绑定单一工具 |
| **诚信合规** | 不编造文献，缺失信息标【待核】；附 AI 使用说明模板与文献核验流程 | 少有涉及 |
| **学术深度** | 方法论框架（CARS、Toulmin、强推断、巴斯德象限）、按研究类型的设计规范、伦理法规、预算与诚信自查 | 只有写作技巧 |

<a id="quickstart"></a>

## 🚀 三种用法，任选其一

### ① 网页聊天：复制即用

适用于 DeepSeek、Kimi、豆包、通义千问、智谱清言、腾讯元宝、文心、ChatGPT、Claude、Gemini 等任何对话模型。

1. 在下方[按口找 Prompt](#prompts)的表格中点开你的类别；
2. 点代码块右上角的复制按钮，把整段粘贴为对话的第一条消息；
3. 按它的提示发送你的研究想法或草稿。

<a id="agent"></a>

### ② 智能体与编程工具：一条命令安装

适用于 Claude Code、Codex、Cursor、Gemini CLI、Qwen Code、Kimi Code CLI 等能读取 `SKILL.md` 的工具（需要 Node.js）：

```bash
npx skills add YOUR_GITHUB_ID/cn-grant-skills
```

Claude Code 也可以通过插件市场安装：

```text
/plugin marketplace add YOUR_GITHUB_ID/cn-grant-skills
/plugin install cn-grant-skills@cn-grant-skills
```

安装后直接说需求即可，例如：“帮我写国自然青C的立项依据，材料如下……”

### ③ Claude 网页版、桌面版：上传技能

1. 设置 → 功能（Settings → Capabilities）中打开“代码执行与文件创建”；
2. 自定义 → 技能（Customize → Skills）→ “+” → 创建技能 → 上传技能；
3. 依次上传 [`dist/claude-ai/`](dist/claude-ai/) 中的 zip（至少上传 `cn-grant-writer.zip`）。

扣子（Coze）、Dify、GPTs 等平台的用法见 [docs/platforms.md](docs/platforms.md)；第一次用，建议先看 [5 分钟上手](docs/quickstart.md)。

<a id="prompts"></a>

## 📚 按口找 Prompt

每个页面都有“完整版”和“精简版”两段 Prompt；不确定选哪个，就用通用入口。

<!-- PROMPT_TABLE:START -->
| 资助类别 | 一键复制 | 正文结构 |
|---|---|---|
| 🧭 不确定选哪个 | [通用入口](prompts/00-universal.md) | 先帮你确认类别，再按对应提纲写作 |
| 🌱 国家自然科学基金 · 青年科学基金项目（C类） | [青C](prompts/nsfc-qn-c.md) | 2026新版三段式：立项依据｜研究内容｜研究基础，正文原则上不超过30页 |
| 🌳 国家自然科学基金 · 面上项目 | [面上](prompts/nsfc-mianshang.md) | 2026新版三段式：立项依据｜研究内容｜研究基础，正文原则上不超过30页 |
| 🏔️ 国家自然科学基金 · 地区科学基金项目 | [地区](prompts/nsfc-diqu.md) | 以系统内地区项目提纲为准（多沿用“立项依据与研究内容｜研究基础与工作条件｜其他需要说明的情况”） |
| 🏅 国家自然科学基金 · 青年科学基金项目（A类／B类） | [青A／青B](prompts/nsfc-qn-ab.md) | 人才类提纲，以系统内当年撰写提纲为准：学术成绩与贡献｜拟开展研究工作｜研究条件 |
| 🎯 国家自然科学基金 · 重点项目 | [重点](prompts/nsfc-zhongdian.md) | 以系统内重点项目提纲为准（多为经典结构，篇幅明显长于面上） |
| 🤝 国家自然科学基金 · 联合基金项目 | [联合基金](prompts/nsfc-lianhe.md) | 以系统内联合基金提纲为准；必须逐条回应指南研究方向中的需求与要求 |
| 🎓 国家自然科学基金 · 青年学生基础研究项目（博士研究生） | [博士生项目](prompts/nsfc-xuesheng.md) | 以系统内当年提纲为准；核心是研究问题、方案、可行性与本人基础 |
| 📜 国家社会科学基金 · 年度项目（重点／一般／青年／西部） | [国社科](prompts/nssfc.md) | 课题设计论证（与活页一致，严格不超过7000字，匿名）：选题说明｜选题依据｜研究内容｜创新之处｜预期成果｜参考文献；另填研究基础 |
| 🏛️ 教育部人文社会科学研究一般项目（规划基金／青年基金等） | [教育部人文社科](prompts/moe-hss.md) | 以当年《申请评审书》为准；核心为课题论证：现状述评与价值｜目标内容与重点难点｜思路方法与可行性｜创新之处｜预期成果｜参考文献 |
| 🗺️ 省／市自然科学基金（通用适配） | [省基金](prompts/provincial-nsf.md) | 各省提纲不同：多数参照国自然逻辑（科学意义与关键科学问题｜目标｜内容方案进度｜创新｜基础条件｜预期结果｜参考文献），部分规定分段字数 |
| 🧪 中国博士后科学基金及各类博士后／青年人才小额项目（通用） | [博士后基金](prompts/postdoc.md) | 以当年申报系统和通知为准；核心通常是：研究项目的意义与创新｜研究内容与计划｜可行性与本人基础｜预期成果 |
| 🚀 科技部 · 国家重点研发计划（项目／课题／青年科学家项目） | [重点研发](prompts/most-nkrd.md) | 申报书正文常见八部分：现状及趋势｜研究目标及内容（含考核指标、课题分解）｜单位研究基础｜进度安排｜组织实施、保障与风险｜研究团队｜经费预算｜指南要求的附件 |
| 🏭 工业和信息化部 · 工业和信息化领域创新任务揭榜挂帅 | [工信部揭榜挂帅](prompts/miit-jbgs.md) | 2026年申报材料模板常见内容：项目简介｜现有基础及进展｜联合单位简介（每家不超过1000字）｜重点指标表；省级模板可能另有技术属性与指标对比要求 |
| ⚙️ 工业和信息化部 · 产业基础再造和制造业高质量发展专项等（项目申请报告类） | [产业专项](prompts/miit-industrial-base.md) | 以当年招标或申报文件为准；常见为项目申请报告：项目概述｜单位情况｜必要性与市场分析｜建设或攻关内容与技术方案｜实施条件｜投资估算与资金筹措｜效益分析｜风险与进度 |
<!-- PROMPT_TABLE:END -->

另有 14 张**单任务卡片**：改题目、写摘要、凝练科学问题、对齐目标与内容、画技术路线图、改创新点、补强可行性、函评模拟、去模板腔、AI 使用说明、压缩篇幅、考核指标表、国社科活页检查等，见 [prompts/cards](prompts/cards/README.md)。

<a id="workflow"></a>

## 🧭 工作流：一表三审

```mermaid
flowchart LR
    A["0 定口<br/>类别 · 学部 · 属性"] --> B["1 立表<br/>科学问题工作表"]
    B --> C["2 成文<br/>按当年提纲分章节"]
    C --> D["一审 · 函评<br/>cn-grant-reviewer"]
    D --> E["二审 · 文风<br/>cn-grant-humanizer"]
    E --> F["三审 · 合规<br/>cn-grant-compliance"]
    D -. 回改 .-> C
    C -. 路线图与甘特图 .-> G["cn-grant-figures"]
```

- **一表**：科学问题工作表共 15 项（对象、缺口、切入点、假说、科学问题、目标、内容、方法与指标、前期基础……），是全文唯一事实源。题目、摘要、内容、方案、计划都从表里来，所以不会各说各话。
- **三审**：函评审看“能不能中”，文风审看“读不读得下去”，合规审看“会不会出问题”。

<a id="skills"></a>

## 🧰 五个技能

| 技能 | 做什么 | 典型说法 | 不负责 |
|---|---|---|---|
| [`cn-grant-writer`](skills/cn-grant-writer/) | 主技能：定口、立表、按当年提纲分章节写作、论证链审计；含方法论、研究设计规范、段落骨架、重投与转投 | “帮我写青C的研究内容”“根据评审意见改” | 给出评审结论 |
| [`cn-grant-reviewer`](skills/cn-grant-reviewer/) | 函评与会评模拟：锚定评分、多评审人会评、按研究类型核查严谨性、解读真实评审意见 | “帮我模拟函评、挑毛病” | 直接重写全文 |
| [`cn-grant-humanizer`](skills/cn-grant-humanizer/) | 去模板腔与语体校准：38 类模式、五遍法；附自检与保真核对脚本 | “太像AI写的，帮我去套话” | 承诺通过检测器 |
| [`cn-grant-compliance`](skills/cn-grant-compliance/) | 形式审查、AI 使用说明、伦理法规、诚信风险、预算编制、文献核验 | “提交前帮我查一遍” | 替代单位审核 |
| [`cn-grant-figures`](skills/cn-grant-figures/) | 12 个 Mermaid 模板、色盲友好与灰度打印甘特图、组图规范检查 | “画技术路线图和甘特图” | 精修排版 |

只装一个的话，装 `cn-grant-writer`：它内置了简版的评审、去模板腔和合规检查。

## 🧪 看看效果

[examples/qnc-demo](examples/qnc-demo/) 是一个完整的**虚构**演示（青C，工程与材料方向）：科学问题工作表 → 题目与摘要 → 模拟函评 → 去模板腔对照 → AI 使用说明，以及下面这张由脚本生成的甘特图。

<div align="center">
<img src="examples/qnc-demo/gantt.png" alt="甘特图示例（虚构）" width="85%">
</div>

## 🗂️ 仓库结构

```text
cn-grant-skills/
├── prompts/            网页用：每个口一份 Prompt（自动生成）+ 14 张单任务卡片
├── skills/             Agent Skills 标准格式的 5 个技能（规则的单一事实源）
│   ├── cn-grant-writer/       14 个口 · 方法论 · 研究设计 · 段落骨架 · 重投转投 · 章节指南 · 模板
│   ├── cn-grant-reviewer/     锚定评分 · 评审人设 · 严谨性核查 · 60 条扣分点
│   ├── cn-grant-humanizer/    语体理论 · 38 类模式 · 五遍法 · 自检与保真核对
│   ├── cn-grant-compliance/   政策 · AI 说明 · 伦理法规 · 诚信 · 预算 · 文献核验
│   └── cn-grant-figures/      可视化原则 · 12 个模板 · 组图规范 · 脚本
├── templates/          可直接填写的申请书骨架（自动同步）
├── docs/               新手指南、平台用法、常见问题、政策速查、维护指南
├── examples/           虚构演示
├── dist/claude-ai/     可上传 Claude 的技能 zip（自动打包）
└── scripts/            生成、校验、打包脚本
```

<a id="faq"></a>

## ❓ 常见问题

<details>
<summary><b>能帮我“降 AIGC 率”吗？</b></summary>

内置的 `cn-grant-humanizer` 会识别并改写 38 类模板腔模式（宏大开场、段尾口号、无源断言、强行三连等），并提供本地自检脚本，让文字更具体、更像研究者本人写的。但它不承诺通过任何检测器：同一篇文章在不同检测平台的结果可能相差数倍；国自然关心的是内容是否由申请人提出并核实、是否如实声明。最可靠的做法是：思想和数据是你自己的，AI 只辅助表达，并按要求声明。

</details>

<details>
<summary><b>用它写本子，会不会被认定为“AI 代写”？</b></summary>

关键看用法。本项目要求你提供研究构想、数据和文献，模型给出的是草稿和建议；你需要逐条核实、改写，并按当年要求声明和标识。自然科学基金委2026年通报的案件中，有申请人因购买申请书代写服务被撤销项目、取消申请资格5年。请不要把任何工具当作代写。

</details>

<details>
<summary><b>为什么没有收录“中标本子”？</b></summary>

申请书是申请人的未公开材料，网上流传的“中标标书合集”大多来源不明、无法核验，还涉及版权和诚信风险。本项目从官方撰写提纲、评审要点和公开发表的写作经验中提炼写法。想学习真实写法，可以看自然科学基金委公开的结题报告，方法见 [docs/corpus-howto.md](docs/corpus-howto.md)。

</details>

<details>
<summary><b>支持哪些模型？用哪个效果好？</b></summary>

任何能处理长文本的对话模型都可以。整本修改选长上下文模型；凝练科学问题、模拟函评选推理能力强的模型。如果模型开始编造文献或数据，提醒它“遵守红线，缺失信息标【待核】”。

</details>

<details>
<summary><b>明年提纲变了怎么办？</b></summary>

所有口的规则集中在 `skills/cn-grant-writer/references/funds/`。修改后运行 `python scripts/build_prompts.py`，全部 Prompt、模板和索引会同步更新。欢迎提交 PR。

</details>

<details>
<summary><b>我的申请书数据安全吗？</b></summary>

本仓库不收集任何数据，但你使用的模型平台可能会。不要上传涉密信息、未公开的他人成果或患者隐私；使用前阅读平台的数据政策，必要时选择本地部署的模型。

</details>

更多问题见 [docs/faq.md](docs/faq.md)。

## 🗺️ 路线图

- [ ] 2027 年度国自然通告发布后，同步更新提纲与政策
- [ ] 适配更多省市基金提纲（欢迎提交你所在省份的提纲）
- [ ] 增加英文申请书（国际合作、外国学者项目）的写作支持
- [ ] 补充各学部写作画像（欢迎资深评审和获资助者贡献经验）

## 🤝 参与贡献

欢迎提交新的口、省份提纲、政策更新、学部经验和原创改写示例。请先阅读 [CONTRIBUTING.md](CONTRIBUTING.md)：不提交任何他人申请书原文、未公开评审意见或个人信息；政策类内容附官方来源。

## 🙏 致谢

本项目的设计受到多个开源项目和公开资料的启发，详见 [ACKNOWLEDGMENTS.md](ACKNOWLEDGMENTS.md)。

## 📄 许可与声明

[MIT License](LICENSE)。使用前请阅读[使用边界与免责声明](DISCLAIMER.md)。规则整理截至 2026 年 12 月，以当年官方通告、指南和系统内撰写提纲为准。
