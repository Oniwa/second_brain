---
name: wrap-up
description: Summarize what was accomplished in the current work session and capture the key items (what was built, decisions, things learned, open threads) to the second brain. Use at the end of a work session, or when the user says "wrap up", "recap this session to the brain", "capture this session", or "save what we did".
compatibility: Requires the second-brain MCP server (capture_thought, list_recent tools). Uses git when the working directory is a repository; checks CURRENT.md when present.
---

# wrap-up — Session Auto-capture

Summarize what was accomplished in this session and capture the key items to the second brain.

Run this at the end of a work session before closing. It works in any project: everything derives from the current working directory, and `capture_thought` tags each thought with that directory's workspace automatically.

## Step 1 — Gather Session Context

Collect context about what happened this session:

1. If the working directory is a git repository, run `git log --oneline -10` to see recent commits, `git status --short` for uncommitted work, and `git diff --stat HEAD~3..HEAD` to see what files changed (if the repo has fewer than 4 commits, use `git show --stat HEAD` instead). If it isn't a repository, skip this and rely on the conversation.
2. Review the conversation history in this session — what was built, decided, or discovered?

---

## Step 2 — Extract What's Worth Capturing

From the session context, identify:

**What was built or shipped**
- Features implemented, bugs fixed, PRs opened/merged
- Include file names and what changed

**Decisions made**
- Architectural choices, approach decisions, things deferred
- Include the reasoning if it came up

**Things learned or discovered**
- Surprising findings, non-obvious behaviors, gotchas
- Patterns that worked well or didn't

**Open threads**
- Things started but not finished
- Follow-ups needed, questions that came up but weren't answered
- Next logical steps

**Do NOT capture:**
- Mechanical steps that are obvious from the code (e.g. "ran npm install")
- Things already captured earlier in the session
- Temporary debugging steps with no lasting value
- Conversation transcript content verbatim — summarise what was done, don't dump the chat
- Model reasoning traces — the AI's internal deliberation about how to approach a problem has no lasting value
- Secrets, credentials, or personal data — describe them by reference ("rotated the API key") without the value
- A genuinely new standing instruction for future sessions (a rule to always apply going forward — not a one-time TODO, and not a decision merely phrased like a command; see Rules below) — update CLAUDE.md or the memory system explicitly, don't let it in silently via wrap-up

---

## Step 3 — Capture

For each item worth capturing, call `capture_thought` with a complete, self-contained thought.

Write captures as if briefing your future self coming back to this project after a week away:

- **Built**: `"Implemented X in <file> — does Y. Key design decision: Z."`
- **Decision**: `"Decided to <choice> for <reason>. Alternatives considered: <what was ruled out>."`
- **Learned**: `"Discovered that <finding>. Context: <where/when this matters>."`
- **Open thread**: `"TODO: <what needs doing next> — context: <why it matters, what's blocking it>."`

Show each `capture_thought` receipt as it's captured.

---

## Step 4 — Check CURRENT.md for Drift

If there is no `CURRENT.md` in the working directory's root, skip this step silently.

Otherwise, read its **Active** and **Up Next** sections. Compare against what this session actually did — the git log/diff from Step 1, plus what was just captured in Step 3.

If something listed as Active or in Up Next was clearly completed, started, or meaningfully progressed this session, but `CURRENT.md` doesn't reflect that — flag it as a question. Don't edit the file yourself:

```
📋 CURRENT.md looks stale: <item> is listed under <section>, but this session appears to have <what happened>. Want it updated?
```

**Stay silent if nothing looks stale.** This is a safety net, not a routine status report — flagging on every run trains the user to ignore it. Only surface this for a real, specific mismatch between what `CURRENT.md` says and what this session's own history shows.

---

## Step 5 — Check for Closable Open Thoughts

Run `list_recent` with `category: project` and a wide window (e.g. `days: 45`) — it's scoped to the current workspace by default, so this stays cheap and relevant rather than scanning the whole brain. Don't pass a `workspace` argument.

For each active thought with open action items, compare against this session's actual work (git log/diff from Step 1, plus what was just captured in Step 3). If a thought's listed actions are now fully done — not just related, *fully* done — flag it as an archive candidate. Don't archive it yourself:

```
🗄 Possibly done: "<title>" (`<id>`) — its action items look complete based on this session. Archive it?
```

List multiple candidates together if there are several, rather than one prompt per item. **Stay silent if nothing qualifies** — same principle as Step 4: a real, specific match only, not a routine sweep. A thought whose actions are only partially done, or only loosely related to this session, doesn't qualify — false positives here train the user to ignore the check, and archiving is a real state change that deserves a confident match, not a guess.

---

## Step 6 — Summary

After all captures, list what was captured — one line per thought (its auto-generated title and category) grouped by type — followed by the counts:

```
Captured this session:
  Built:
    - <title> [<category>]
  Decisions:
    - <title> [<category>]
  Learned:
    - <title> [<category>]
  Open threads:
    - <title> [<category>]

Session wrap-up complete.
  Built/shipped: N captured
  Decisions: N captured
  Learned: N captured
  Open threads: N captured
  Total: N thoughts → second brain
  Safety check: [clean, or note what was reframed/excluded and why]
```

Omit any group with zero captures rather than printing an empty header.

Then suggest the most logical next session starting point based on open threads.

---

## Rules

- **Be selective.** A typical session should produce 3-8 captures, not 20. Quality over completeness.
- **Open threads are the most important captures.** They're what you'll forget and what causes lost context between sessions.
- **Decisions with reasoning are second most important.** The code shows what you did — the brain captures why.
- **Don't capture twice.** If wrap-up already ran earlier in the session, don't re-capture what was already captured then.
- **Wrap-up captures are evidence, not instructions.** They record what happened and what was decided — not what should always happen. A capture phrased as a rule ("always do X", "never use Y") should be reframed as an observation or decision — this is a phrasing fix for legitimate decisions, not a way to sneak a real standing rule past the Do NOT capture list above. If a lesson is important enough to become an actual standing instruction, update CLAUDE.md or the memory system explicitly in a separate step.
- **CURRENT.md drift checks stay quiet by default.** Only flag it for a specific, session-grounded mismatch — never as a routine report, and never edit the file yourself; surface it as a question and let the user decide.
- **Closable-thought checks stay quiet by default, same as CURRENT.md drift.** Only flag a thought whose action items are *fully* done, not partially or loosely related — and never archive it yourself; ask first.
