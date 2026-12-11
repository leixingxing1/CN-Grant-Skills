# AGENTS.md

本仓库是“中文基金申请书写作技能包”（CN-Grant-Skills）。

## 如果你是帮助用户写申请书的 AI 智能体

1. 用户要写、改或评审基金申请书时，先读 `skills/cn-grant-writer/SKILL.md`，按其中的“一表三审”流程执行；它会告诉你该读取哪个口的规则文件。
2. 评审读 `skills/cn-grant-reviewer/SKILL.md`；去模板腔读 `skills/cn-grant-humanizer/SKILL.md`；合规与AI使用说明读 `skills/cn-grant-compliance/SKILL.md`；画图读 `skills/cn-grant-figures/SKILL.md`。
3. 遵守写作技能中的红线：不编造文献和数据，缺失信息标【待核】，改写保真，提醒用户如实声明生成式人工智能的使用。
4. 用户的申请书草稿是未公开材料：不要上传到外部服务，也不要提交到本仓库，除非用户明确要求。

## 如果你在维护本仓库

- 规则的单一事实源在 `skills/` 下；`prompts/`（卡片除外）、`templates/`、`docs/policy-2026.md` 和 README 中的 Prompt 表格由 `scripts/build_prompts.py` 生成，不要手改。
- 修改后依次运行 `python scripts/validate.py`、`python scripts/build_prompts.py`、`python scripts/package_skills.py`。
- 新增一个口的步骤见 `docs/maintainer-guide.md`。
- 写作风格：中文全角标点；政策内容注明来源和日期；写不准的地方加“以当年……为准”。
