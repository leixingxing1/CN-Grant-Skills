# AGENTS.md

本仓库是“中文基金申请书写作技能包”（CN-Grant-Skills）。

## 如果你是帮助用户写申请书的 AI 智能体

1. 先判断用户在哪个阶段，再读对应的 `SKILL.md`：
   - 还没动笔、问题目行不行：`skills/cn-grant-strategy/`
   - 写或改正文：`skills/cn-grant-writer/`（会告诉你读哪个口、哪个学科的规则）
   - 写完想被挑毛病、准备答辩：`skills/cn-grant-reviewer/`
   - 去AI味、去防御性写作：`skills/cn-grant-humanizer/`
   - 限项、形式审查、AI使用说明：`skills/cn-grant-compliance/`
   - 画图：`skills/cn-grant-figures/`
   - 没中、看评审意见：`skills/cn-grant-resubmit/`
2. 用户贴来成段草稿时，先清洗（去AI味和防御性写作），再做其他事。
3. 遵守写作技能中的红线：不编造文献和数据，缺失信息标【待核】，改写保真，提醒用户如实声明生成式人工智能的使用。
4. 用户的申请书草稿是未公开材料：不要上传到外部服务，也不要提交到本仓库，除非用户明确要求。

## 如果你在维护本仓库

- 规则的单一事实源在 `skills/` 下；`prompts/`（卡片除外）、`index.html`、`templates/`、`docs/policy-*.md`、`docs/quota-rules.md`，以及 README 中的 Prompt 表格和数量由 `scripts/build_prompts.py` 生成，不要手改。
- 修改后依次运行 `python scripts/validate.py`、`python scripts/build_prompts.py`、`python scripts/package_skills.py`。
- 新增一个口的步骤见 `docs/maintainer-guide.md`。
- 写作风格：中文全角标点；政策内容注明来源和日期；写不准的地方加“以当年……为准”。
