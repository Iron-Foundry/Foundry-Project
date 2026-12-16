# TrackScape to ClanSocket

The map for replacing the TrackScape Connector plugin with ClanSocket as the only in-game source. Status: mapped 2026-12-16. Work list rows `TSC-1` to `TSC-7`, one per slice. `TSC-1` (phase 1, the clan-wide intake) is built.

## What TrackScape feeds today

| Part | Where | What it does |
|---|---|---|
| `POST /ccingest` | `api-backend/app/routers/events/ingest.py` | Takes the plugin's clan chat batch. Auth is `verify_clan` (clan key header). Each line is checked for the clan name, then deduplicated (`app/services/dispatcher.py` `is_duplicate`). |
| Broadcast parsing | `app/services/parser`, `app/routers/events/_broadcast_*.py` | A line from the clan itself (`sender == clan_name`) is a broadcast. `parser.classify` picks one of 21 kinds, and a handler writes `events`, `coffer_events` or `membership_events` and publishes to the clan event stream. |
| Chat relay | `ingest.py`, `discord-utils/chat_events/service.py` | A member's line is published as `chat`. discord-utils posts it to the configured Discord channel and answers chat commands. |
| Account linking | `ingest.py:125-150` | After each batch, four SQL updates link `player_name` to `user_accounts` and `users`. |
| Metrics | `app/services/ccingest_metrics.py` | Counts lines by kind, duplicates and foreign clans. |
| Discord to game | `app/routers/ccdispatch.py`, `app/services/cc_dispatch.py`, `app/services/ws_registry.py` | `WS /ccdispatch` holds the plugin sockets. `POST /ccdispatch` pushes a Discord message to them. No caller of `POST /ccdispatch` exists in this repository. |
| Presence | `ccdispatch.py:86`, `discord-utils/chat_events/presence.py` | A socket connect or disconnect publishes `foundry:ws_presence`. discord-utils posts it as a login or logout line. |
| Socket census and metrics | `app/services/ws_registry.py`, `app/services/websocket_metrics.py`, `app/lifespan.py:88-134`, `web-app/src/routes/members/config/services.tsx:1057,1073` | The registry counts the plugin sockets across workers. The metrics job snapshots the socket counts and the ingest totals. The staff services page reads `metrics.ccingest`. |
| Service toggle | `app/routers/config/_helpers.py:33`, `app/service_registry.py:83` | The `cc_dispatch` service is a staff toggle. |
| League flag | `app/db/models/events.py:32,57,80`, `app/services/feed_event.py`, `app/routers/clan/leaderboards.py:146,157`, `app/routers/clan/stats.py:60`, `discord-utils/chat_events/broadcast_text.py:31`, `discord-utils/core/db/models.py:65` | `is_league_world` keeps league rows out of the leaderboards and the stats, and marks the Discord embed. |
| Rank | `ingest.py:119`, `discord-utils/chat_events/clan_embeds.py:15,28,42` | The chat publish carries `rank`, and the clan embeds read it. |
| Tests | `app/tests/test_events.py`, `test_inbound_contracts.py`, `test_ccdispatch.py`, `integration/test_ccdispatch_integration.py`, `test_cc_dispatch_workers.py`, `test_ws_registry_integration.py`, `test_websocket_metrics_integration.py`, `integration/discord_e2e/tests/test_api_to_runelite.py` | They pin the TrackScape seams. Each one moves to its ClanSocket seam or goes with it. |
| Contract and docs | `api-backend/openapi.json`, `web-app/src/api/schema.d.ts`, `CLAUDE.md` router list, `.claude/INDEX.md:34,50` | They name `/ccingest` and `/ccdispatch`. |
| Labels | `frenzy/_constants.py` `_VALID_SOURCES`, `web-app/src/lib/frenzySubmission.ts`, `web-app/src/types/frenzySubmission.ts`, `app/models/clan_chat.py`, `app/docs/description.py`, `app/docs/tags.py`, `PRIVACY.md:53,223`, `designs/RESOURCEGUIDE.md:306` | The name TrackScape, and the frenzy submission source `trackscape`. |

## What ClanSocket feeds today

- `POST /frenzy/clansocket/batches` (`app/routers/frenzy/clansocket.py`) takes signed OSRSClans destination batches. It reads `loot` and `identity` frames only, for frenzy.
- Game lines go out through the OSRSClans broadcast route (`app/services/osrsclans/clan_broadcast.py`).

## What ClanSocket offers (live catalogue, `GET https://osrsclans.cc/api/v1/clansocket/events`, 2026-12-15)

