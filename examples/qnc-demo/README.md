# 演示：一个虚构的青C项目，从想法到可提交的草稿

> 虚构示例（按2027年申请、2028年启动设计），只演示流程和输出格式。研究内容、数据、文献编号均不真实。

**申请人的原始描述（5 句话）**：我做锂电池快充。快充时石墨负极会析锂，静置时电压弛豫曲线上会出现一个峰，大家拿它判断析锂。但电池老化、低温之后这个峰会漂移，经常误判。我们搭了原位光学观测的电池，看到峰面积好像跟析锂量有关。想申请青C，工程与材料科学部。

| 步骤 | 文件 | 对应技能或卡片 |
|---|---|---|
| 1 立表 | [01-worksheet.md](01-worksheet.md) | cn-grant-writer |
| 2 题目与摘要 | [02-title-abstract.md](02-title-abstract.md) | cn-grant-writer；卡片 01、02 |
| 3 函评模拟 | [03-review.md](03-review.md) | cn-grant-reviewer；卡片 09 |
| 4 去模板腔 | [04-humanize.md](04-humanize.md) | cn-grant-humanizer；卡片 10 |
| 5 AI 使用说明 | [05-ai-declaration.md](05-ai-declaration.md) | cn-grant-compliance；卡片 11 |
| 图 | [roadmap.md](roadmap.md)、gantt.png | cn-grant-figures |

技术路线图由 `roadmap.json` 经脚本生成，甘特图由 `plan.json` 生成：

```bash
python skills/cn-grant-figures/scripts/roadmap_to_mermaid.py examples/qnc-demo/roadmap.json -o examples/qnc-demo/roadmap.md
python skills/cn-grant-figures/scripts/gantt.py examples/qnc-demo/plan.json -o examples/qnc-demo/gantt.png
```

![甘特图（虚构）](gantt.png)
