<div align="center">

<img src="assets/banner.svg" alt="CN-Grant-Skills" width="100%">

# CN-Grant-Skills

**Write Chinese research grant proposals by funding type: one worksheet for the whole argument, three reviews before submission.**

[中文](README.md) · [Prompts](prompts/README.md) · [Skills](#skills) · [Example](examples/qnc-demo/)

</div>

> [!IMPORTANT]
> This project helps applicants write their **own** proposals. It does not ghost-write or invent references, data or results. The NSFC 2026 notice requires applicants to verify and disclose any use of generative AI and forbids submitting AI-generated proposals or unverified AI content.

Updated for the 2027 application season (as of December 22, 2026): revised NSFC program regulations, the project-fund violation list effective January 1, 2027, quota rules with a self-check script, and the new citation standard GB/T 7714—2025.

## What it covers

14 funding types (“口”): NSFC Young Scientists Fund (Class C, B, A), General Program, Regional Fund, Key Program, Joint Funds, Doctoral Student Program; National Social Science Fund; MOE Humanities and Social Sciences; provincial natural science funds; postdoctoral funds; MOST National Key R&D Program; MIIT “open competition” (揭榜挂帅) and industrial programs.

## Three ways to use it

1. **Any chat model**: open a funding type in [prompts/](prompts/README.md), copy the code block, paste it as your first message (works with DeepSeek, Kimi, Doubao, Qwen, GLM, ChatGPT, Claude, Gemini, …).
2. **Agent tools** (Claude Code, Codex, Cursor, Gemini CLI, Qwen Code, …):
   ```bash
   npx skills add YOUR_GITHUB_ID/cn-grant-skills
   ```
   or in Claude Code: `/plugin marketplace add YOUR_GITHUB_ID/cn-grant-skills`, then `/plugin install cn-grant-skills@cn-grant-skills`.
3. **Claude apps**: enable code execution, then Customize → Skills → “+” → Upload a skill, and upload the zips in [`dist/claude-ai/`](dist/claude-ai/).

<a id="skills"></a>

## Five skills

| Skill | Purpose |
|---|---|
| `cn-grant-writer` | Main skill: identify the funding type, build the research-question worksheet, draft each section against the current official outline, audit the argument chain |
| `cn-grant-reviewer` | Simulated peer review, panel discussion and defence Q&A based on official criteria, graded issues and rewrite suggestions |
| `cn-grant-humanizer` | Removes boilerplate and “AI-style” patterns (38 types) with a five-pass, theory-grounded protocol while preserving facts; includes a local self-check and fidelity-check script. It does not promise to pass any AI detector |
| `cn-grant-compliance` | 2027 changes, quota self-check script, formal checks, AI-use disclosure, ethics, budget, reference verification |
| `cn-grant-figures` | Mermaid roadmaps and Gantt charts (PNG/SVG/PDF) |

Rules are kept in `skills/` (single source of truth); `scripts/build_prompts.py` regenerates all copy-paste prompts. MIT licensed. Rules are current as of December 2026; always follow the official notice of the application year.
