# 维护者指南：发布到 GitHub 与日常更新

## 一、第一次发布

1. 解压 zip，进入 `cn-grant-skills` 文件夹。
2. 替换占位符（GitHub 用户名、署名）：

   ```bash
   python scripts/init_repo.py --user <你的GitHub用户名> --name "<你的署名>"
   ```

   加 `--dry-run` 可以先预览会改哪些文件；仓库名不是 `cn-grant-skills` 时，加 `--repo <仓库名>`。
3. 在 GitHub 新建一个公开仓库（建议名为 `cn-grant-skills`），不要勾选自动生成 README、LICENSE 或 .gitignore。
4. 推送：

   ```bash
   git init
   git add .
   git commit -m "feat: CN-Grant-Skills v1.0.0"
   git branch -M main
   git remote add origin https://github.com/<你的用户名>/cn-grant-skills.git
   git push -u origin main
   ```

   不用命令行的话，可以用 GitHub Desktop，或在仓库页面选择 Add file → Upload files 拖入全部文件。网页上传时注意 `.github` 和 `.claude-plugin` 两个隐藏文件夹也要上传（macOS 访达中按 Command + Shift + . 显示隐藏文件）。
5. 在仓库首页右侧 About 中填写简介，并添加 topics：`nsfc`、`grant-writing`、`agent-skills`、`claude-skills`、`prompt-engineering`、`chinese`。
6. 发布版本：

   ```bash
   git tag v1.0.0
   git push origin v1.0.0
   ```

   GitHub Actions 会自动校验，并把 `dist/claude-ai/` 中的技能 zip 附到 Release。

## 二、日常修改

- 规则的单一事实源是 `skills/` 下的文件。
- `prompts/`（卡片除外）、`templates/`、`docs/policy-2026.md` 和 README 中的 Prompt 表格由脚本生成，不要手改。
- 修改后依次运行：

  ```bash
  python scripts/validate.py
  python scripts/build_prompts.py
  python scripts/package_skills.py
  ```

- CI 会检查生成文件是否最新；忘记运行 build 时，CI 会提示。

## 三、新增一个口

1. 复制结构最接近的口文件，例如 `skills/cn-grant-writer/references/funds/nsfc-qn-c.md`，以新的 slug 命名（小写字母、数字和连字符）。
2. 修改 front matter 的 8 个字段：`slug`、`title`、`short`、`emoji`、`who`、`structure`、`focus`、`version`。
3. 正文保留一个 `<!-- lite:start -->` … `<!-- lite:end -->` 区块（“速览”表格），精简版 Prompt 只使用这一部分。
4. 把 slug 加入 `scripts/build_prompts.py` 的 `ORDER` 列表，并在 `skills/cn-grant-writer/SKILL.md` 的路由表中加一行。
5. 如有专门的评审维度，补充到 `skills/cn-grant-reviewer/references/rubrics.md`；形式审查要点补充到 `skills/cn-grant-compliance/references/formal-check.md`。
6. 运行三个脚本后提交。

## 四、年度更新清单（每年官方通告发布后）

- [ ] 申请书提纲与篇幅
- [ ] 研究属性与评审方式
- [ ] 经费管理方式（包干制、预算制）
- [ ] 限项与人才互斥规则
- [ ] 生成式人工智能相关规定
- [ ] 集中接收时间
- [ ] 各口文件 front matter 的 `version` 字段
- [ ] 新建当年的 `skills/cn-grant-compliance/references/policy-YYYY.md`（可参考 policy-2027.md 的结构），并加入 `scripts/build_prompts.py` 的 `POLICY_FILES`；同步更新 `quota-rules.md`、`scripts/quota_check.py` 中的年份界限，以及 `skills/cn-grant-writer/references/policy-snapshot.md`、`year-2027.md` 和 `scripts/prompt_parts/year-2027.md`
- [ ] 限项规则和参考文献国家标准是否更新
