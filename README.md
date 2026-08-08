# Auto-Apply (Claude Code · Gemini CLI · Codex CLI)

An `/auto-apply` slash command for AI coding agents that searches job boards (LinkedIn, Indeed), matches each job to the right resume, fills out the application — preferring the company's own careers site over board-native quick-apply — and asks for your approval before every submit.

Everything is driven by plain JSON config files. No server, no accounts, no scraping API: the agent drives a real browser through the [Playwright MCP](https://github.com/microsoft/playwright-mcp), and you stay in the loop for logins, verification codes, and the final Submit click.

**No Claude subscription? No problem.** The same workflow ships in three agent-CLI formats — pick whichever you have access to:

| Agent CLI | Cost | Command file in this repo |
|---|---|---|
| [Gemini CLI](https://github.com/google-gemini/gemini-cli) | **Free** with a personal Google account (daily request limits apply) | `.gemini/commands/auto-apply.toml` |
| [Claude Code](https://claude.com/claude-code) | Claude Pro/Max subscription or API key | `.claude/commands/auto-apply.md` |
| [Codex CLI](https://github.com/openai/codex) | ChatGPT Plus/Pro subscription or API key | `codex/prompts/auto-apply.md` |

All three are generated from the same prompt; behavior is identical. The free Gemini tier is enough for a few applications per day — this workflow makes many browser-tool calls per application, so keep `max_applications_per_run` low there.

## How it works

```
/auto-apply linkedin only 1 job
        │
        ▼
 1. Load + validate config (refuses to run with TODO placeholders)
 2. Search each board with your keywords/filters
 3. For each job:
    ├─ dedup against applications.jsonl
    ├─ pick the right resume (scripts/match_resume.py) — no match → skip
    ├─ prefer the company's own ATS (Greenhouse/Lever/Workday/UltiPro…)
    │  over Easy Apply / Indeed Apply
    ├─ fill the form from profile.json + answers.json, upload the resume
    ├─ SHOW YOU A SUMMARY and wait for approval   ← auto_submit: false
    └─ record the outcome in applications.jsonl
 4. Report a results table
```

**What it never does:** fabricate experience, credentials, or eligibility answers; submit placeholder text; answer factual questions it can't know (it asks you instead); bypass CAPTCHAs, bot walls, or MFA (it hands those to you); mass-blast applications (per-run limit, quality over volume).

## Requirements

- One of: [Claude Code](https://claude.com/claude-code), [Gemini CLI](https://github.com/google-gemini/gemini-cli), or [Codex CLI](https://github.com/openai/codex)
- Node.js (for the Playwright MCP)
- Python 3.9+ (for the resume matcher — no packages needed)

## Setup

**1. Clone and enter the repo**

```bash
git clone https://github.com/kumarkalra22-lab/auto-apply-claude.git
cd auto-apply-claude
```

**2. Hook up your agent CLI + the Playwright MCP**

<details>
<summary><b>Claude Code</b></summary>

```bash
claude mcp add playwright -- npx '@playwright/mcp@latest'
```

The `/auto-apply` command is picked up automatically from `.claude/commands/`. Run `claude` inside the repo.
</details>

<details>
<summary><b>Gemini CLI (free)</b></summary>

```bash
npm install -g @google/gemini-cli
```

Nothing else to configure: this repo ships `.gemini/settings.json` (registers the Playwright MCP) and `.gemini/commands/auto-apply.toml` (the `/auto-apply` command). Run `gemini` inside the repo and sign in with your Google account when prompted.
</details>

<details>
<summary><b>Codex CLI</b></summary>

```bash
npm install -g @openai/codex
mkdir -p ~/.codex/prompts && cp codex/prompts/auto-apply.md ~/.codex/prompts/
```

Then register the Playwright MCP in `~/.codex/config.toml`:

```toml
[mcp_servers.playwright]
command = "npx"
args = ["-y", "@playwright/mcp@latest"]
```

Run `codex` inside the repo.
</details>

> Tip: the Playwright MCP uses a persistent browser profile by default, so board logins survive between runs. The first run will prompt you to sign in to LinkedIn/Indeed once, in a visible browser window.

**3. Fill in your details** (the command refuses to run while any required field says `TODO`):

| File | What goes in it |
|---|---|
| `auto_apply/profile.json` | Name, contact info, street address + zip (many ATS forms require them), education, work authorization, salary rules, `auto_submit` flag |
| `auto_apply/resumes.json` | One entry per resume PDF: id, label, path, and title keywords it should match |
| `auto_apply/answers.json` | Pre-written answers for open-ended questions, in your voice, from your real experience |
| `auto_apply/job_boards.json` | Your searches (keywords, location, recency), board settings, run limits |
| `auto_apply/companies.json` | Optional target list for `--careers` mode |

**4. Drop your resume PDF(s) into `auto_apply/resumes/`** and make sure each `path` in `resumes.json` points at one (relative paths are resolved from `auto_apply/`).

**5. Sanity-check the matcher**

```bash
python3 auto_apply/scripts/match_resume.py "Senior Software Engineer, Payments"
```

You should see your resume JSON, not `NO_MATCH`.

**6. Run it** — start your agent CLI (`claude`, `gemini`, or `codex`) inside the repo, then:

```
/auto-apply linkedin only 1 job
```

## Usage

| Command | What it does |
|---|---|
| `/auto-apply` | Every search in `job_boards.json` on every enabled board |
| `/auto-apply linkedin` | LinkedIn only |
| `/auto-apply indeed` | Indeed only |
| `/auto-apply linkedin only 1 job` | LinkedIn, stop after 1 submitted application |
| `/auto-apply --search "Staff Engineer"` | Ad-hoc search with those keywords |
| `/auto-apply --careers Stripe, Figma` | Skip boards; apply via those companies' careers pages |

## Key behaviors worth knowing

- **Submit gate.** With `"auto_submit": false` (the default, recommended), the agent shows you a summary — company, title, resume used, adapted answers — and waits for your explicit OK before clicking Submit. Set it to `true` only once you fully trust your config.
- **Company site first.** Recruiters weight direct applications higher, and full ATS forms carry your real resume. Easy Apply is the last resort, not the default.
- **Honest screening answers.** Work authorization, sponsorship, years of experience, conflict-of-interest questions — answered from `profile.json` or asked to you live. If the honest answer disqualifies, it answers honestly.
- **Dedup log.** Every outcome (submitted / skipped / failed) is appended to `auto_apply/applications.jsonl` with both the board URL and the company-site URL, so the same job found on either surface won't be applied to twice.
- **Human handoffs.** Logins, email verification codes, CAPTCHAs, and ATS account creation are yours — the agent pauses and asks. Expect to be nearby during a run.

## Privacy

Your filled-in config is personal data. Resume PDFs are git-ignored by default; `applications.jsonl` is your application history. **If you fork this repo to keep your own config, keep that fork private.**

## Responsible use

This tool automates *your* browser filling *your* applications, one at a time, with you approving submissions — but automated access may still be against the terms of service of LinkedIn, Indeed, or individual ATS providers. Use judgment: keep run limits low, don't mass-apply, and stop if a site pushes back (CAPTCHA, bot wall, account warnings — the command is instructed to hand off to you rather than evade, and evasion is on you if you instruct otherwise). You are responsible for every application submitted under your name. Applications are hard to un-send.

## Repo layout

```
.claude/commands/auto-apply.md   ← the workflow, as a Claude Code slash command
.gemini/commands/auto-apply.toml ← same workflow for Gemini CLI (free tier)
.gemini/settings.json            ← registers the Playwright MCP for Gemini CLI
codex/prompts/auto-apply.md      ← same workflow for Codex CLI (copy to ~/.codex/prompts/)
auto_apply/
  profile.json                   ← who you are
  resumes.json                   ← resume PDFs + matching keywords
  answers.json                   ← your pre-written answers
  job_boards.json                ← searches, board settings, limits
  companies.json                 ← optional target companies for --careers mode
  applications.jsonl             ← append-only application log (starts empty)
  resumes/                       ← your PDFs (git-ignored)
  scripts/match_resume.py        ← resume ↔ job-title matcher
```

## License

MIT — see [LICENSE](LICENSE).
