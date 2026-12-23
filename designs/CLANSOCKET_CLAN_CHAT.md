# ClanSocket clan chat

ClanSocket is the only in-game source of the clan feed. This document holds the frame contract and the picked looks of the Discord messages. The code map is the "ClanSocket clan chat -> Discord" line of `.claude/INDEX.md`.

## What ClanSocket offers (live catalogue, `GET https://osrsclans.cc/api/v1/clansocket/events`, 2026-12-15)

- `chat` (switch `sendClanChat`): `kind` is `MESSAGE` for a member's line and `BROADCAST` for a clan broadcast. It carries `senderRsn` (null for a broadcast), `text` without formatting tags, `world` and `eventTs` (`cscolab/clansocket.project/clansocket.new/clansocket-go-app/contract/event-fields.json:74`).
- Always on, with no switch: `identity`, `login_state`, `clan_roster`, `clan_titles_snapshot` (checked 2026-12-16 09:36). `login_state` feeds the online status message.
- Structured events: `loot`, `pet_drop`, `level_up`, `quest_completed`, `diary_completed`, `clue_completed`, `collection_log_entry`, `combat_achievement_completed`, `death`, `clan_roster`, and more.
- A destination's settings hold `dedupe_chat`, true by default (`osrsclans/models/destination_settings.py`).
- The OSRSClans chat bridge sends the messages of one Discord channel to the game chat (`osrsclans/models/chat_bridge_in.py`).

## Broadcast kinds against ClanSocket

| Broadcast kind | Structured ClanSocket event | From the `chat` broadcast text |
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
  - The boss list comes from wom.py `Metric` (`wom/enums.py:165-237`, wom-py 3.4.0 in api-backend), not from Foundry's own tables. OSRSClans serves no boss list (spec 1.15.8).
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

## Chat relay look

L3 Accent and foot (`previews/clan-chat/clan-chat.html`), picked 2026-12-16:

- One Components V2 container in the clan gold accent holds the member lines. Each line is the rank icon, the bold RSN and the text. The rank icons are OSRSClans sprites, sent as application emojis.
- The `-#` foot holds the message count and the starting minute as `<t:{unix}:t>`, so each reader sees it in their own zone.
- A container closes at 25 lines, or 1 minute after its first line. A broadcast, a chat command answer and the online status message close it too.
- The bot edits an open container at most once every 3 seconds, because a faster rate meets the Discord rate limit.
- A relay channel message goes to the game through the OSRSClans broadcast route as `[<col=0000ff>Discord</col>] RSN: text`, with `<` and `>` escaped. The RSN is the sender's linked primary RSN. A sender with no linked RSN gets a direct message, and nothing is sent.
- The bot removes that message and reposts it as a container line, with the Discord icon in place of the rank icon.
- The plugin shows a broadcast as `GAMEMESSAGE` (`GameChatEmitter.java:114`), and its chat tracker never sends that type (`SocialConstants.java:31-33`). A `[Discord]` line does not echo back.

## Online status message

- api-backend keeps the online set from the `login_state` and `identity` frames. discord-utils reads and clears it every 30 minutes, and posts a new message (S1 by rank, picked 2026-12-16).
- The message lists the named members and counts the members who hide their presence.
