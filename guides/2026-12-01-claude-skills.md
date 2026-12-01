# Teach Claude once: write your first Skill

*Free guide from the 60 Second Guru video "Stop re-explaining tasks to Claude" (1 Dec 2026).*

If you keep pasting the same instructions into Claude (your report format, your brand rules, the steps for a weekly task), a Skill lets you write them down once. Claude then uses them on its own whenever a task needs them.

## What a Skill is

A Skill is a folder with one required file, `SKILL.md`. The file starts with a short header (YAML frontmatter) that has two fields:

- **name**: up to 64 characters, lowercase letters, numbers and hyphens only. It can't contain "anthropic" or "claude".
- **description**: up to 1,024 characters. Say both **what the Skill does** and **when Claude should use it**.

Under the header go your instructions in plain Markdown. You can also add extra files to the folder, such as a longer reference document, a template or a script.

## Why it doesn't slow Claude down

Anthropic calls this "progressive disclosure", and it loads a Skill in three levels:

1. **At the start:** only the name and description, about 100 tokens per Skill.
2. **When your task matches the description:** the full `SKILL.md` instructions.
3. **Only if needed:** the extra files and scripts in the folder. When a script runs, only its output goes into the conversation.

So you can have many Skills installed and Claude only reads the ones a task needs. This is also why the description matters most: it's how Claude decides when to use the Skill.

## A template to copy

```markdown
---
name: weekly-report
description: Writes my weekly team report in our house format. Use when I ask for a weekly report, a status update or a summary of this week's work.
---

# Weekly report

1. Start with a 3-line summary: shipped, blocked, next.
2. Then one section per project, with a status of green, amber or red.
3. Keep it under 300 words. No jargon.
4. End with the one decision I need from my manager, if any.
```

## Add it to Claude

- **Claude apps (claude.ai):** zip the folder and upload it as a custom Skill. Anthropic's docs list this for Pro, Max, Ultra, Team and Enterprise plans, with code execution turned on. Built-in Skills for Word, Excel, PowerPoint and PDF files work without setup.
- **Claude Code:** put the folder in `~/.claude/skills/` (just for you) or in `.claude/skills/` inside a project (shared with the project).
- **Claude API:** upload custom Skills through the Skills endpoints; this needs the code execution tool.

Skills **don't sync** between these places, so add a Skill to each one where you want to use it.

## Tips for a good Skill

- One job per Skill. Make two Skills rather than one that does everything.
- Write the description the way you'd ask for the task ("Use when I ask for…").
- Keep the instructions short and put long reference material in a separate file in the folder.
- Test it: ask for the task in a new chat and check Claude picks the Skill up.

## Official sources

- [Agent Skills overview (Claude docs)](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)
- [Equipping agents for the real world with Agent Skills (Anthropic)](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills)

---

Learn anything in 60 seconds. A new one every day:
[YouTube @60_Second_Guru](https://www.youtube.com/@60_Second_Guru) · [Instagram @60_second_guru](https://www.instagram.com/60_second_guru/)
