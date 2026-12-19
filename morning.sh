#!/usr/bin/env bash
# morning.sh — the unattended 09:46 run.
#
# WHY THIS EXISTS AND NOT JUST `python brief.py`. The report WRITES the day's
# permanent record: ledger rows, universe prints, the advice row. Running it
# without pushing leaves that record on one machine only — which is exactly the
# failure that stranded 2026-09-08 on a single branch and would have lost the
# session had it not been caught. An automated run that does not push is an
# automated way to fork the record.
#
# ORDER MATTERS: pull, run, push. Pulling first means the run sees every other
# machine's record; pushing last means this machine's record reaches them.
#
# EXIT CODES, so cron can tell "nothing to do" from "broken":
#   0  ran and published (or correctly re-read an already-published board)
#   3  not a trading day / market shut — expected, not an error
#   4  the engine REFUSED on an integrity guard (clock, feed, coverage)
#   5  ran but MISSED THE PUBLICATION WINDOW — no board recorded
#   6  PUBLISHED, but provenance was not clean — the record is safe and the
#      run used code that is not the whole of main. Investigate same day.
#   1  something actually failed
#
# daily_job.py performs explicit publication and writes the three artifacts.
# brief.py without --publish remains a preview.
#
# THE WINDOW IS 60 SECONDS: execution.clock_status marks a run LATE at 09:47:00
# and the check happens AFTER acquisition, not at process start. So the job
# must be scheduled early enough that fetching 21 names FINISHES inside the
# 09:46 minute. Starting at 09:46:00 is already too late on a slow feed.
#
# Nothing here places, sizes or cancels an order. It runs a read-only report
# and commits the record of what that report said.

set -uo pipefail
cd "$(dirname "$0")" || exit 1

log() { printf '[%s] %s\n' "$(TZ=America/Toronto date '+%F %H:%M:%S %Z')" "$*"; }

# ── 1. SYNC FIRST (house rule 6) ───────────────────────────────────────────
log "pulling"
if ! git pull --ff-only 2>&1 | tail -2; then
    log "PULL FAILED — refusing to run on a possibly stale record."
    log "  A board published from a stale clone can duplicate or contradict"
    log "  rows another machine already wrote. Resolve by hand, then re-run."
    exit 1
fi

# ── 1b. AM I RUNNING EVERYTHING THAT EXISTS? ───────────────────────────────
# The pull above proves this clone matches origin/main. It says NOTHING about
# whether main is the whole of the work: `clock_vs_data` sat finished on
# another branch for five weeks and every morning ran without it, and
# build_social.py -- a FORWARD collector, whose lost days cannot be back-filled
# -- sat unmerged for two. Both looked perfect to `git status` and to the test
# suite, which passes fine on an incomplete main.
#
# This DOES NOT BLOCK the report. A day's record is worth more than a tidy
# branch list, and refusing to publish over an unmerged research branch would
# trade a real loss for a bookkeeping one. It warns, and it colours the exit
# code so the cron mail cannot be mistaken for an ordinary morning.
provenance_clean=1
if prov="$(python provenance.py 2>&1)"; then
    log "provenance: clean — main is everything, and this is main"
else
    provenance_clean=0
    log "PROVENANCE NOT CLEAN — the run below is not everything that exists:"
    printf '%s\n' "$prov" | sed 's/^/    /'
fi

# ── 2. TRADING DAY? ────────────────────────────────────────────────────────
# NOTE: capture the status DIRECTLY. Writing `if ! python -c ...; then rc=$?`
# captures the status of the NEGATION -- always 1 -- so the script's own
# exit 3 never survives and every holiday reports as a hard failure. Found by
# running it, not by reading it.
python -c "
import datetime as dt, sys
import dashboard as D
sys.exit(0 if D.is_trading_day(dt.date.today()) else 3)
" 2>/dev/null
rc=$?
if [ "$rc" -eq 3 ]; then
    log "not a trading day — nothing to run. This is not an error."
    exit 3
elif [ "$rc" -ne 0 ]; then
    log "could not determine whether today is a trading day (exit $rc) —"
    log "  treating as an error rather than assuming the market is open."
    exit 1
fi

# ── 2b. IS THE PRE-OPEN HISTORY CACHE WARM? ────────────────────────────────
# Checked, not built. bar_cache refuses to run at or after 09:30 and it is
# right to: it stages the PRIOR session's bars.
#
# A cold cache does not fail loudly. It makes the 09:46 job fetch the whole
# universe's 60-day history live inside a 22-second budget, against a provider
# that rate-limits — and what reaches the inbox is "intraday: TimeoutExpired
# after 22.0s" and "Freshly evaluated names: 0". That is a scheduling fault
# wearing a data-outage costume, and it emptied the 2026-09-10 email.
if [ -n "${RB_INTRADAY_CACHE_DIR:-}" ]; then
    if python - "$RB_INTRADAY_CACHE_DIR" <<'PYEOF'
