---
name: gpt-harness
description: >-
  Run GPT workers (ASTRA for backend labour, seams, knowledge-heavy work,
  i18n catalogues and audits; Daybreak Blue as its fallback) from Claude Code on the web
  through the `gpt-agent` and `gpt-relay` commands. Use it in web/cloud
  sessions whenever the delegation rules send work to `gpt-worker` or
  `astra-worker`: those subagents need the local ClaudeRipple router, which a
  web container does not have. On a machine where `Agent(gpt-worker)` works,
  use that instead.
---

# GPT harness for the web

A web container has no ClaudeRipple router, so `Agent(gpt-worker)` and `Agent(astra-worker)` would silently run on Claude. Call GPT through Bash instead. Both commands start a local proxy (127.0.0.1:8788, `gpt-proxy.mjs`) when it is not running; it translates Anthropic Messages calls into the ChatGPT codex backend.

## Commands

```bash
gpt-agent /tmp/brief.md                    # ASTRA (gpt-6.3-astra), high: the main labourer
gpt-agent -m daybreak /tmp/brief.md        # Daybreak Blue (gpt-5.6-sol + daybreak_blue): fallback when ASTRA refuses or fails twice
gpt-agent -e max /tmp/brief.md             # only for a hopelessly hard problem
gpt-agent -t Read,Grep,Glob /tmp/brief.md  # review only, no write access
gpt-relay -m astra /tmp/question.md        # opinion with no tools; paste the code in
gpt-check                                  # first session in an environment
```

- `gpt-agent` runs a child `claude -p` whose model is GPT, so GPT holds the tools itself. Write the brief to a file with absolute paths, the settled interfaces, the files it may touch, the gate commands and the report format. Its self-report is not a gate: read the diff and run the gates yourself.
- Default tools include Bash because the container is disposable. Run long briefs with the Bash tool's `run_in_background`; run two at once only when their files do not overlap.
- Since 2026-12-12 ASTRA takes backend work too, because GPT-6.3 Astra costs less than Daybreak Blue. Hand Daybreak the same brief only when ASTRA refuses it on content grounds or fails twice.
- Daybreak Blue has not been a model since 2026-12-20. OpenAI retired the `gpt-daybreak-blue-latest` and `gpt-daybreak-red-latest` aliases on 2026-12-18, and the bare `gpt-daybreak-blue` now answers 400 `model_not_found` too. Daybreak is an access program on an ordinary model, so `-m daybreak` runs `gpt-5.6-sol` (the owner's choice: 6 Sol's output is poor) and the proxy adds `x-codex-cyber-access-program: daybreak_blue` to that model's requests only (ASTRA and Sol 6.1 and later refuse the header with 403). A stale `gpt-daybreak-blue` model id still maps to the same call.
- `gpt-relay` defaults to ASTRA, like `gpt-agent`; pass `-m daybreak` for a Daybreak opinion.
- Every worker runs with a 1M context and compacts at 1M. The plugin's SessionStart hook `context_1m_guard.py` restores `autoCompactWindow` 1,000,000 (top level and per model) in `~/.claude/settings.json` when something lowers it, because Claude Code otherwise lets a server flag drop the auto-compact window to 400K.
- Effort is `high` by default and that is the sweet spot; `xhigh` and `max` are deliberate choices.
- `-m astra2` (ASTRA2, gpt-6.2-astra; run it with `-e xhigh`) is a hill-climber, called only at a dead end that needs an outlandish but working fix, or when one measurable number is all that matters. Give it a numeric goal, the measuring command, the baseline, the files it may change and the invariants, and tell it outright to try unorthodox ideas. Never let it talk to the user; re-measure its result yourself. Its version number is lower than ASTRA's (6.2 against 6.3) on purpose: it keeps its own role.
- Never send screens (markup, layout, styles) to either GPT model. Screens go to Opus 5.5: `Agent(subagent_type: "general-purpose", model: "opus")`.

## Authentication

The proxy needs a ChatGPT access token on every chatgpt.com request. On the web it comes from the environment's **network secret** for host `chatgpt.com`: header `Authorization`, value `Bearer <access_token>`, plus header `chatgpt-account-id` with the account id. The proxy then sends neither header itself. `GPT_ACCESS_TOKEN` and `GPT_ACCOUNT_ID`, or a `~/.codex/auth.json`, also work. chatgpt.com must be allowed by the environment's network policy.

## When it fails

- Logs: `/tmp/gpt-proxy.log` (one line per request) and `/tmp/gpt-proxy.stderr`.
- A Daybreak call logs `->gpt-5.6-sol+daybreak_blue`. A line without `+daybreak_blue` comes from a proxy started before this plugin version: stop it (`pkill -f gpt-proxy.mjs`, once no worker is running) and the next command starts a fresh one. A 200 alone does not show Daybreak was on, because 5.6 Sol answers without the header too.
- `401`: the access token is missing or expired. It lasts ten days; tell the user the network secret needs a fresh token. Do not try to refresh it from here: a refresh rotates the refresh token and logs the user's own Codex out.
- `429 usage_limit_reached`: the ChatGPT quota is spent for every model. Hand the same brief to `Agent(subagent_type: "general-purpose", model: "opus")` with the worker's limits written into it.
- `400 ... model_not_found` or `model is not supported`: the slug was retired. Read the account's catalog with `GET https://chatgpt.com/backend-api/codex/models?client_version=<Codex CLI version>` and move the launchers (and the proxy's `ACCESS_PROGRAMS` for Daybreak) to a listed slug. A Daybreak model is one whose `available_access_programs.cyber` includes `daybreak_blue`.
- `403 Daybreak isn't available for this model` or `403 ... Cyber access program is not authorized`: the Daybreak model in `ACCESS_PROGRAMS` lost the program, or the account lost Daybreak access. Check the catalog as above.
- `400 ... requires a newer version of Codex`: raise `GPT_CODEX_VERSION` (default 0.177.1, the minimum for gpt-6.3-astra) to the current Codex CLI release.
- `fetch failed` or `403`: run `gpt-check`. Node must be 22.21+ or 24.5+ so `NODE_USE_ENV_PROXY=1` sends fetch through the container's egress proxy.
