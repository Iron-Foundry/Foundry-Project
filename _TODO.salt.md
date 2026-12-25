---
type: ai-context
name: todo-salt
summary: Salt's open work in the Foundry monorepo. One row per item, each with the gate that proves it.
---

# TODO - Salt

Rows are open work only. A row leaves when its gate holds.

| id | item | gate |
| --- | --- | --- |
| CAL-1 | Remake the calendar page as our own. It pulls from the events scheduled. Open decision for the operator: the site's own events, Discord's scheduled events, or both. | The operator accepts the look on the bench. The page shows the scheduled events with no manual entry, and no outside calendar. `foundry-lint` and the lanes of the touched modules pass. |
| PTY-1 | Archive Parties and drop the feature whole. web-app: the `/parties` page, its menu link, components, hooks and API client, and the party parts of the staff config pages and link cards. api-backend: `routers/parties`, `party_store`, `PartyExpiryService`, `discord_party`, the notification categories in the config routes, the RSN cascade step and the tables of migrations 0017 and 0022. discord-server: `features/parties` and its loader. Root: `DISCORD_PARTY_WEBHOOK_URL`, the docs and the party tests. | The archive exists before the tables go. A migration with a real downgrade drops the tables. A grep for the feature finds only old migrations and changelogs. The API contract is regenerated. `foundry-lint`, `foundry-fast`, `foundry-integration` and `foundry-e2e` pass. |
