---
name: radicale-caldav
category: productivity
description: |
  Manage calendar events and todo tasks through a self-hosted Radicale CalDAV server.
  Supports API Key authentication for Hermes and OpenClaw integration.
---

# Radicale CalDAV Skill

Connect to a self-hosted Radicale CalDAV server to create, query, and manage calendar events and todo lists.

## Configuration

Set these environment variables in `~/.hermes/.env` (or `~/.openclaw/.env`):

```bash
RADICALE_URL=your-domain
RADICALE_USER=username
RADICALE_API_KEY=sk-radicale-your-key-here
```


## API Key Authentication

The server uses a custom `radicale_auth_apikey` plugin. The API Key is passed as the **password** in HTTP Basic Auth. The username must match the mapped user in the server's `apikeys` file.


## Quick Start

```bash
# Add a calendar event (defaults to "Calendar" collection)
python3 scripts/caldav_client.py event "Team Meeting" \
  --start 20260425T150000 --end 20260425T160000 --desc "Weekly sync"

# Add a todo task (defaults to "提醒事项" collection)
python3 scripts/caldav_client.py task "Buy groceries" \
  --due 20260425T200000 --priority 1

# Add to a specific task list
python3 scripts/caldav_client.py task "Review PR" --list "工作"

# List calendar events
python3 scripts/caldav_client.py list --collection Calendar

# List todo tasks
python3 scripts/caldav_client.py list --collection 提醒事项

# Delete an item by UID
python3 scripts/caldav_client.py delete evt-xxx --collection Calendar
```

## Hermes / OpenClaw Integration

### Environment Variables

Set in `~/.hermes/.env` and `~/.openclaw/.env`:

```bash
RADICALE_URL=your-domain
RADICALE_USER=username
RADICALE_API_KEY=sk-radicale-your-key-here
```

### Agent Integration Patterns

When the user asks to:

- **"Add a meeting/event"** → Call `add_event()`, default to `Calendar` collection
- **"Add a todo/task"** → Call `add_task()`, choose collection as follows:
  - **User specifies a list name** → Write to the named collection
  - **User does not specify a list name** → First call `list_collections()` to get existing lists, analyze task keywords, match the most relevant list. Fall back to `提醒事项` if no match.
- **"Show my calendar"** → `list_items(collection="Calendar")`
- **"Show my todos"** → `list_items(collection="提醒事项")` or user-specified list
- **"Delete an event/task"** → `delete_item(uid, collection)`

### Agent Usage Constraints

1. **Collection names must use the user's exact wording**. If the user says "2026年想做的事儿", pass that exact string — do not translate to English or make it URL-safe. Radicale supports Chinese paths.
2. **Do not add attributes the user did not request**. Don't pass `priority`, `due`, `desc` etc. unless the user explicitly specifies them.
3. **Do not make decisions for the user**. Write the user's content verbatim — no prefixing, rephrasing, or adding explanations.
4. **Event times must be explicitly stated by the user**. If the user doesn't give a specific time, don't guess start/end.
5. **Collection names must not include the `user/` prefix**. Pass `"Calendar"`, not `"user/Calendar"`.

### Smart Classification

When the user doesn't specify a list name for a task, the agent fetches all existing collections via `list_collections()` and picks the most relevant one based on semantic keyword matching.

| Existing Lists | Task Content | Matched List |
|---|---|---|
| `Calendar`, `提醒事项`, `2026年想做的事儿`, `看看世界` | "今年想去日本" | → `2026年想做的事儿` |
| `Calendar`, `提醒事项`, `工作`, `学习` | "记得下午开会" | → `工作` |
| `Calendar`, `提醒事项`, `看看世界` | "西藏、新疆、杭州" | → `看看世界` (all place names, travel-related) |
| `Calendar`, `提醒事项` | "买牛奶" | → `提醒事项` (no match, default) |

## Collection (List) Naming

Each CalDAV todo collection is a standalone list. The collection name (URL path segment) appears as-is in the iOS "Reminders" and "Calendar" apps.

### Naming Rules

| Type | Recommended Name | Notes |
|---|---|---|
| Calendar | `Calendar` | iOS Calendar default, agent default |
| Default Tasks | `提醒事项` | iOS Reminders default, agent default |
| Custom Lists | User's exact words | e.g. "2026年想做的事儿", created verbatim |

### Important Constraints

1. **Use the user's exact wording for collection names**. Radicale supports Chinese paths.
2. **Do not prefix with user identifiers like `user/`**. Radicale's `owner_only` permission handles user isolation automatically. The collection path is already `/{user}/{collection}/`.
3. **Agent code: pass only the collection name** (e.g. `"Calendar"`, `"提醒事项"`), not the full user path.
4. **Default collections are normalized**: Calendar → `Calendar`, Tasks → `提醒事项`. Old names `calendar`/`tasks`/`日历` are deprecated.
5. **User specifies a list name** → Write to that exact collection name.
6. **User does not specify a list name** → Agent intelligently classifies into the most relevant existing list. If no match, default to `提醒事项`.
7. **Fetch existing lists** via `list_collections()` before classifying, to use as reference.

### Example Paths

```
/user/Calendar/              → "Calendar" list in iOS Calendar app
/user/提醒事项/              → "提醒事项" list in iOS Reminders app
/user/2026年想做的事儿/      → "2026年想做的事儿" list in iOS Reminders app
```


## Troubleshooting

| Issue | Cause | Solution |
|---|---|---|
| 401 Unauthorized | Wrong API Key or username mismatch | Check the `apikeys` file |
| 404 Collection not found | Collection hasn't been created yet | First write auto-creates it |
| 500 Server Error | Server misconfiguration | Check Radicale logs; verify config and permissions |