import datetime as dt, json, pathlib, sys
try:
    m = json.loads((pathlib.Path(sys.argv[1]) / "manifest.json").read_text())
except (OSError, ValueError):
    sys.exit(1)
sys.exit(0 if m.get("complete") and m.get("session") ==
         dt.date.today().isoformat() else 1)
PYEOF
    then
        log "intraday history cache: warm for today"
    else
        log "INTRADAY HISTORY CACHE IS COLD OR STALE — the 09:46 fetch will try"
        log "  to stage the whole universe inside its 22s budget and will very"
        log "  likely time out. Check rb-prepare.timer (08:05 ET). Continuing;"
        log "  a degraded board is still worth recording."
    fi
else
    log "RB_INTRADAY_CACHE_DIR unset — no pre-open cache configured"
fi

# ── 3. THE REPORT ──────────────────────────────────────────────────────────
# daily_job also writes the text, HTML and JSON artifacts. Both daily_job and
# brief.py --publish use the immutable Store through brief.compute.
# `deploy/rb-report.service` used to call
# daily_job DIRECTLY, which is why the record never reached the repository --
# it published into the state dir, emailed, and never pulled, never checked
# provenance and never pushed a single CSV. Two sessions went unrecorded that
# way. One entrypoint now does all four.
#
# --send is deliberately NOT passed here. With it, daily_job prints only the
# SMTP result, and the LATE / refusal greps below would have nothing to read.
# Sending is step 3b, after those guards have had their say.
: "${RB_STATE_DIR:=.rb-state}"
# A 09:45 service start is preparation only. daily_job rejects publication
# before 09:46; it does not wait for the timer automatically.
# REQUIRED imports block. OPTIONAL ones (the day-99 DeepSeek factor layer) do
# NOT — they are shadow, unadopted, read from a pre-staged snapshot, and
# brief.compute already records their absence and degrades. Letting an
# optional research module's missing SDK cost the whole day's record and email
# would be the `ExecStart=-` mistake wearing a dependency-list costume. The
# degradation is announced here; it is not swallowed.
runtime_out="$(python runtime_check.py 2>&1)"
runtime_rc=$?
printf '%s\n' "$runtime_out"
if [ "$runtime_rc" -ne 0 ]; then
    log "runtime imports failed before report acquisition"
    exit 1
fi
if printf '%s' "$runtime_out" | grep -q '"degraded": true'; then
    log "RUNTIME DEGRADED — an OPTIONAL import failed; see optional_failures"
    log "  above. The board and email still publish; the DeepSeek factor"
    log "  section will read UNAVAILABLE. Fix with: .venv/bin/pip install -r"
    log "  requirements.txt"
fi
python wait_for_publication.py
wait_rc=$?
if [ "$wait_rc" -ne 0 ]; then
    log "publication clock preparation failed"
    exit 1
fi
log "running the report"
out="$(TZ=America/Toronto python daily_job.py \
        --state-dir "$RB_STATE_DIR" \
        --output-dir "$RB_STATE_DIR/latest" 2>&1)"; rc=$?
printf '%s\n' "$out"

if [ $rc -ne 0 ]; then
    log "daily_job.py exited $rc"
    exit 1
fi

# An integrity refusal is a SUCCESSFUL run that correctly declined to publish.
# It must not look like a normal morning to whoever reads the cron mail.
if printf '%s' "$out" | grep -qiE "REFUSING TO PUBLISH|CLOCK IS BEHIND|FEED IS STALE|NOTHING PUBLISHED|MARKET CLOSED"; then
    log "the engine REFUSED to publish on an integrity guard — see the output above."
    log "  No orders, no ledger rows. Fix the cause and re-run; do not override."
    exit 4
fi

# A late run still freezes an informational report. It cannot create a fresh
# morning entry; preserve that distinction in the operational exit status.
late=0
if printf '%s' "$out" | grep -qiE "LATE — informational|entry window missed|outside 09:46 delivery minute"; then
    late=1
    log "MISSED THE 09:46 PUBLICATION WINDOW — the page above is informational."
    log "  An informational publication is preserved; no fresh morning entry."
fi

# ── 3b. SEND IT ────────────────────────────────────────────────────────────
# A LATE run STILL gets emailed. Silence is the worse failure: it looks
# identical to a job that never ran, and that ambiguity is what made a whole
# session unexplainable. The subject line carries the state
# (deliver_report.subject_state), so an informational or all-ABSTAIN morning
# announces itself in the inbox list rather than in paragraph three.
#
# deliver_report claims the delivery in the Store before handing DATA to SMTP,
# so a re-run returns ALREADY_ATTEMPTED instead of sending twice.
#
# THE GUARD USED TO READ THE ENVIRONMENT DIRECTLY, and a scheduled container is
# fresh, so it took the else branch EVERY morning and logged one quiet line:
# "no RB_SMTP_USER / RB_REPORT_TO — published without emailing". The run exited
# 0, the Routine reported SUCCEEDED, the board really was published, and the
# inbox was empty with nothing saying an email had even been attempted. Let
# deliver_report decide now — it reads the private files too — and make the
# unconfigured case a NAMED line the summary can quote (house rule 1).
session="$(TZ=America/Toronto date +%F)"
send_out="$(TZ=America/Toronto python deliver_report.py \
              --state-dir "$RB_STATE_DIR" --session "$session" 2>&1)"
