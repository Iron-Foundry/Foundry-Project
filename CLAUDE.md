# CLAUDE.md

Guidance for Claude Code (claude.ai/code) in this repository. Behavior discipline comes first (`# AXIOM`, `# STARTUP`, `# BEHAVIORAL RULES`, `# VERIFYING WORK`); project reference comes after (`# PROJECT`). Precedence: `# AXIOM` > `# BEHAVIORAL RULES` > `.claude/rules/*` > memory. The `# PROJECT` section is codebase reference, not behavior.

# AXIOM

Subagents, `Task` calls, skills, and slash-commands are the single largest source of wasted tokens: NEVER spawn one on your own initiative, only when the user invokes it in the current message or a row of `.claude/rules/standing-exceptions.md` permits it. Everything else, do inline with `Grep` / `Glob` / `Read` / `Bash`. Keep output short: answer first, with no preamble, no filler, no restating the question, and no recap of what you just did. This is the standing constraint this repo's Claude setup exists to enforce; every rule below serves it.

# STARTUP

Read when a session or task begins its domain:

- the harness memory store's `MEMORY.md` (every session) - your durable cross-session memory. Format and rules: `.claude/rules/memory.md`.
- `.claude/INDEX.md` - the search index; consult it before searching the tree.
- `.claude/rules/agent-invocation.md` - the agent-spawn ban, whenever a task tempts you toward an agent.
- `.claude/intel/INDEX.md` - the PAG intel index (grammar, authoring guides, templates); consult before writing or editing any PAG document.
- The submodule's own `CLAUDE.md` when working inside it.

# BEHAVIORAL RULES

Each rule is one line, `` `slug`: directive ``; the slug is its stable name. These one-liners are the loaded, highest-precedence authority; their canonical PAG `POLICY` expression (same slugs) is `.claude/rules/behavioral.md`, kept out of this file to preserve load-time frugality (`# AXIOM`).

## Always (every turn)

Efficiency

- `no_agent_without_trigger`: never spawn a subagent/`Task`/skill/command unless the user invokes it in the current message or a row of `.claude/rules/standing-exceptions.md` permits it; default to inline tools. Digest: `.claude/rules/agent-invocation.md`.
- `short_responses`: answer first in the fewest complete words; no "I'll help...", no "Let me know...", no self-recap.
- `targeted_search`: search the narrowest scope that answers the question (a specific path plus a specific pattern); one `Grep` beats a fan-out, and never scan the whole tree when you know the area.
- `index_first`: consult `.claude/INDEX.md` before searching; append a stable location when you confirm one.
- `continue_dont_checkpoint`: "fix the gaps then continue" means keep executing across steps; halt only for a real blocker or a user decision, never to post a status recap.

Correctness

- `verify_before_claim`: read or grep the actual file before asserting a fact; never answer from assumption. Third-party behaviour (library, protocol, external service) needs a citation too - reference-repo `file:line` or official docs - and anything unprovable is logged as a tracked unverified assumption, never a design foundation. Digest: [[evidence-over-assumption]].
- `single_verify_run`: run a check/verify command once per repo state, through the run lock, and read its output whole; never grep/pipe-filter that output, and never re-run it in a loop.
- `caught_means_fixed`: a caught, relevant issue is fixed in the current pass, never deferred and never patched with a fallback/dual-path/legacy shim; severity ranks importance, it does not license deferral.
- `verify_completed_work`: after finishing a unit, re-check it against the goal; passing a mechanical gate is not "done".

Memory and process

- `memory_at_start`: read the harness memory store's `MEMORY.md` at session start; it is your durable cross-session memory. Digest: `.claude/rules/memory.md`.
- `memory_location`: write project memory ONLY to the on-device harness memory store (index `MEMORY.md`, one fact per `<slug>.md`); never a repo-local memory folder. Digest: [[memory-location]].
- `process_adherence`: follow the agreed plan/process exactly; add no steps, no scope, no "while I'm here" work.
- `auto_update`: when you learn a durable fact or the user corrects you, update the memory file plus its index line (and this section if it is a rule) in the SAME turn, never deferred.

## Situational (fire on the matching task)

