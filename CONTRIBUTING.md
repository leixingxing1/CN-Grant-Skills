# 参与贡献

欢迎以下贡献：

- 新的口，或你所在省份的申请书提纲（附官方来源链接）
- 政策更新（附官方来源和日期）
- 学部写作画像的补充（来自真实评审或获资助经验，去除任何可识别信息）
- 去模板腔的模式与改写示例（必须是原创示例）
- 脚本的问题修复与改进

## 规则

1. 不提交任何他人申请书原文、未公开的评审意见或可识别的个人信息。
2. 政策类内容必须注明官方来源和日期；写不准的地方加“以当年……为准”。
3. 修改 `skills/` 下的文件后，运行以下脚本，并一起提交生成结果：

   ```bash
   python scripts/validate.py
   python scripts/build_prompts.py
   python scripts/package_skills.py
   ```

4. 文风：中文全角标点，简洁、可执行；不写无法验证的断言。

## 流程

Fork → 新建分支 → 修改 → 运行脚本 → 提交 Pull Request（说明改了什么、依据是什么）。新增口的具体步骤见 [docs/maintainer-guide.md](docs/maintainer-guide.md)。