case $? in
    0) log "DELIVERY: email sent — $send_out" ;;
    2) log "DELIVERY: NOT EMAILED — no SMTP credential in this container."
       log "  The board IS published and the page IS updated; only the inbox"
       log "  copy is missing. Note that on a Claude Code container a credential"
       log "  alone would NOT fix this — smtp.gmail.com is unroutable through the"
       log "  agent proxy on 25/465/587 (measured 2026-09-20), so the send would"
       log "  fail at the socket with a valid password. The HTTPS path is the"
       log "  Gmail connector plus prepare_delivery.py's gmail_payload.json."
       printf '%s\n' "$send_out" | sed 's/^/    /' ;;
    *) log "DELIVERY: EMAIL FAILED — the board IS published and the record below"
       log "  still travels; only delivery failed. Do not re-run the report."
       printf '%s\n' "$send_out" | sed 's/^/    /' ;;
esac

[ "$late" -eq 1 ] && exit 5

# ── 4. PUSH THE RECORD ─────────────────────────────────────────────────────
# Only the record. Never code — an unattended job must not publish edits
# nobody has read.
# ── 4b. DID THE 09:20 ATTENTION COLLECTOR ACTUALLY FIRE? ───────────────────
# Checked here, NOT run here. build_social.py is registered to collect at
# 09:20 ET, pre-open, because a snapshot taken after 09:46 contains the
# market's reaction to the open — running it from this wrapper would be
# look-ahead wearing a scheduling convenience as a disguise, and every row so
# collected is marked decision_usable:false for exactly that reason.
#
# Forward collection cannot be back-filled. A missed morning is a permanently
# missing session, so silence is the wrong response to a missing snapshot.
today_snap="data/social/$(TZ=America/Toronto date +%F).json"
if [ -f "$today_snap" ]; then
    if ! grep -q '"decision_usable": true' "$today_snap"; then
        log "attention snapshot exists but was collected AFTER 09:46 — it is"
        log "  marked unusable as a feature. Check the rb-social timer."
    fi
else
    log "NO ATTENTION SNAPSHOT for today ($today_snap) — the 09:20 collector"
    log "  did not run. This session cannot be recovered later; forward"
    log "  collection has no history endpoint. Check rb-social.timer."
fi

git add -- ledger.csv universe_prints.csv positions.csv data/advice.csv 2>/dev/null
# Day-150: the pre-open desk's second read (morning_full.sh, about 08:52)
# appends to its own ledger. By exact path and on its own line: a path git
# does not know fails its whole `git add`. The press archive it also writes
# rides in the session's own `git add data/newswire/` (STEP 9, and the 08:12
# Routine); a directory is never staged from this unattended job.
git add -- data/us_preopen_calls.csv 2>/dev/null
# Only TODAY'S snapshot, by exact path — never the directory. A directory
# stage would carry anything that happened to be sitting in it, which is the
# same "publish edits nobody has read" failure this job stages narrowly to
# avoid. The snapshot is a record: forward collection cannot re-derive it.
git add -- "$today_snap" 2>/dev/null
# Preserve delivery claims and any other records even on a missing board.
# Report an unrecorded morning to the scheduler only after the push.
record_missing=0
if ! grep -q "^$session," ledger.csv universe_prints.csv; then
    record_missing=1
    log "RECORD NOT WRITTEN — no selections or universe prices for $session"
fi
if git diff --cached --quiet; then
    [ "$record_missing" -eq 0 ] || exit 7
    log "no new record rows (already published today) — nothing to push"
    [ "$provenance_clean" -eq 1 ] || exit 6
    exit 0
fi

git commit -q -m "record: $(TZ=America/Toronto date +%F) board (automated 09:46 run)" || {
    log "COMMIT FAILED — the record is on this machine only. Push by hand."; exit 1; }

for attempt in 1 2 3 4; do
    if git push -q origin HEAD 2>&1; then
        log "record pushed"
        [ "$record_missing" -eq 0 ] || exit 7
        [ "$provenance_clean" -eq 1 ] || exit 6
        exit 0
    fi
    log "push failed (attempt $attempt) — retrying"
    sleep $((2 ** attempt))
done

log "PUSH FAILED after 4 attempts. The record is committed LOCALLY but this"
log "  machine is now the only copy. Push by hand before running anywhere else."
exit 1
