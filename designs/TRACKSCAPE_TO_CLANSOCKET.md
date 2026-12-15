# TrackScape to ClanSocket

The map for replacing the TrackScape Connector plugin with ClanSocket as the only in-game source. Status: mapped 2026-12-15, no code changed.

## What TrackScape feeds today

| Part | Where | What it does |
|---|---|---|
| `POST /ccingest` | `api-backend/app/routers/events/ingest.py` | Takes the plugin's clan chat batch. Auth is `verify_clan` (clan key header). Each line is checked for the clan name, then deduplicated (`app/services/dispatcher.py` `is_duplicate`). |
| Broadcast parsing | `app/services/parser`, `app/routers/events/_broadcast_*.py` | A line from the clan itself (`sender == clan_name`) is a broadcast. `parser.classify` picks one of 21 kinds, and a handler writes `events`, `coffer_events` or `membership_events` and publishes to the clan event stream. |
| Chat relay | `ingest.py`, `discord-utils/chat_events/service.py` | A member's line is published as `chat`. discord-utils posts it to the configured Discord channel and answers chat commands. |
| Account linking | `ingest.py:125-150` | After each batch, four SQL updates link `player_name` to `user_accounts` and `users`. |
| Metrics | `app/services/ccingest_metrics.py` | Counts lines by kind, duplicates and foreign clans. |
| Discord to game | `app/routers/ccdispatch.py`, `app/services/cc_dispatch.py`, `app/services/ws_registry.py` | `WS /ccdispatch` holds the plugin sockets. `POST /ccdispatch` pushes a Discord message to them. No caller of `POST /ccdispatch` exists in this repository. |
| Labels | `frenzy/_constants.py` `_VALID_SOURCES`, `web-app/src/lib/frenzySubmission.ts`, `web-app/src/types/frenzySubmission.ts`, `app/models/clan_chat.py`, `app/docs/description.py`, `app/docs/tags.py`, `PRIVACY.md:53,223`, `designs/RESOURCEGUIDE.md:306` | The name TrackScape, and the frenzy submission source `trackscape`. |

## What ClanSocket feeds today

- `POST /frenzy/clansocket/batches` (`app/routers/frenzy/clansocket.py`) takes signed OSRSClans destination batches. It reads `loot` and `identity` frames only, for frenzy.
- Game lines go out through the OSRSClans broadcast route (`app/services/osrsclans/clan_broadcast.py`).

## What ClanSocket offers (live catalogue, `GET https://osrsclans.cc/api/v1/clansocket/events`, 2026-12-15)

- `chat` (switch `sendClanChat`): `kind` is `MESSAGE` for a member's line and `BROADCAST` for a clan broadcast. It carries `senderRsn` (null for a broadcast), `text` without formatting tags, `world` and `eventTs` (`cscolab/clansocket.project/clansocket.new/clansocket-go-app/contract/event-fields.json:74`).
- Structured events: `loot`, `pet_drop`, `level_up`, `quest_completed`, `diary_completed`, `clue_completed`, `collection_log_entry`, `combat_achievement_completed`, `death`, `clan_roster`, and more.
- A destination's settings hold `dedupe_chat`, true by default (`osrsclans/models/destination_settings.py`).
- The OSRSClans chat bridge sends the messages of one Discord channel to the game chat (`osrsclans/models/chat_bridge_in.py`).

## Broadcast kinds against ClanSocket

| TrackScape kind | Structured ClanSocket event | From the `chat` broadcast text |
|---|---|---|
| LOOT | `loot` | yes |
| LOOT_KEY | none named | yes |
| CLUE_ITEM | `clue_completed` | yes |
| LEVEL_UP | `level_up` | yes |
| XP_MILESTONE | none (`xp_gained` is raw) | yes |
| COLLECTION_LOG | `collection_log_entry` | yes |
| PERSONAL_BEST | none | yes |
| QUEST, DIARY, COMBAT_ACHIEVEMENT | `quest_completed`, `diary_completed`, `combat_achievement_completed` | yes |
| PET | `pet_drop` | yes |
| NEW_MEMBER, LEFT_CLAN, EXPELLED | `clan_roster` (a diff of two lists) | yes |
| COFFER_DONATION, COFFER_WITHDRAWAL | none | yes |
| HCIM_DEATH | `death` (no account type named) | yes |
| PK | none | yes |
| LEAGUE_RELIC, LEAGUE_RANK, LEAGUE_AREA | none | yes |

All kinds stay covered if the broadcast text feeds the existing parser. The structured events add item ids and prices, but they do not cover all kinds.

## Proposed phases

1. **One clan-wide intake.**
   - The signed batch route moves out of the frenzy slice, and each frame goes to its consumer by `event`: `loot` and `identity` to frenzy, `chat` to the clan chat pipeline.
   - A `chat` `BROADCAST` feeds the existing parser and handlers. A `chat` `MESSAGE` becomes the existing `chat` publish.
   - The destination adds `chat`, and the clan preset turns on `sendClanChat`.
   - `/ccingest` keeps running beside it. Both write the same dedupe key, so a line that comes from both counts once.
2. **Discord to game.** The OSRSClans chat bridge replaces `/ccdispatch`, and the bridge is set up on OSRSClans. Foundry's socket, registry and dispatch service go.
3. **Structured events, where they add value.** `loot`, `pet_drop` and `collection_log_entry` can replace text parsing for their kinds. Coffer, PB, PK and leagues stay on the text parser.
4. **Remove TrackScape.** This removes:
   - `/ccingest`, `ClanChatPayload` and the ingest metrics
   - `/ccdispatch`, and `verify_clan` if nothing else uses it
   - the labels, the docs and the `PRIVACY.md` lines

   Stored frenzy rows with the source `trackscape` keep their value.

## Open questions

- **Coverage:** TrackScape needs one member with the plugin online. ClanSocket needs members with ClanSocket and the Clan chat switch on. Is the switch in the clan preset?
- **Text form:** ClanSocket `text` has no formatting tags. TrackScape text has tags, which `render_broadcast` resolves. The parser patterns need a check against tag-free broadcast text, with fixtures from real ClanSocket frames.
- **Rank:** a `chat` frame carries no rank. The relay reads `rank`. Is it needed? If yes, `clan_roster` has it.
- **League worlds:** TrackScape sends `is_league_world`, and ClanSocket sends only the world number.
- **`POST /ccdispatch`:** what calls it today? No caller exists in this repository.
- **Dedupe:** does the destination's `dedupe_chat` also drop the copies that several members send of one broadcast? If yes, Foundry's own dedupe covers only the overlap with `/ccingest`.
- **Discord relay:** does Foundry keep its own Discord relay of game chat (discord-utils), or does an OSRSClans Discord-format destination replace it?
