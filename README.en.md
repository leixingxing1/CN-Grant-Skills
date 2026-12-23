<div align="center">

<img src="assets/banner.svg" alt="CN-Grant-Skills" width="100%">

# CN-Grant-Skills

**Decide whether the idea is worth writing up, then write it well.**

<!--N:prompts-->168<!--/N--> copy-paste prompts and <!--N:skills-->7<!--/N--> Agent Skills for Chinese research grant proposals: NSFC, NSSFC, Ministry of Education, provincial funds, postdoctoral funds and mission-oriented programmes. The prompts are written in Chinese, because the proposals are.

[简体中文](README.md)

<a href="https://leixingxing1.github.io/CN-Grant-Skills/"><img src="assets/workbench.png" alt="The writing workbench: pick a programme and a discipline, add your notes, copy the prompt" width="90%"></a>

</div>

## Quick start

1. Open the [workbench](https://leixingxing1.github.io/CN-Grant-Skills/), then pick your programme and discipline. If it does not load, download [index.html](index.html) and double-click it.
2. Copy the prompt and paste it into any LLM.
3. Add a few lines about your idea, draft or reviewer comments. The model first strips AI-style boilerplate and defensive hedging, then works from there.

For tools that read `SKILL.md` (Claude Code, Codex, Cursor, Gemini CLI and others):

```bash
npx skills add leixingxing1/CN-Grant-Skills
```

## What it covers

- **<!--N:funds-->14<!--/N--> programmes and <!--N:disciplines-->29<!--/N--> discipline profiles.** Each profile lists hard eligibility rules, what a good question looks like, design requirements and common reasons for losing points. Social science profiles follow the 2026 NSSFC subject codes; mission-oriented profiles focus on how to write verifiable targets.
- **<!--N:cards-->21<!--/N--> single-task cards** for titles, abstracts, innovation claims, mock review, resubmission and more.
- **2027 season notes** checked against official documents available on 22 December 2026. The 2027 NSFC guide had not been published at that date.

## Skills

| Skill | Use it to |
|---|---|
| `cn-grant-strategy` | Test the idea before writing: topic check, narrowing the question, novelty and funded-project analysis, targeting, one-page concept |
| `cn-grant-writer` | Draft and revise each section from one shared worksheet |
| `cn-grant-reviewer` | Run mock mail review, panel review and defence |
| `cn-grant-humanizer` | Remove AI-style boilerplate and defensive writing (<!--N:patterns-->48<!--/N--> patterns), with local check scripts |
| `cn-grant-compliance` | Check quotas, format, ethics, budget and AI-use disclosure |
| `cn-grant-figures` | Make roadmaps and Gantt charts |
| `cn-grant-resubmit` | Decode reviewer comments, choose a path and plan substantive changes |

## Limits

This project assists applicants. It does not ghost-write proposals, invent references or data, or promise funding. NSFC's 2026 notice requires applicants to disclose generative AI use and prohibits proposals generated directly by AI. Always check the current official guide. See [DISCLAIMER.md](DISCLAIMER.md).

MIT License
