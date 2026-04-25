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
RADICALE_URL=https://caldav.xaomao.cc
RADICALE_USER=morrin
RADICALE_API_KEY=sk-your-api-key-here
```

Or pass them directly to the client script.

## Quick Start

```bash
# Add a calendar event
python3 ~/.hermes/skills/radicale-caldav/scripts/caldav_client.py event "Team Meeting" \
  --start 20260425T150000 --end 20260425T160000 --desc "Weekly sync"

# Add a todo task
python3 ~/.hermes/skills/radicale-caldav/scripts/caldav_client.py task "Buy groceries" \
  --due 20260425T200000 --priority 1 --list tasks

# List calendar events
python3 ~/.hermes/skills/radicale-caldav/scripts/caldav_client.py list --collection calendar

# List todo tasks
python3 ~/.hermes/skills/radicale-caldav/scripts/caldav_client.py list --collection tasks

# Delete an item by UID
python3 ~/.hermes/skills/radicale-caldav/scripts/caldav_client.py delete evt-xxx --collection calendar
```

## CalDAV Collections

| Collection Path | iOS App | Purpose |
|---|---|---|
| `/{user}/calendar/` | Calendar | Events and meetings |
| `/{user}/tasks/` | Reminders | Todo items and checklists |
| `/{user}/work/` | Reminders | Separate task list (auto-created) |
| `/{user}/personal/` | Reminders | Another task list (auto-created) |

New collections (task lists) are created automatically when you add an item to them.

## API Key Authentication

The server uses a custom `radicale_auth_apikey` plugin. The API Key is passed as the **password** in HTTP Basic Auth. The username must match the mapped user in the server's `apikeys` file.

## Integration Patterns

### For Hermes / OpenClaw Agents

When the user asks to:
- **"Add a meeting/event"** → Use `add_event()`
- **"Add a todo/task"** → Use `add_task()`
- **"Show my calendar"** → Use `list_items()` on calendar collection
- **"Show my todos"** → Use `list_items()` on tasks collection
- **"Delete an event/task"** → Use `delete_item()` with UID

Always confirm the operation result back to the user.

## iOS/macOS Setup

1. Settings → Calendar → Accounts → Add Account → Other → Add CalDAV Account
2. Server: `caldav.xaomao.cc`
3. Username: your configured user (e.g., `morrin`)
4. Password: your API Key
5. Settings → Reminders → enable sync for the new account

Changes on iPhone sync bidirectionally with the Radicale server.

## Troubleshooting

| Issue | Solution |
|---|---|
| 401 Unauthorized | Check API Key and username match |
| 404 Collection not found | The collection will auto-create on first write |
| 500 Server Error | Check Radicale logs; verify config path and permissions |
| iPhone not syncing | Pull down to refresh in Calendar/Reminders app |

## Dependencies

```bash
pip install requests
```
