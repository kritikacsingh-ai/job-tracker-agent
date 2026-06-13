# Job Tracker Agent 🎯

An autonomous AI agent that monitors job boards every hour, scores 
roles against my CV using Claude AI, and emails me only the strong 
matches — with a tailored cover letter angle ready to go.

Built by Kritika Singh — Senior UX Designer

---

## The problem

Job hunting is repetitive and manual. Checking boards daily, reading 
descriptions, figuring out fit, tailoring applications — it compounds 
into hours of low-signal work every week.

I wanted a system that does the scanning and scoring autonomously, 
so I only spend time on roles worth applying to.

---

## What it does

Every hour, automatically:

1. Fetches the latest UX/Product Designer roles from Adzuna API
2. Scores each role against my CV using Claude AI on skills match, 
   seniority fit, and location fit
3. Filters for Ireland and mainland Europe only
4. Emails me only roles scoring 7/10 or above
5. Includes a tailored cover letter angle for each match
6. Remembers which jobs it has already seen — no duplicates

---

## Stack

- Python
- Anthropic Claude API (claude-sonnet-4-5)
- Adzuna Jobs API
- Gmail SMTP
- cron (runs hourly in background)

---

## How it works

The agent runs on a loop:

---

## Key files

- `job_agent.py` — the main agent script
- `CLAUDE.md` — the brief I wrote for the Claude Code version
- `my-cv.md` — my CV in plain text (anonymised in this repo)
- `seen_jobs.json` — the agent's memory, auto-generated on first run

---

## What I learned

This was my first agentic AI project. The key insight was understanding 
the difference between a chatbot and an agent — a chatbot responds to 
prompts, an agent executes a goal autonomously across multiple steps, 
making decisions and producing outputs without human input between steps.

Writing the scoring prompt was the design challenge — getting Claude to 
evaluate fit consistently and return structured JSON I could act on 
required several iterations.

---

## Portfolio

kritikacsingh.com