---
name: cn-grant-figures
description: 为基金申请书设计和生成图表，包括技术路线图、研究框架图、科学问题与假说示意图、机制图、研究内容关系图、管理学概念模型、课题分解结构图、风险与备选决策图、年度计划甘特图，并检查前期结果组图是否规范。依据数据墨水比、格式塔原则和色盲友好配色等可视化原则给出设计方案，提供12个可直接渲染的Mermaid模板和两个Python脚本，一个把研究内容JSON转为Mermaid技术路线图（可选方向与配色），一个把年度计划转为高清甘特图（PNG、SVG、PDF，自动适配中文字体，支持色盲友好与灰度打印）。用户要画技术路线图、框架图、甘特图、示意图、概念模型，或检查图表是否规范时使用。
license: MIT
metadata:
  version: "1.2.0"
  updated: "2026-12-22"
---

# 申请书图表（cn-grant-figures）

技术路线图、假说示意图和甘特图是评审最先看的几张图。它们的任务是让评审在十几秒内看懂：从哪个问题出发、分几步、每一步得到什么、最后到达什么目标。前期结果组图则是“可行性证据”，评审会像审稿人一样检查它。

## 一、设计原则（详见 references/visual-principles.md）

1. **与正文一一对应**：每块研究内容在图中都有一个区域，编号和术语与正文一致。
2. **画逻辑，不画名词**：节点写“做什么 → 得到什么”，箭头表示因果、递进或反馈。
3. **数据墨水比**：删去不承载信息的装饰（阴影、立体、渐变、剪贴画）。
4. **格式塔分组**：相关元素靠近、同类元素同形同色、方向一致、用底框归组。
5. **颜色克制且色盲友好**：不超过4种颜色；推荐 Okabe–Ito 配色；灰度打印时仍可区分。
6. **可读**：缩放到页面后字号仍清晰；每个节点每行不超过约14个汉字。

## 二、选图（详见 references/figure-types.md）

| 要表达的内容 | 图的类型 | Mermaid 模板 |
|---|---|---|
| 整体研究思路 | 技术路线图 | 1 |
| 研究内容之间的逻辑 | 研究内容关系图 | 2 |
| 科学问题、假说或机制 | 假说示意图、机制图 | 3 |
| 方法或数据处理流程 | 流程图 | 4 |
| 管理研究的研究框架 | 研究框架图 | 5 |
| 人文社科的研究框架 | 框架图 | 6 |
| 管理研究的变量与假设 | 概念模型 | 7 |
| 重点研发的任务分解 | 课题分解结构图 | 8 |
| 风险与备选方案 | 决策图 | 9 |
| 迭代式研发 | 设计—构建—测试—学习循环 | 10 |
| 多尺度研究 | 多尺度框架图 | 11 |
| 进度安排 | 甘特图 | 12，或 scripts/gantt.py |

模板在 references/mermaid-templates.md 中。

## 三、技术路线图

**方式一：模板**。选择最接近的模板，替换文字后输出 Mermaid 代码，由用户粘贴到 Mermaid Live Editor、Typora、语雀、飞书等工具中渲染，再导出图片。

**方式二：脚本**。把研究内容整理成JSON（格式见 scripts/examples/roadmap.json），运行：

    python scripts/roadmap_to_mermaid.py roadmap.json -o roadmap.md
    python scripts/roadmap_to_mermaid.py roadmap.json --direction LR --palette okabe-ito --raw

`-o` 为 .md 时输出带 mermaid 代码块的 Markdown（GitHub 可直接预览），为 .mmd 时输出纯代码；`--direction` 可选 TB（自上而下）或 LR（自左向右）；`--palette` 可选 default 或 okabe-ito。

## 四、甘特图

把年度计划整理成JSON或CSV（格式见 scripts/examples/plan.json），运行：

    python scripts/gantt.py plan.json -o gantt.png --title 年度研究计划
    python scripts/gantt.py plan.json -o gantt.pdf --palette okabe-ito
    python scripts/gantt.py plan.json -o gantt.png --palette gray --hatch

- 输出 .png、.svg 或 .pdf，默认300 dpi；
- `--palette`：default、okabe-ito（色盲友好）、gray（灰度打印）；`--hatch` 为各组加填充纹理，黑白打印时也能区分；
- 自动查找系统中的中文字体，找不到时用 `--font` 指定字体文件路径；
- 依赖 matplotlib。

## 五、前期结果组图

检查研究基础中的组图时，按 references/figure-types.md 第三节逐项核对：分图标号、样本量、误差线含义、统计方法、比例尺、坐标轴单位、配色一致、图像处理规范、来源说明。

## 六、质量检查清单

- [ ] 图中研究内容的数量、编号、术语与正文一致
- [ ] 起点是科学问题，终点是研究目标
- [ ] 箭头方向一致，没有交叉；虚线表示反馈或验证
- [ ] 颜色不超过4种，色盲友好，灰度打印可区分
- [ ] 缩放到页面后文字清晰
- [ ] 图题说明“是什么”，图注说明“怎么读”
- [ ] 导出为矢量格式或不低于300 dpi 的位图
- [ ] 预实验图写明 n、误差线含义和统计方法
- [ ] 图像只做整体调整，拼接已标出并说明

## 七、输出约定

- 先给图，再用2–3句话说明阅读顺序，并指出节点与研究内容编号的对应关系。
- 图中文字与正文术语一致，不出现正文没有的内容。
- 提醒用户：脚本和模板生成的是草图，正式提交前可在 PowerPoint、Visio、draw.io 等工具中统一字体和配色。

## 八、文件导航

| 文件 | 内容 |
|---|---|
| references/visual-principles.md | 数据墨水比、格式塔原则、视觉层级、色盲友好配色、字体、版式与导出 |
| references/figure-types.md | 各类图的用途与规范、前期结果组图规范、答辩用图、常见问题 |
| references/style-guide.md | 技术路线图与甘特图的简明设计要点 |
| references/mermaid-templates.md | 12个 Mermaid 模板 |
| scripts/roadmap_to_mermaid.py | 研究内容 JSON 转 Mermaid 技术路线图 |
| scripts/gantt.py | 年度计划甘特图 |