- `chat` (switch `sendClanChat`): `kind` is `MESSAGE` for a member's line and `BROADCAST` for a clan broadcast. It carries `senderRsn` (null for a broadcast), `text` without formatting tags, `world` and `eventTs` (`cscolab/clansocket.project/clansocket.new/clansocket-go-app/contract/event-fields.json:74`).
- Always on, with no switch: `identity`, `login_state`, `clan_roster`, `clan_titles_snapshot` (checked 2026-12-16 09:36). `login_state` feeds the online status message.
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

## Event messages

The clan broadcast is the trigger for each event message. A structured frame fires for each drop and each level, below the clan's broadcast thresholds too, so it only adds fields to a broadcast. The match is the RSN of the broadcast against the frame's `member.rsn`, inside a short window.

Fields come from the ClanSocket field contract (`cscolab/clansocket.project/clansocket.new/clansocket-go-app/contract/event-fields.json`). Each frame also carries `accountHash` and `member` (`api-backend/app/tests/_clansocket_shapes.py:30,48`).

| Discord kind | Broadcast text gives | Structured frame adds |
|---|---|---|
| `loot` | RSN, item, quantity, value | `loot`: `source`, `sourceId`, `sourceLevel`, `kc`, each item's `id`, `qty`, `name` and `price` |
| `loot_key` | RSN, key value | none |
| `clue_item` | RSN, item, value, clue tier | `clue_completed`: `tier`, `total` (the count of that tier) |
| `levelup` | RSN, skill, level | `level_up`: `skill`, `level`, `levelBefore`, `xpBefore`, `xpGained` |
| `xpmilestone` | RSN, skill, experience | none (`xp_gained` is each gain) |
| `achievement` (quest) | RSN, quest | `quest_completed`: `name`, `questsCompletedBefore` |
| `achievement` (diary) | RSN, region, tier | `diary_completed`: `region`, `tier`, `diariesCompletedBefore` |
| `achievement` (combat) | RSN, tier, task | `combat_achievement_completed`: `name`, `tier`, `taskType`, `points`, `bossName`, `pointsBefore` |
| `pet` | RSN, pet | `pet_drop`: `petName`, `petItemId`, `sourceName`, `trigger` |
| `collection_log` | RSN, item, slot count | `collection_log_entry`: `itemName` only, because `itemId`, `category` and `sourceKind` are null today |
| `personal_best` | RSN, activity, time | none |
| `pk` | RSN, victim, value | none |
| `new_member`, `left_clan`, `expelled` | RSN, staff member for an expel | `clan_roster`: `rank`, `joinedAt` |
| `coffer_donation`, `coffer_withdrawal` | RSN, amount | none |
| `hcim_death` | RSN, total level | `death`: `causeName`, `area`. `identity`: `accountType` |
| `league_relic`, `league_rank`, `league_area` | RSN, the relic, rank or area | none |
| `unknown` | the text | none |
| `chat` | none | `chat` `MESSAGE`: `senderRsn`, `text`. `clan_roster` gives the rank icon |
| online status | none | `login_state` with `accountHash` and `member` |

### Event message look

E1 grouped (`previews/clan-chat/events.html`, renderer `events.py`, split `events_group.py`), picked 2026-12-16:

- The events of one minute share one container in the clan gold accent. The bot edits it in place, at most once every 3 seconds.
- Each event is a Section. Its one TextDisplay holds `-# <kind>`, the rank icon, the bold RSN and the line, then `-# <facts>`. Its Thumbnail is the OSRSClans art. An event without art is a TextDisplay alone.
- A Separator sits between two events. The foot is a Separator and a `-#` TextDisplay with the event count, "Leagues world" when it applies, and the starting minute as `<t:{unix}:t>`.
- A layout message holds at most 40 components, counted recursively, and 4000 characters across all TextDisplays (discord.py `discord/ui/view.py:846-898`, `discord/ui/section.py:107,131`, in `discord-server/.venv`).
- A quest event shows the quest's own reward scroll (488 x 320) as a MediaGallery under its TextDisplay, with no Thumbnail.
- OSRSClans decodes the reward scrolls and serves them. The route is not live yet (spec 1.15.8, checked 2026-12-16 10:33). The bench uses the Wiki scrolls as stand-ins until it is.
- The quest event needs the scroll by quest. The ClanSocket `quest_completed` frame carries the quest `id`, which is the better key than the broadcast name. A sub-quest name differs between the broadcast and the Wiki, for example "Recipe for Disaster (Freeing King Awowogei)".
- A personal best shows the boss model still (OSRSClans `/osrs/npcs/{id}.webp`) as its Thumbnail. A raid shows its final boss. The PB broadcast names the activity, so the bot needs an activity to NPC id table.
- The activity table picks the NPC form that reads at thumbnail size: Theatre of Blood is Verzik phase 3 (8374), because phase 1 (8370, 8372) is a thin chained model that shrinks to a sliver. TzKal-Zuk (7706) is near black and has low contrast on the dark container.
- A pet shows the pet model still (OSRSClans `/osrs/npcs/{id}.webp`). `pet_drop` carries `petItemId`, so the bot needs a pet item to follower NPC id table.
- An expel is a plain row: one TextDisplay, no art, no facts.
- A hardcore death adds Final Stats: five lossless WebP images the bot draws, each in its own MediaGallery under the death line. The bench renderer `previews/clan-chat/final_stats_images.py` (with `final_stats_draw.py` and `final_stats_lists.py`) holds the layout, the colours and the fonts to copy. All four images use one stone panel style.
  - Levels: the skill tab layout, 3 columns of stone slots, each with the `Staticons` skill icon, the level in yellow and the xp in orange, then a total level and total xp slot.
  - Kill counts: every boss the KC source tracks, a count of 0 included in grey, 2 columns of rows. The bench shows the 72 wom.py boss metrics and Guardians of the Rift, which uses the `RIFTS_CLOSED` activity icon.
  - The boss list comes from wom.py `Metric` (`wom/enums.py:165-237`, wom-py 3.4.0 in api-backend), not from Foundry's own tables. `discord-utils/chat_events/data/bosses.toml` (65 bosses, read by `chat_events/lookups.py`) and the `ALL_BOSSES` list in `discord-utils/command_infra/otw.py` go. The toml lacks Brutus, Doom of Mokhaiotl, Mad Angel, Sarachnis, Scorpia, Shellbane Gryphon, The Fractured Archive, The Royal Titans and Yama, and keeps a Herbiboar that wom.py does not have. OSRSClans serves no boss list (spec 1.15.8).
  - The wom.py list is a fixed enum (`wom/enums.py:83-90` maps an unknown key to `Metric.Unknown`). A new boss arrives with a wom.py upgrade, the same step as a toml edit today.
  - The `!kc` aliases move to one reusable alias model in the database, keyed by the WOM metric, for bosses, skills and clue tiers alike. The same model holds one display name per metric.
  - The display name is the Wise Old Man name. wom.py carries no names. WOM keeps them in `server/src/utils/shared/metric.utils.ts` (`SkillProps`, `BossProps` and the activity props, for example `'Chambers Of Xeric (CM)'`).
  - The aliases come from the RuneLite Chat Commands plugin, `runelite-client/src/main/java/net/runelite/client/plugins/chatcommands/ChatCommandsPlugin.java`. `longBossName` (line 2186) maps 368 aliases to 159 hiscore names. `longSkillName` (line 2850) maps 41 skill aliases.
  - A launcher action (`scripts/launcher/catalog.py`) refreshes the names and aliases each time wom.py is upgraded. It fetches the RuneLite and WOM files from GitHub at a pinned release tag each and upserts the alias model. It previews the changes by default, and an apply flag writes them.
  - A RuneLite target is a hiscore name, not a WOM key. The job matches it to a WOM name case-insensitively after it removes "The", a team size ("2 players", "Solo"), "(awakened)", "(Echo)" and "Entry Mode", and maps "Challenge Mode", "Hard Mode" and "Expert Mode" to the WOM variant. An Entry Mode alias goes to the normal raid. A target with no WOM metric (agility courses, Brimstone chest, Hallowed Sepulchre floors, Herbiboar) has no row.
  - RuneLite alone decides the aliases. The 26 Foundry-only aliases of `bosses.toml` ("bryo", "krak", "todt", "tsd" and the others) go.
  - discord-utils adds wom-py as a dependency (`uv add wom-py`, the api-backend floor `>=3.4.0`) and reads the metric list from `wom.Metric`. `skills.toml` and the clue tier table in `chat_events/lookups.py` go with `bosses.toml`.
  - api-backend owns the model and its Alembic migration. discord-utils reads the shared table, as it reads `users` today (`discord-utils/core/db/engine.py:39`), and does not create it.
  - The boss icon is a table from the WOM key to the `IconBoss25x25` sprite id. A new boss needs a new row, or an OSRSClans route that serves the icon by WOM key.
  - Each kill count row is the `IconBoss25x25` icon, the name fitted to the row in white, and the count in yellow. The image is 840 px wide.
  - Combat Achievements: one row per tier, Easy to Grandmaster. Each row is the `CaTierSwords` sword (3393-3398), the tier name in orange, the completed and total tasks, and a progress bar (green when the tier is complete). A last slot holds the total tasks and the points. The counts come from the ClanSocket `combat_achievements_snapshot` (`tierCounts`), and the totals and points from `combat_achievements_catalog`, so only a member who runs ClanSocket with the Combat achievements switch has this image.
  - Clues: 3 columns of slots. Each slot is the tier's reward casket, the tier name in orange and the count in yellow, then a total clues slot.
  - Notable items: the 10 most valuable distinct items the intake stored for the account (the `events` loot rows by `coin_value`). Each item shows once, at its highest drop value. Item slots, no values.
  - The same image holds the collection log under the drops: a slot with the `COLLECTIONS_LOGGED` icon (6390) and "Collection log: <obtained> / <total>", then the 10 rarest log items, rarest first. An item's rarity is its best drop chance across all its sources in OSRSClans `/loot-rates?item=<id>&collectionLog=true` (`chancePerRaid` for a raid item, else `chance`), read through api-backend `/reference/loot-rates`. The lowest chance misleads: the Bandos chestplate is 1/16,256 from a minion and 1/381 from General Graardor. An item without a rate ranks last. An item shows once in the whole image, so a log item that is already a notable drop is left out of the log row (`previews/clan-chat/final_stats_items.py` `card_rows`).
  - The log items and the obtained count come from the ClanSocket `collection_log_snapshot` (`items` with `price`, `itemCount`). The total slots come from the collection log broadcast (`log_slots_max`). A member without ClanSocket has the count line from the broadcast only, and no log row.
  - Each image is drawn directly at 2x game pixels, and each sprite and item comes from OSRSClans at `scale=2`. The RuneScape fonts (`web-app/src/assets/fonts/`) land on the pixel grid only at their own sizes: Bold 12 at 16 or 32 px, Quill at 32 px. Any other size blurs. A Discord client that shows an image narrower than its pixel width resamples it, so the display width of a MediaGallery image needs a check in the real client.
