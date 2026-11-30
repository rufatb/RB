# The morning rescue — a fresh session, on its own machine (2026-11-11)

**STATUS: LIVE CONFIGURATION VERIFIED; EMAIL TEST NOT YET PASSED** (11-11: the
account limit; 11-30: the appended test did not run).
On 2026-11-11, the existing backup `trig_0149j21hvLZnN8zKTBV7NzaQ` was saved
and reopened to verify: active weekdays at 08:56 ET, repository `rufatb/RB`,
Gmail attached, Opus 5.5 pinned, and complete production instructions restored.
The exact approved `.claude/settings.json` is on main in `7d84faf` (PR #20).
All five stored live prompts were reopened and their stand-down guards checked;
the primary morning prompt retains all ten steps. No duplicate task was created.

| Live guarded task | ID |
|---|---|
| 08:50 morning | `trig_019gG1a95dMsCSFteWhcra7w` |
| 09:38 watchdog | `trig_019ChCnZMKREY4ADM1vSanVH` |
| 09:50 bridge | `trig_01Q4vmVeGvyg7CAFdi7iy2uR` |
| Noon | `trig_01Xcy8mXhQqQzbBV5P5MeFZq` |
| Evening | `trig_016cq9JeHMTFPEbcCGPC9QZQ` |

**Why it exists.** The morning runs in the owner's persistent session
(`ROUTINE_PROMPT.md`). On 2026-11-11 that session's machine was down from about
08:18 to 09:20 ET: the 08:50 Routine waited in the queue, the morning job
started at 09:23, every staging step was skipped for want of time, and the
09:46 report went out with no model picks. The 09:38 watchdog and 09:50 bridge
are in the same session, so they were down too. The initial failure was the
queued session. Misleading publication and recovery status messages were
separately repaired.

This Routine fires a FRESH session on a fresh machine. It runs the whole
morning only when the owner's session is not delivering it:

* no "RB Morning Decision", "RB Council Flash", "RB Daily Report" or "RB Morning
  Rescue" email for today in Gmail, **and**
* the owner's session is not connected (`get_session`), or it is connected but
  has sent nothing by 09:05 ET.

When it acts, it first sends a one-line "RB Morning Rescue — DATE" email. That
email is the signal: every Routine in the owner's session searches for it and
stands down (starts nothing, sends nothing, pushes nothing), so the two
machines never both deliver. Before each of its own sends the rescue searches
again, and stands down if the owner's session sent first.

| Field | Value |
|---|---|
| Name | `RB morning rescue — 08:56 ET, fresh session: runs the morning only if the owner's session is down` |
| Schedule | `CRON_TZ=America/New_York 56 8 * * 1-5` (08:56 ET is 05:56 PT, outside the 06:00–09:00 PT window where runs can be delayed) |
| Target | a fresh session per fire (`create_new_session_on_fire`), Gmail connector attached |
| Repository | `rufatb/RB`, reviewed `main`; explicitly clone it if a fresh machine has no checkout |
| Model | `claude-opus-5-5`, as explicitly selected by the owner |
| Its record | pushed if this session can push; always published on the artifact (`record/…`), where the owner's 16:20 evening job imports it (`record_import.py`) |

**What it cannot do.** It cannot answer a council ballot or the Claude desk as
the session (both go through OpenRouter, statelessly, as on any morning). It
cannot run the noon check (the owner's session does, from the imported report).
Its record files that are not on the artifact (`data/news_calls.csv`,
`data/us_preopen_calls.csv`, the wire archive) are lost for that day if its
push is refused; the evening job's own collectors fill the wire again.

**Permission prompts.** The owner approved `.claude/settings.json` with
`permissions.allow` entries for `Bash`, `Artifact`, `mcp__Gmail__search_threads`,
`mcp__Gmail__get_message` and `mcp__Gmail__send_message`. It contains the exact
approved allow-list; it does not attach Gmail or override organization policy.

**One setup test: attempted, not passed.** The owner authorized one verification
email. The backup was temporarily given an email-only test prompt and `Run now`
was requested once. History lists the 2026-11-11 11:34 ET attempt as Error:
"You've hit your 5-hour limit", resetting at 18:10 UTC (13:10 ET). Execution
stopped before Gmail ran, so there is no successful test message ID. Production
instructions were restored, saved and read back; tomorrow's normal schedule
remains active. No second attempt or delayed retry was scheduled. This task's
extra-trigger menu offers GitHub/API triggers, not another scheduled time.

The remaining verification is to run the same backup with the email-only test
after the limit resets, search for an existing exact test subject first, send
at most one message with a complete HTML body, read that actual message back,
and restore the production instructions before finishing. The test subject is
`RB Morning Rescue TEST — 2026-11-11 — setup verification`; it is deliberately
ignored by all five takeover guards. Start no research or publication in this
test. Never call the backup end-to-end verified until its run and Gmail IDs
are checked. The backup protects against the primary session stalling; it
still shares Claude account usage limits.

**A second attempt, 2026-11-30 12:02 ET: no test email.**
* **What was done.** The backup was fired once (`fire_trigger`), with the
  email-only test as appended text. Its stored prompt and keys were left
  untouched.
* **What happened.** Its session (`cse_01DF2UjcjwGLtbxZE7ZMfFZR`) ended in 58 s
  and cost $1.32. It sent nothing:
  * no test email;
  * no takeover announcement either, correctly, since today's emails existed.
    The stand-down path held again.
* **Why the test did not run is not known.** A trigger-fired session's
  transcript cannot be read from the owner's session.
* **So:** the backup is still not verified end to end. The method above
  remains: a temporary email-only prompt, then the production instructions
  restored. Do not fire it again with appended text without knowing why this
  one did not run.

**Synced 2026-11-26 (owner).** Step E gained the owner's session's rules for the
report's send: the Gmail-call marker (`gmail_delivery.py --calling`), a
RECONCILE retry only on positive evidence that Gmail was never called, and
the received-HTML verification of a News Desk edition.

Keep this file in sync with the live Routine. The `<...>` placeholders are the
only difference: the live prompt carries the real keys.

---

OWNER SETUP AUTHORIZATION: The owner explicitly approved this backup, its Gmail read/send access, repository permission file, and one verification email on 2026-11-11. Carry out the configured work without asking for those approvals again. Organization policies still apply.

RB MORNING RESCUE (08:56 ET, a fresh session on its own machine). The owner's morning runs in their own session at 08:50. If that session is down, you run the morning instead, so the owner still gets picks before the open. Work autonomously; do not ask questions. Never create, modify, enable, disable or delete any Routine. Never call a pick a prediction, never average the models.

A. SYNC. If `/home/user/RB` does not exist, `git clone https://github.com/rufatb/RB /home/user/RB`. `cd /home/user/RB`, `git fetch origin && git checkout main && git pull --ff-only`, then `python -m pip install -q -r requirements.txt`. If `python -c "import dashboard,datetime as d,zoneinfo;print(dashboard.is_trading_day(d.datetime.now(zoneinfo.ZoneInfo('America/New_York')).date()))"` prints False, end with one line. Load the tools NOW with ToolSearch: `select:mcp__Gmail__send_message,mcp__Gmail__search_threads,mcp__Gmail__get_message`, and the session lookup (`get_session`, claude-code-remote) if it is not callable.
  NO GMAIL, NO RESCUE: if the Gmail tools cannot be loaded (this Routine needs the Gmail connector attached in the owner's claude.ai Routines settings), end at once with one line: "rescue not armed: no Gmail in this session". Do nothing else: without Gmail you cannot tell whether the owner's session is delivering, and two machines must never both run the morning.

SESSION LOOKUP FALLBACK: If session lookup is unavailable or inconclusive, keep checking Gmail until 09:05 ET and take over only if nothing has been delivered; do not guess that the primary is disconnected.

B. IS THE OWNER'S SESSION DELIVERING? today = the America/New_York date.
  1. Gmail `search_threads`: `subject:"RB Morning Decision — <today>" OR subject:"RB Council Flash — <today>" OR subject:"RB Daily Report — <today>" OR subject:"RB Morning Rescue — <today>"`. Any result → end with one line: "the owner's session is delivering; nothing to do".
  2. `get_session` with session_id `session_01EJ4EpBx1ragA9hkDR3MMvm`. If its `connection_status` is "connected": run `python rescue_wait.py --seconds 110` and repeat B.1 after each call, until `TZ=America/New_York date +%H:%M` reads 09:05 or later. A result at any point → end with one line. Not connected, or 09:05 with nothing sent → C.

C. ANNOUNCE (this email is the signal the owner's session stands down on). Gmail `send_message` ONCE to ["rufat.baghirov97@gmail.com"], subject `RB Morning Rescue — <today> — the scheduled session did not answer; a backup run is preparing today's picks`, body: "Started <HH:MM> ET on a fresh machine because the owner's session was <not connected / connected but had sent nothing by 09:05>. The pre-open decision follows as soon as it is sealed; the 09:31 open check and 09:46 report retain their usual windows. Read-only research, not orders." No htmlBody (exempt from the HTML check). Note its message id.

D. CREDENTIALS (this machine has none).
  export RB_STATE_DIR=.rb-state DEEPSEEK_MODEL=deepseek-v4-pro
  mkdir -p .rb-state/secrets && chmod 700 .rb-state/secrets
  printf '%s' '<DEEPSEEK_API_KEY>' > .rb-state/secrets/deepseek_api_key
  printf '%s' '<OPENROUTER_API_KEY>' > .rb-state/secrets/openrouter_api_key
  printf '%s' '<GEMINI_API_KEY>' > .rb-state/secrets/gemini_api_key
  printf '%s' '<FMP_API_KEY>' > .rb-state/secrets/fmp_api_key
  chmod 600 .rb-state/secrets/*
  printf 'deepseek-v4-pro\n' > .rb-state/deepseek_model.txt

E. THE MORNING. Read `ROUTINE_PROMPT.md` (in the checkout) from "THE HTML CHECK" to the end and follow it exactly — STEP 3 to STEP 10 — with these changes:
  - STEP 1 and STEP 2 are done (A and D above), and its rescue check does not apply to you: you are the rescue.
  - BEFORE EVERY SEND (the decision in STEP 4, the open check in STEP 4, the email in STEP 7): Gmail-search today's subject of that email (`RB Morning Decision — <today>`, `RB Open Check — <today>`, `RB Daily Report — <today>`). If one exists that you did not send, the owner's session is delivering after all: send nothing more, `pkill -f morning_full.sh`, push nothing, and end with one line saying so.
  - THE REPORT'S SEND follows the owner's session's rules exactly. Run `python gmail_delivery.py --calling` IMMEDIATELY before the report's `send_message`, and send only when it prints CALLING. On RECONCILE (STEP 5), retry only when `gmail_called` is false and your own earlier attempt has stopped; an empty Sent search alone is never enough; otherwise send nothing more and flag the delivery for review in STEP 10. You cannot see the owner's session's claims from this machine, so Gmail is your only evidence of what it sent: the search before every send stays.
  - THE HTML: after the report's send, THE HTML CHECK, then STEP 7's received-HTML verification (Gmail `get_message` RAW, `python received_html.py`, `python news_edition.py verify-delivery`). A failed check is reported with the original message id in STEP 10, never resent.
  - STEP 8: publish to the artifact as written, and add `"record/ledger.csv" -> ledger.csv` and `"record/universe_prints.csv" -> universe_prints.csv` to its files. The owner's evening job imports `record/` from there.
  - STEP 9: try the push once with the retries it describes. If it is refused (not a network error), say so in the summary: the artifact copy is the record.
  - STEP 10: start the summary with "RESCUE RUN" and the announcement's Gmail id.
YOUR TURN ENDS ONLY AFTER STEP 10. Ending it earlier gets this machine reclaimed and kills the morning job (2026-09-24).