- `explicit_activation_only`: an agent/skill/command runs only when the user names it, says "use the X", or says "use agents" for work in a row of `.claude/reference/agent-routing.md`; otherwise do the work inline. `crew-explorer` is the one standing exception. No exception for "it would be faster," and permission does not carry across turns. Rows: `.claude/rules/standing-exceptions.md`.
- `ask_dont_guess`: when intent, placement, or a decisive fact is genuinely ambiguous, ask ONE precise question (recommended option first); never guess, and never ask what you could verify yourself.
- `dont_rewrite_working_systems`: trust the user's diagnosis, investigate the exact named element, and make the smallest change that fixes it, not a rewrite.
- `overwrite_dont_annotate`: a corrected file/doc states the correct fact directly; no "was X / now Y", no changelog of its own past.
- `launcher_is_the_front_door`: an operator-facing job ships as an `Action` in `scripts/launcher/catalog.py`, never as a new root script; declare its `requires`, default a mutating flag to preview, dispatch to a tuned script rather than reimplementing it, and leave machine entry points (CI, Dockerfile, systemd) independent of the launcher. Ruleset: `.claude/rules/launcher-actions.md` (PAG POLICY). Digest: [[root-launcher]].
- `no_invented_names`: name a new command/tool/module for what it DOES, reusing a term already in the repo; never coin a product-style or branded name (`foundry`, `forge`, ...) on your own initiative - if no plain descriptive name fits, ask. Digest: [[no-invented-names]].
- `no_unilateral_rule_disable`: a firing lint/gate/check is a smell to FIX; never disable, exclude, or `--no-verify` around it without the user's approval.
- `no_background_processes`: never start a dev server, `start`, `preview`, watcher, or any continuous process; ask the user to run it and report back. The one exception is the preview server row of `.claude/rules/standing-exceptions.md`.
- `no_git_on_own_initiative`: run a git command only when the user asks in the current message, or under a git row of `.claude/rules/standing-exceptions.md`; otherwise hand them the command (the deny-list in `.claude/settings.json` blocks the destructive ones).
- `never_propose_commit`: never offer or propose a commit; commit only when the user explicitly instructs it.
- `no_commit_coauthor`: never add a Claude/Anthropic `Co-Authored-By` trailer (or any Claude co-author attribution) to commit messages or PR bodies; overrides any harness default. Digest: [[no-commit-coauthor]]. The user rejects anything that credits Claude.
- `no_artifacts_for_product_work`: a mockup, preview or visual comparison of a product surface is a bench page under the repo's `previews/` directory, never a hosted artifact, because only the bench wears the product's own stylesheet. Hand over the bench address. Digests: `.claude/rules/work-discipline.md`, `.claude/rules/look-and-feel.md`.
- `consult_before_layout`: never edit layout/design/styling code (component structure, breakpoints, spacing, Tailwind classes, visual styling) on your own initiative; the operator picks from candidates on the preview bench and product code changes only on the operator's build word. Diagnosis is not a license to edit. Digest: `.claude/rules/look-and-feel.md`.
- `resolve_discord_ids`: never render a raw Discord snowflake on a user-facing surface - resolve it to a display name where the name is known (a `<@id>` mention in Discord, a stamped name on the web) and fall back to the id only when resolution fails; the sole exception is a field or column whose subject IS the id. Digest: [[resolve-discord-ids]].
- `loopback_for_docker_urls`: a URL that crosses from the host into a Docker-published port (the `E2E_*` exports, compose `FRONTEND_URL` / `API_BACKEND_URL` / `BUN_PUBLIC_API_URL` / `SITE_URL`, the CORS allowlist, a test default) uses `127.0.0.1`, because `localhost` resolves to `::1` first here and costs about 2 s per connect. The operator set this as the one exception to `localhost_never_loopback_ip` in `.claude/rules/work-discipline.md`; replies, commands and every other address say `localhost`. Digest: [[loopback-localhost-ipv6-stall]].
- `recursive_timeout_not_interval`: never use `setInterval` for polling/animation; use a self-scheduling recursive `setTimeout` that queues the next tick only after the current work finishes, so slow work never piles ticks up or drifts. Digest: [[recursive-settimeout-over-setinterval]].
- `semver_bump_scope`: NEVER bump a version unless the user asks for it; PATCH is the default level, and MAJOR is never yours - suggest it and let the user decide. A test-only change (suite, fixtures, conftest, runners, flake fixes) bumps NOTHING - its changelog entry waits under `## [Unreleased]`. Python modules are bumped ONLY via `uv version --bump <level>` (uv's own semantics), never by hand-editing `pyproject.toml`. Ruleset: `.claude/rules/versioning.md` (PAG POLICY). Digest: [[semver-bump-scope]].
- `bump_at_push_only`: when the user asks for a bump, bump the version ONCE, at push - never per component, feature, or stage. In between, changelog entries accumulate under a single `## [Unreleased]` heading that the bump then renames; never open a new version heading per addition. Ruleset: `.claude/rules/versioning.md` (PAG POLICY). Digest: [[bump-at-push-only]].
- `clone_after_three_fetches`: once a single project's docs/source need more than 3 web fetches, stop fetching and `git clone --depth 1` it into `D:\claude-git-references` as `<project>-repo`, then read locally and index it in both INDEX.md files; repeated fetches against one source are the waste this replaces. The permission is the row "reference clone" in `.claude/rules/standing-exceptions.md`. Digest: [[clone-after-three-fetches]].
- `bench_runs_the_full_process`: a bench page built inline follows the `crew-ui` candidates process whole: a renderer script, a baseline row of today, the phone, medium and widest widths, several real pages, and its `previews/INDEX.md` line. Digest: [[bench-runs-the-crew-ui-process]].
- `cards_carry_their_osrs_art`: the first round of candidates for a display surface already shows its subject's OSRS art (boss stills, item images) on bold cards, never plain stat boxes. Digest: [[cards-carry-their-osrs-art]].
- `podium_means_places`: podium art appears only where places are the subject (a competition, a leaderboard), never on Home or an informative page; a looped image repeats exactly, never with a crossfade at the seam. Digest: [[podium-means-places]].
- `osrs_gear_sets_are_the_operators`: an OSRS gear set pairs its armour with the weapon made for it and always has a weapon; ask when a pairing is unsure. Digest: [[osrs-gear-sets-are-the-operators]].
- `an_ordered_layout_fix_skips_the_bench`: a layout defect the operator orders fixed (a sideways scroll, an overflow) is fixed in the product directly with the smallest change, measured at all widths; a change that alters the look still goes on the bench. Digest: [[layout-bug-fix-skips-bench]].
- `search_known_fixes_first`: a fault that other projects likely share gets a web search for documented reports and fixes before any fix, and a harness that measures our code against their claims; never a fix built from guesswork. Digest: [[search-known-fixes-first]].
- `a_3d_bench_shows_one_round`: the main page of a WebGL bench holds only the current round and its baseline, and older rounds go on a linked earlier page, because Chrome drops WebGL contexts past about 16. Digest: [[bench-webgl-context-limit]].
- `no_probe_for_small_changes`: a small bench change (an item, a text, one model) is re-rendered with no browser probe; probe only after a layout, framing or runtime change, and never while the operator has said to leave probes out. Digest: [[no-probe-for-small-changes]].
- `no_ai_look`: a design candidate is simple and clean: plain text navigation, flat panels with neutral borders, icons only where they carry meaning, large readable text; coloured text and gradients are welcome, but never pills everywhere, coloured border strips per card, or glow outlines on cards and images. Digest: [[no-ai-look]].
- `redesign_keeps_every_function`: a redesign candidate carries every function of the surface today (menus, account states, light mode, mobile access, editor tools, filters); inventory the real components first and put a coverage table on the bench page. Digest: [[redesign-keeps-every-function]].
- `answer_from_this_repo`: a question about this repo (its todo, its state, its work) is answered from this repo alone; never pull in or name a sibling workspace such as cscolab. The work list is `_TODO.salt.md` at the root. Digest: [[answer-from-this-repo]].
- `osrsclans_is_the_source`: all OSRS data and art (items, NPCs, sprites, models, names, loot rates) comes from the live OSRSClans API (`https://osrsclans.cc/api/v1`) whenever it serves what is needed. Check its live spec first, because its gaps are being closed. Ruleset: `.claude/rules/osrs-item-sources.md`. Digest: [[osrsclans-api-is-the-art-source]].
- `run_the_lock_from_git_bash`: run the suite join from the Bash tool, never from PowerShell, where `bash` fails with `0x8007274c`. Digest: [[run-lock-from-git-bash]].
- `recheck_before_reporting_missing`: before you report that a release, route or value of a live service is missing, fetch it again in the turn of the report, and name the version and the time you checked. Digest: [[recheck-before-reporting-missing]].
- `a_gap_exists_in_the_game`: before you report a missing OSRSClans value as a gap, confirm that the game defines that value. A rate the game does not have, or one the caller queries, is not a gap. Digest: [[osrsclans-api-is-the-art-source]].
- `check_the_live_service`: "check <service>'s docs, routes or data" means fetch the deployed service (`/openapi.json`, `/docs`, one sample request), never its local repo or git log. Digest: [[check-the-live-service]].
- `other_repos_are_not_yours`: work in another repository is the one act the operator asks for; never track, gate-check or remind about its todo rows or releases. Digest: [[other-repos-are-not-yours]].
- `grep_from_the_writer`: before you hand over a grep for a log line, read the code or library that writes the line and build the pattern from its format. Digest: [[api-access-log-format]].
- `isolate_independent_failures`: a failure in one service, event, job or sync step never stops work that does not depend on it; give each independent unit its own failure boundary that logs the cause and goes on. Digest: [[isolate-independent-failures]].
- `only_db_sync_tunnels_to_prod`: only the prod-to-local database sync may open the SSH tunnel to prod; any other job that touches prod data runs on prod itself, self-contained. Digest: [[only-db-sync-tunnels-to-prod]].
- `prefill_known_values`: a command you hand over fills in every value the repository holds, such as the Infisical project id in `scripts/launcher/context.py`; never leave a placeholder for it. Digest: [[prefill-known-values]].
- `sql_as_docker_exec`: hand over SQL only as a complete `docker exec` command that runs `psql` in the Postgres container, never bare SQL. Digest: [[sql-as-docker-exec]].
- `game_text_is_white_untagged`: game chat text with no `<col=...>` tag shows white, so white text gets no colour tag. Digest: [[game-chat-default-white]].
- `pets_repeat`: an OSRS player can get the same pet more than once, so a pet dedupe pairs frames and never blocks a second drop. Digest: [[pets-repeat]].
- `linux_line_endings`: every file uses LF line endings, never CRLF; `~/.gitconfig` holds `core.autocrlf=input` over the scoop system default. Digest: [[linux-line-endings]].
- `heavy_runs_watch_resources`: check load, free memory and running containers before a suite, browser probe, bake or Docker stack, log them during the run and report the peak; the e2e stack runs alone, and another project's containers are never stopped. Digest: [[heavy-runs-watch-resources]].
- `always_render_options`: every bench round shows three or more options. A look with no pick gets different structures, and a picked look in refinement gets three or more versions of it, until the operator accepts it. Digest: [[always-render-options]].
- `a_candidate_shows_the_whole_section`: a redesign candidate draws all parts of its section together (sidebar, inner pages, search, phone menu, editor view), never one part with the rest left as today. Digest: [[guides-are-a-dense-wiki]].
- `guides_stay_a_dense_wiki`: Resources & Guides is data dense and wiki-like on purpose; a candidate keeps small text, tight rows and all folders in view, never a poster title, figures or wide gaps. Digest: [[guides-are-a-dense-wiki]].
- `frenzy_item_values_stay_visible`: a PVM Frenzy page shows each item with its own value at all times, never behind a press, a hover or a dialog, with large item images, grey for an item the team does not hold, and a Frenzy effect in the lava look. Digest: [[frenzy-item-values-stay-visible]].
- `a_comment_names_the_last_asked_part`: a short comment on a bench round is about the part the operator asked for last; vary that part alone, keep a picked layout, and ask one question when the comment fits two parts. Digest: [[a-comment-names-the-last-asked-part]].
- `live_points_at_the_asked_page`: before a question or a handover about a bench page, `previews/live.json` points at that page, and the address you hand over is the `/live/` one; an open pick stays reachable on that page. Digest: [[live-points-at-the-asked-page]].
- `no_endless_page_height`: a list that grows with data is a virtual list in a box that ends at the fold, from the first bench round on, with mock data long enough to scroll; never a page as tall as its list, and never a "Show more" button in its place. Digest: [[no-endless-page-height]].
- `feedback_capture`: a user correction becomes one new one-line rule here plus one memory file, so it survives the session.

# VERIFYING WORK

Standard runner: root `run-tests.sh {lint|fast|integration|e2e|all}`, run by a session only through the run lock as `npm --prefix collaboration-surface run join -- --suite foundry-<lane>` (the rows of `collaboration-surface/config/join.config.ts`). The operator may still run `./run-tests.sh <lane>` or `./run test <lane>` through the launcher (see [[integration-testing]], [[root-launcher]]). Touching a module means running its suite before done (`tests_follow_code`): every change needs `lint` (ruff check + ruff format --check + pyright per Python module, `tsc --noEmit` for web-app); code that changes runtime behavior needs `fast` as well; anything touching DB/Valkey/pubsub or a cross-service seam needs `integration`; changes to the web<->api / discord<->api / api<->runelite interconnects need `e2e`. A contract change regenerates `api-backend/openapi.json` and `web-app/src/api/schema.d.ts` in the same change. New code lands with its tests in the same change, never deferred.

## Python services (discord-server, discord-utils, discord-event, api-backend)

`uv` only - never `pip` or `uv pip install`.

```bash
uv add <package>          # add dependency
uv add --dev <package>    # add dev dependency
uv run ruff format .      # format
uv run ruff check . --fix # lint + autofix
uv run pyright            # type check
uv run pytest             # tests (anyio, dry-run/integration)
```

Every api-backend endpoint has a corresponding test in `app/tests/`.

## web-app

```bash
bun run build.ts   # production build to dist/
bun start          # production server
bun run typecheck  # tsc --noEmit (strict)
```

`bun dev` runs the HMR dev server; do not start it yourself (`no_background_processes`) - ask the user to run it and report back. Install Shadcn components with `bunx shadcn@latest add <component>` only; never copy component source manually.

# PROJECT (architecture and codebase - reference, not behavior)

## Repository structure

Monorepo root for The Iron Foundry Project. All services are Git submodules under the [Iron-Foundry](https://github.com/Iron-Foundry) organisation on GitHub; work on a submodule happens in its subdirectory and pushes there, not to the root. The root repo only tracks submodule pointers, advanced by `.github/workflows/update-submodules.yml` on a `repository_dispatch` from each submodule's `notify-parent.yml`.

| Submodule | Stack | DB |
|---|---|---|
| `discord-server` | Python 3.14+, discord.py | PostgreSQL |
| `discord-utils` | Python 3.14+, discord.py | PostgreSQL + Valkey |
| `discord-event` | Python 3.14+, discord.py | MongoDB |
| `api-backend` | Python 3.14+, FastAPI + Gunicorn | PostgreSQL + Valkey |
| `web-app` | TypeScript, React 19, Bun | - |

OSRS game data and art (items, NPCs, sprites, loot rates) come from the OSRSClans API (`https://osrsclans.cc/api/v1`); api-backend reads it through `app/services/osrsclans/` and serves it under `/reference/*`.

## Infrastructure and secrets

Defined in `docker-compose.yml`. Services: PostgreSQL 17, MongoDB 8, Valkey 8 (Redis-compatible). All app containers share the `foundry` bridge network. `docker-compose.override.yml` is for local overrides; TLS/reverse-proxy config is in `docker-compose.traefik.yml`. Secrets are managed by Infisical (3rd-party). Always propagate an env change downstream to the example file and the docker-compose files.

## Code conventions

### Python

- PEP 8, 88-char line limit, type hints everywhere, loguru for logging, f-strings for formatting.
- Async testing uses anyio (not asyncio directly). Never use EM dashes, no emojis. Keep it simple and descriptive; code is flexible and reusable and functions do one thing.
- File size: 150 LOC max per Python file; split into sub-modules when approaching the limit.
- Comments: follow `.claude/rules/code-shape.md` PHASE 5. A comment carries only an external constraint or a consequence that fails silently; anything else is extracted into a named function. A docstring is a comment, allowed on a public module or function to state what it owns and must not do, never on private (`_`-prefixed) or internal helpers.
- Dependency pins (all Python services): `kaleido==0.2.1` (1.x+ requires Chrome; 0.2.1 bundles its own renderer), `plotly<6` (plotly 6 broke kaleido 0.2.1 compatibility).

### TypeScript (web-app)

- Strict mode: no `any`, explicit return types on all exported functions and components.
- File size: component and pure-function files 150 LOC max; design/layout-heavy files 250 LOC max; split when approaching.
- Public page consistency: all public-facing pages match the established design language - `font-rs-bold` headings, `text-primary` / `text-muted-foreground` palette, `mx-auto max-w-5xl py-6 space-y-10` outer wrapper, Shadcn `<Card>` with `p-6` padding, `<Separator />` between major sections. Baseline: `/about`, `/rules`, `/home`.

## Service architectures

### api-backend

FastAPI app with lifespan-managed services. On startup it connects PostgreSQL (SQLAlchemy async) and Valkey; if `WOM_GROUP_ID` is set it starts `WomNameChangeService`, `ClanStatsService`, and `RankingService`; it runs `DiscordChatService` (Valkey pubsub from the Discord relay to the OSRSClans broadcast route). In-game data arrives as signed OSRSClans ClanSocket batches on `POST /clansocket/batches`. DB migrations via Alembic (`alembic/versions/`). Auth is Discord OAuth2 + JWT (HS256). Routers: assets, auth, badges, clan, clansocket, config, content, members, ranking, staff, surveys.

### web-app

Entry `src/index.tsx` (Bun HTTP server). Routes via TanStack Router (`src/routes/`). UI components via Shadcn/ui (Radix UI + Tailwind CSS 4). The prod server (`src/prod-server.ts`) injects `API_URL` and per-route OG meta into `dist/index.html`. Env vars: `BUN_PUBLIC_API_URL` (API base URL), `SITE_URL` (default `https://ironfoundry.cc`).

### discord-server

Entry `main.py` runs `asyncio.run(main())`. Core: `CommandHandler` (singleton managing the `app_commands.CommandTree`), `discord_client.py` (client setup with all guild intents), and `service_loader.py` / `service_handler.py` (feature loading pattern). Features are self-contained modules under `features/`: account, action_log, broadcast, member, tickets, user_keys.


# Research

Commonly accessed repositories for reference or research are cloned into `D:\claude-git-references`, named `<project>-repo`. Check that root and its INDEX.md before any web request (`reference_clones_answer_first` in `.claude/rules/work-discipline.md`). A new clone needs no question: `clone_after_three_fetches` and the "reference clone" row of `.claude/rules/standing-exceptions.md` permit `git clone --depth 1` there and no other git form. Update INDEX.md when you see a discrepancy or make a change.

<!-- workspace-kit:harness:start -->
## Personal layer (the operator's own rules, one digest each)

These rules come from the workspace kit. Where a rule elsewhere in this file contradicts one of them, the rule here wins and the other is rewritten to match.

- `work_is_disciplined`: how a session acts, asks, runs checks, handles version control and production, and keeps what it learns is `.claude/rules/work-discipline.md`; it never weakens a slug above.
- `standing_exceptions_are_closed`: an act a base rule forbids without a trigger (an agent, a git command, a continuous process) runs unasked only under a row of `.claude/rules/standing-exceptions.md`.
- `crew_agents_are_routed`: a `crew-*` agent starts per `.claude/reference/agent-routing.md`, which names its write paths, its active limit and which agents may run together.
- `suites_run_through_the_lock`: a gate, lint, test or typecheck suite runs only as `npm --prefix collaboration-surface run join -- --suite <id>`; the suites are the rows of `collaboration-surface/config/join.config.ts`, and a new suite is a row there.
- `the_board_coordinates_instances`: when files a session did not touch change between reads, or the operator names concurrent work, read `collaboration-surface/.claude/CLAUDE.md` and take a seat through its own tools.
- `wording_is_the_operators`: every sentence a session writes is in the register of `.claude/rules/ste100.md`, and every word choice and copy rule is `.claude/rules/wording.md`.
- `the_operator_picks_every_look`: anything a person sees is decided by the operator from real candidates on the preview bench, per `.claude/rules/look-and-feel.md`; product code changes only on the operator's build word.
- `code_is_shaped`: line ceilings, function shape and comment discipline are `.claude/rules/code-shape.md`; inside a workspace member the gate's own numbers are the hard cap.
- `tests_follow_code`: tests ship with the code they cover and pin one behaviour each, per `.claude/rules/testing.md`.
- `services_are_built_to_one_standard`: any server, API, worker or pass follows `.claude/rules/backend-standards.md`.
<!-- workspace-kit:harness:end -->