- A quest event costs 2 components (TextDisplay and MediaGallery). One message holds 12 quests.
- The cost is 3 components for an event with art, 1 for an event without art, 1 for each Separator, and 3 for the container and its foot. A message holds 9 events with art. The event that passes a cap opens a new message.

## Proposed phases

1. **One clan-wide intake.**
   - The signed batch route moves out of the frenzy slice, and each frame goes to its consumer by `event`: `loot` and `identity` to frenzy, `chat` to the clan chat pipeline.
   - A `chat` `BROADCAST` feeds the existing parser and handlers. A `chat` `MESSAGE` becomes the existing `chat` publish.
   - The destination adds `chat`, and the clan preset turns on `sendClanChat`.
   - `/ccingest` keeps running beside it. Both write the same dedupe key, so a line that comes from both counts once.
   - The intake keeps the latest `clan_roster` ranks in Valkey and gives a member line the rank by name. An `identity` frame whose `worldTypes` holds `SEASONAL` (RuneLite `WorldType.SEASONAL`, sent as the enum name by `IdentityEmitter.java:64` of the ClanSocket plugin) marks its world as a league world for 7 days.
2. **Discord to game and presence.**
   - The bot's own relay channel reader and the OSRSClans broadcast route replace `/ccdispatch` (phase 3).
   - A status message replaces the login and logout lines. Every 30 minutes, the Discord chat channel shows the members who are online with ClanSocket active.
   - api-backend keeps the online set from `login_state` frames. A member stays in the set until the next status message is sent. The send then clears the set.
   - A `login_state` frame names the account unless the member turns on hide presence. The message lists the named members and shows the count of the hidden members.
   - discord-utils reads the set on a recursive 30-minute timer and posts a new message each time. `presence.py` and `foundry:ws_presence` go.
   - Foundry's socket, registry, dispatch service and `cc_dispatch` toggle go.
   - The metrics job counts ClanSocket frames, and the services page reads the new key.
