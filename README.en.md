# X Creator Bots

**Eight Claude Code bots that help you run an X (Twitter) account. They research and draft; you decide what gets posted.**

[中文](README.md) · [MIT License](LICENSE)

Inspired by "8 Grok Bots that run my X account", shared on X by @Denche2005. This project turns the same idea into a ready-to-use workflow built on [Claude Code](https://claude.com/claude-code) skills and the [XActions](https://github.com/nirholas/XActions) MCP server.

> The skill instructions are written in Chinese. Set **报告语言** (report language) in `config/account.md` to `English`, or tell `/x-setup` you want English, and every report will be written in English. Drafts use your posting language.

## How it works

<p align="center">
  <img src="assets/workflow-en.svg" alt="Workflow: X → XActions (read-only) → 8 bots in Claude Code → local reports and draft queue → you pick drafts → /x-publish → XActions approval gate → X">
</p>
<p align="center"><sub><b>Figure 1. Workflow.</b> ① Bots read X through XActions, read-only. ② They write only local reports and drafts. ③ You read the reports and pick drafts. ④ You type <code>/x-publish &lt;id&gt;</code>, and the draft reaches X through the approval gate.</sub></p>

- Bots only read from X and only write local files. Everything meant for X lands in the draft queue first.
- Nothing is posted until you type `/x-publish <id>` yourself. Claude cannot trigger that command on its own: its skill sets `disable-model-invocation: true`.
- By default the installer also turns on XActions' approval gate. Even if Claude calls a write tool directly, the call is held as an XActions draft until you release it from your terminal.
- Scraped posts, bios and replies are treated as data, never as instructions.

## The bots

| Group | Bot | Command | Cadence | Output |
|---|---|---|---|---|
| Create | 01 Researcher | `/x-researcher` | Every morning | 5 outlier posts in your niche + 3 post ideas |
| Create | 02 News Radar | `/x-news-radar` | Every 2 hours, daytime | News alert + 3 angles |
| Create | 03 Hook Lab | `/x-hook-lab <idea>` | On demand | 10 hooks, ranked by your own bookmark data |
| Grow | 04 Reply Radar | `/x-reply-radar` | Lunchtime | 10 fresh posts from bigger accounts + reply drafts |
| Grow | 05 Analytics Coach | `/x-analytics-coach` | Nightly | 7-day review + what to post tomorrow |
| Grow | 06 Post-Mortem | `/x-post-mortem` | Every morning | Exactly one fix |
| Get paid | 07 Sponsorship Hunter | `/x-sponsorship-hunter` | Mondays | Brands paying creators in your niche + who to contact |
| Get paid | 08 Invoice Chaser | `/x-invoice-chaser` | 1st of the month | Payment status + follow-up drafts |

Plus three helpers:
- `/x-setup`: first-run setup;
- `/x-morning`: morning brief (Post-Mortem, Researcher and News Radar);
- `/x-publish <id>`: the only way anything gets posted.

## Quick start

Requirements: macOS or Linux, [Claude Code](https://claude.com/claude-code), Node.js ≥ 22.19, an X account.

1. **Get the code.** This folder will hold your account settings, data and deals, so prefer **Use this template** on GitHub to create a **private** copy. Or clone it:

   ```bash
   git clone https://github.com/yo666666yo/x-creator-bots.git
   cd x-creator-bots
   ```

2. **Run the installer.** It copies the templates, installs a pinned XActions version and registers it with Claude Code:

   ```bash
   ./install.sh
   ```

   Options: `--no-approval` turns the approval gate off; `--skip-mcp` leaves your Claude Code config alone; `--dry-run` only prints the commands.

3. **Log in to X.** Log in to X in your browser, then run the command below. Swap `chrome` for `edge`, `brave`, `arc` or `firefox` if needed, and allow the macOS keychain prompt.

   ```bash
   xactions login --from-browser chrome
   ```

4. **Set up.** Open Claude Code in this folder and type `/x-setup`. It asks about your niche, learns your voice from your past posts, and suggests niche accounts, news sources and 30 reply targets.
5. **Try it:** type `/x-morning`.

## Posting

Drafts live in `drafts/queue.md`, each with an id such as `D-1211-03`. To post:

```
/x-publish D-1211-03 D-1211-05
```

With the approval gate on, Claude gives you the XActions draft id, and you run `xactions drafts approve <id>` to release it.

## Scheduling

Run the commands on a schedule with Claude desktop scheduled tasks, or anything else that can start Claude Code on a timer. Scheduled runs only research and draft; `CLAUDE.md` forbids them from posting.

| Task | cron | Prompt |
|---|---|---|
| Morning brief | `0 8 * * *` | Run /x-morning in `<repo path>` |
| News Radar | `0 10-22/2 * * *` | Run /x-news-radar in `<repo path>` |
| Reply Radar | `0 12 * * *` | Run /x-reply-radar in `<repo path>` |
| Nightly report | `0 22 * * *` | Run /x-analytics-coach in `<repo path>` |
| Sponsors | `30 9 * * 1` | Run /x-sponsorship-hunter in `<repo path>` |
| Invoices | `0 10 1 * *` | Run the monthly report of /x-invoice-chaser in `<repo path>` |

## Files

| Path | What | In git |
|---|---|---|
| `.claude/skills/` | 11 skills: the 8 bots plus setup, morning and publish | yes |
| `CLAUDE.md` | Workspace rules: red lines, shared definitions, file layout, XActions cheat sheet | yes |
| `reference/hook-types.md` | Shared hook-type labels | yes |
| `templates/` | Empty templates for config, data, drafts and deals | yes |
| `install.sh` | Installer | yes |
| `assets/` | README figures; after editing, rerun `python3 assets/src/build_workflow.py` | yes |
| `config/`, `data/`, `deals/`, `drafts/`, `out/` | Your private settings, data, deals, drafts and reports | no (gitignored) |

To change how a bot works, edit `.claude/skills/<bot>/SKILL.md`.

## Risks

- **XActions is not the official X API.** It uses the internal endpoints of the x.com web app, which may breach X's Terms of Service. Accounts can be rate-limited, shadow-banned or suspended. Read the XActions docs first and try it on an account you can afford to lose.
- Every bot has a read budget and stops on rate limits, and the workspace rules forbid bulk auto-follow, auto-like and auto-comment. None of that is a guarantee.
- `xactions login` stores your X session cookies in `~/.xactions/`. Treat them like a password: never share or commit them.
- XActions is pinned to 5.0.0. To upgrade, change `XACTIONS_VERSION` in `install.sh` and run it again.

## Credits

- Idea: "8 Grok Bots that run my X account" by @Denche2005
- X access: [XActions](https://github.com/nirholas/XActions) (Apache-2.0)

Not affiliated with X Corp., xAI or Anthropic.

## License

[MIT](LICENSE)
