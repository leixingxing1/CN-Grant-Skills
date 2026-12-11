---
name: cn-grant-figures
description: 为基金申请书生成技术路线图、研究框架图、研究内容关系图、机制假说示意图和年度计划甘特图。提供可直接粘贴到Mermaid编辑器、Typora、语雀、飞书等工具渲染的模板，以及两个Python脚本，一个把研究内容JSON自动转成Mermaid技术路线图，一个把年度计划转成高清甘特图（PNG、SVG或PDF，自动适配中文字体）。用户要画技术路线图、框架图、甘特图、进度图、研究思路图或示意图草稿时使用。
license: MIT
metadata:
  version: "1.0.0"
---

# 申请书图表（cn-grant-figures）

技术路线图和甘特图是评审最先看的两张图。它们的任务是让评审在十几秒内看懂“从哪个问题出发、分几步、每步得到什么、最后到达什么目标”。

## 先读设计要点

画图之前读 references/style-guide.md。最重要的三条：

1. 与研究内容一一对应：每块研究内容在图中都有一个区域，编号一致。
2. 画逻辑而不是罗列方法：节点写“做什么 → 得到什么”，箭头表示因果、递进或反馈。
3. 克制：颜色不超过4种，字号清晰，宽度适配A4页面。

## 技术路线图、框架图

**方式一：模板**。从 references/mermaid-templates.md 选择最接近的模板（经典路线图、递进关系图、机制假说图、工程方法流程图、管理研究框架图、社科研究框架图），替换文字后输出 Mermaid 代码，由用户粘贴到支持 Mermaid 的工具中渲染，再导出图片。

**方式二：脚本**。把研究内容整理成JSON（格式见 scripts/examples/roadmap.json），运行：

    python scripts/roadmap_to_mermaid.py roadmap.json -o roadmap.md

生成带 mermaid 代码块的 Markdown 文件；加 --raw 只输出 Mermaid 代码。环境装有 Mermaid 命令行工具时，可继续导出SVG或PNG（npx @mermaid-js/mermaid-cli -i roadmap.mmd -o roadmap.svg）。

## 甘特图

把年度计划整理成JSON或CSV（格式见 scripts/examples/plan.json），运行：

    python scripts/gantt.py plan.json -o gantt.png --title 年度研究计划

- 支持 .png、.svg、.pdf；默认300 dpi。
- 自动查找系统中的中文字体；找不到时用 --font 指定字体文件路径。
- 依赖 matplotlib（pip install matplotlib）。

## 输出约定

- 先给图，再用2–3句话说明阅读顺序，并指出图中节点与研究内容编号的对应关系。
- 图中文字与正文术语一致；不出现正文没有的内容。
- 提醒用户：脚本和模板生成的是草图，正式提交前可在 PowerPoint、Visio、draw.io 等工具中统一字体和配色。