3. **Chat relay as Components V2.**
   - A Components V2 container replaces the ANSI code block of `discord-utils/chat_events/service.py:126-131` (`_chat_message`).
   - The bot edits the open container in place to add each member line.
   - The bot opens a new container message at 25 lines, or 1 minute after the container opened.
   - Each line is the rank icon, the RSN in bold, and the text. The rank icons are the OSRSClans clan rank sprites, sent as application emojis.
   - The look is L3 Accent and foot (`previews/clan-chat/clan-chat.html`), picked 2026-12-16: the clan gold accent bar and a `-#` foot line with the message count and the starting minute.
   - The starting minute is a Discord timestamp, `<t:{unix}:t>`, so each reader sees it in their own zone. The bots already write `<t:...:R>` and `<t:...:f>` (`discord-server/features/ballot_booth/views.py:57,102`).
   - A broadcast closes the open chat container. The next member line opens a new one.
   - The 1 minute counts from the first line of the container.
   - A member's message in the relay channel goes to the game through the OSRSClans broadcast route (`app/services/osrsclans/clan_broadcast.py` `broadcast_line`), not through the OSRSClans chat bridge.
   - The game line is `[<col=5865f2>Discord</col>] RSN: text`. The brackets, the RSN and the text are white with no tag, and "Discord" is Discord blurple. The RSN is the sender's linked primary RSN. The text needs the game's escapes for `<` and `>`.
   - The bot removes the member's message and reposts it in its own container: D2 Tight (`previews/clan-chat/bridge.html`), picked 2026-12-16. Each line is the rank icon, the bold primary RSN and the text, with a Discord to OSRS logo at the top right (a Section Thumbnail), a blurple accent, and a `-#` foot with no separator.
   - The bot sends the pending edits of an open container at most once every 3 seconds. A faster edit rate meets the Discord rate limit. This rule covers the event containers too.
   - Every footer of the relay (the chat container, the event messages, the online status message) uses a Discord timestamp, never a server-formatted time.
4. **Structured events, where they add value.** `loot`, `pet_drop` and `collection_log_entry` can replace text parsing for their kinds. Coffer, PB, PK and leagues stay on the text parser.
5. **Remove TrackScape.** This removes:
   - `/ccingest`, `ClanChatPayload` and the ingest metrics
   - `/ccdispatch`, and `verify_clan` if nothing else uses it
   - the labels, the docs and the `PRIVACY.md` lines
   - the TrackScape tests and the `api_to_runelite` e2e journey
   - the `/ccingest` and `/ccdispatch` paths in the contract, `CLAUDE.md` and `.claude/INDEX.md`

   Stored frenzy rows with the source `trackscape` keep their value. The `api-backend/CHANGELOG.md` history, the applied migrations `0001` and `0025`, and the bench mocks under `previews/frenzy/` stay as they are.

## Open questions

- **Coverage:** TrackScape needs one member with the plugin online. ClanSocket needs members with ClanSocket and the Clan chat switch on. Is the switch in the clan preset?
- **Text form:** ClanSocket `text` has no formatting tags. TrackScape text has tags, which `render_broadcast` resolves. The parser patterns need a check against tag-free broadcast text, with fixtures from real ClanSocket frames.
- **Chat container:** does a chat command answer or the status message close the open container, as a broadcast does?
- **Unlinked sender:** a member with no linked RSN sends a message in the relay channel. Does the bot refuse it, or send it with the Discord name?
- **Broadcast echo:** the plugin shows the broadcast line in the game chat. Does a ClanSocket `chat` frame then send it back, so the bot must drop that echo from the game chat container?
- **Chat container limits:** the 25 chat lines go in one TextDisplay, so the component cap does not apply. The 4000-character cap does. A line is about 36 characters of emoji markup, the RSN and the text. 25 lines stay under the cap only if a game chat line is at most about 100 characters. The game's chat length limit needs a check, and the bot opens a new message early when the next line passes 4000.
- **OSRSClans art:** the event messages wait on OSRSClans for the quest reward scrolls. The leagues icon has a sprite stand-in on the bench. Skill icons are the OSRSClans 50 x 50 skill sprites (4236-4258).
- **Final Stats source:** do the skill levels and kill counts come from Wise Old Man, which Foundry reads today, or from the ClanSocket `stats` snapshot? The snapshot needs the skills snapshot switch, and only a member who runs ClanSocket sends it.
- **Model still tables:** does OSRSClans serve the activity to boss NPC table and the pet item to follower NPC table, or does Foundry keep them?
- **Hidden count:** each frame carries `accountHash`, so the count is the set of hidden hashes. Does a hidden member's frame keep `accountHash`?
- **`POST /ccdispatch`:** what calls it today? No caller exists in this repository.
- **Dedupe:** does the destination's `dedupe_chat` also drop the copies that several members send of one broadcast? If yes, Foundry's own dedupe covers only the overlap with `/ccingest`.
- **Discord relay:** does Foundry keep its own Discord relay of game chat (discord-utils), or does an OSRSClans Discord-format destination replace it?
