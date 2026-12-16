---
type: ai-context
name: todo-salt
summary: Salt's open work in the Foundry monorepo. One row per item, each with the gate that proves it.
---

# TODO - Salt

Rows are open work only. A row leaves when its gate holds.

| id | item | gate |
| --- | --- | --- |
| OPS-1 | Deploy api-backend `4c99536` and discord-utils `47e13b2` to prod together. api-backend also carries the Ironclad ingest removal and the CORS fix on the cache JSON routes. discord-utils stops relayed chat from pinging, which the decoded `<at>` makes necessary | A new tagged broadcast in prod stores its own event type, with resolved numbers and no `<int_`, `<str_` or `<switch,` text, and an in-game `@everyone` relays without a ping |
| TSC-1 | ClanSocket clan-wide intake, phase 1 of `designs/TRACKSCAPE_TO_CLANSOCKET.md`: the signed batch route leaves the frenzy slice and sends each frame to its consumer by `event`. A `chat` broadcast feeds the existing parser and handlers, a `chat` message becomes the `chat` publish, and `/ccingest` keeps running beside it on the same dedupe key. The intake keeps the latest `clan_roster` for the rank | One broadcast sent through both TrackScape and ClanSocket stores one event, a ClanSocket member line reaches the Discord relay with its rank, and the frenzy loot and identity tests still pass |
| TSC-2 | Metric names and aliases: one api-backend model for the WOM metric display name and its aliases, with its migration. A launcher action fills it from the RuneLite Chat Commands plugin and the WOM metric names at pinned tags, preview by default. discord-utils adds wom-py, reads the model, and drops `bosses.toml`, `skills.toml`, the clue tier table and `otw.py` `ALL_BOSSES` | `!kc` answers for "vork", "cox cm" and a toa Entry Mode alias, and the action's preview lists the rows it would write |
| TSC-3 | Chat relay as Components V2 (L3) and Discord to game (D2 Tight): the bot edits one container in place, up to 25 lines or 1 minute from the first line, at most one edit every 3 seconds, and a broadcast closes it. Each line is the rank icon emoji, the bold RSN and the text. A relay channel message goes to the game as `[<col=5865f2>Discord</col>] RSN: text` through the OSRSClans broadcast route and is reposted in its own container | 30 lines in one minute make two containers with no edit faster than 3 seconds, and a Discord line reaches the game with the linked primary RSN |
| TSC-4 | Online status message: api-backend keeps the online set from `login_state` frames, and discord-utils posts a new message every 30 minutes with the named members and the hidden count. `presence.py` and `foundry:ws_presence` go | Two logins in one window list one named member and count one hidden member in the next message |
| TSC-5 | Event messages as E1 grouped containers: the broadcast triggers, the matching ClanSocket frame adds the facts, the art is OSRSClans (boss and pet model stills, item images, skill sprites), quest scrolls use the Wiki until the OSRSClans route is live, and the split follows the 40-component and 4000-character caps | Twelve events in one minute make a 9 + 3 split, and a quest event shows its own scroll |
| TSC-6 | Hardcore death Final Stats: five images drawn at 2x game pixels (levels, kill counts, combat achievements, clues, notable items with the collection log rarest first, each item once), from the bench renderer `previews/clan-chat/final_stats_*.py` | A hardcore death posts the death line and the five images, and an item in both rows shows once |
| TSC-7 | Remove TrackScape: `/ccingest`, `ClanChatPayload`, the ingest metrics, `/ccdispatch`, the socket registry, the dispatch service and toggle, the `trackscape` labels, the TrackScape tests and the `api_to_runelite` journey, and their mentions in the contract, `PRIVACY.md`, `CLAUDE.md` and `.claude/INDEX.md` | A grep for `ccingest`, `ccdispatch` and `trackscape` finds only the changelog history and the applied migrations |
| OPS-2 | After OPS-1, run `./run backfill-events prod`, read the counts, then run `./run backfill-events prod --apply` | A second dry run lists only coffer, clan leave and expel rows as left as is, and the reparse step reports `Would update 0 event(s)` |
