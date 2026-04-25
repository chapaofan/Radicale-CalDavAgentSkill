#!/usr/bin/env python3
"""
Radicale CalDAV Client
Manage calendar events and tasks via CalDAV protocol.

Environment variables:
  RADICALE_URL     - Server URL (e.g., https://caldav.xaomao.cc)
  RADICALE_USER    - Username
  RADICALE_API_KEY - API Key for authentication
"""

import os
import sys
import uuid
import argparse
from datetime import datetime, timedelta
from urllib.parse import urljoin

try:
    import requests
    from requests.auth import HTTPBasicAuth
except ImportError:
    print("Error: 'requests' module required. Install: pip install requests")
    sys.exit(1)


class CalDAVClient:
    def __init__(self, url=None, user=None, api_key=None):
        self.url = (url or os.getenv("RADICALE_URL", "")).rstrip("/")
        self.user = user or os.getenv("RADICALE_USER", "")
        self.api_key = api_key or os.getenv("RADICALE_API_KEY", "")
        if not all([self.url, self.user, self.api_key]):
            raise ValueError("RADICALE_URL, RADICALE_USER, RADICALE_API_KEY must be set")
        self.auth = HTTPBasicAuth(self.user, self.api_key)

    def _request(self, method, path, **kwargs):
        url = urljoin(self.url + "/", path.lstrip("/"))
        headers = kwargs.pop("headers", {})
        headers.setdefault("User-Agent", "RadicaleCalDAVClient/1.0")
        resp = requests.request(method, url, auth=self.auth, headers=headers, **kwargs)
        return resp

    def ensure_collection(self, name, ctype="calendar"):
        """Create a calendar or tasks collection if not exists."""
        path = f"{self.user}/{name}/"
        resp = self._request("PROPFIND", path, headers={"Depth": "0"})
        if resp.status_code == 404:
            resp = self._request("MKCALENDAR", path)
            if resp.status_code in (201, 204, 200):
                # Set correct displayname after creation
                proppatch = f'''<?xml version="1.0" encoding="utf-8"?>
<propertyupdate xmlns="DAV:">
  <set>
    <prop>
      <displayname>{name}</displayname>
    </prop>
  </set>
</propertyupdate>'''
                self._request(
                    "PROPPATCH", path,
                    headers={"Content-Type": "text/xml"},
                    data=proppatch.encode('utf-8')
                )
                print(f"Created collection: {path}")
                return True
            else:
                print(f"Failed to create collection {path}: {resp.status_code}")
                return False
        return True

    def add_event(self, summary, start=None, end=None, description="", location="", calendar="Calendar"):
        """Add a calendar event. Default collection is 'Calendar' for iPhone Calendar app."""
        self.ensure_collection(calendar)
        uid = f"evt-{uuid.uuid4().hex[:12]}"
        now = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
        start = start or datetime.now().strftime("%Y%m%dT%H%M%S")
        if isinstance(start, datetime):
            start = start.strftime("%Y%m%dT%H%M%S")
        if end is None:
            end_dt = datetime.strptime(start, "%Y%m%dT%H%M%S") + timedelta(hours=1)
            end = end_dt.strftime("%Y%m%dT%H%M%S")
        elif isinstance(end, datetime):
            end = end.strftime("%Y%m%dT%H%M%S")

        ics = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//RadicaleCalDAVClient//EN
BEGIN:VEVENT
UID:{uid}@radicale
DTSTAMP:{now}
DTSTART;TZID=Asia/Shanghai:{start}
DTEND;TZID=Asia/Shanghai:{end}
SUMMARY:{summary}
DESCRIPTION:{description}
LOCATION:{location}
END:VEVENT
END:VCALENDAR"""

        resp = self._request(
            "PUT", f"{self.user}/{calendar}/{uid}.ics",
            headers={"Content-Type": "text/calendar; charset=utf-8"},
            data=ics.encode("utf-8")
        )
        if resp.status_code in (201, 204):
            print(f"Event created: {summary} ({start} - {end})")
            return uid
        else:
            print(f"Failed to create event: {resp.status_code} {resp.text[:200]}")
            return None

    def add_task(self, summary, due=None, description="", priority=0, task_list="提醒事项"):
        """Add a todo/task. Default collection is '提醒事项'."""
        self.ensure_collection(task_list)
        uid = f"tsk-{uuid.uuid4().hex[:12]}"
        now = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
        due_str = ""
        if due:
            if isinstance(due, datetime):
                due = due.strftime("%Y%m%dT%H%M%S")
            due_str = f"DUE;TZID=Asia/Shanghai:{due}\n"

        ics = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//RadicaleCalDAVClient//EN
BEGIN:VTODO
UID:{uid}@radicale
DTSTAMP:{now}
{due_str}SUMMARY:{summary}
DESCRIPTION:{description}
PRIORITY:{priority}
STATUS:NEEDS-ACTION
END:VTODO
END:VCALENDAR"""

        resp = self._request(
            "PUT", f"{self.user}/{task_list}/{uid}.ics",
            headers={"Content-Type": "text/calendar; charset=utf-8"},
            data=ics.encode("utf-8")
        )
        if resp.status_code in (201, 204):
            print(f"Task created: {summary}")
            return uid
        else:
            print(f"Failed to create task: {resp.status_code} {resp.text[:200]}")
            return None

    def delete_item(self, uid, collection="calendar"):
        """Delete an event or task by UID."""
        resp = self._request("DELETE", f"{self.user}/{collection}/{uid}.ics")
        if resp.status_code in (200, 204):
            print(f"Deleted: {uid}")
            return True
        else:
            print(f"Failed to delete {uid}: {resp.status_code}")
            return False

    def list_collections(self):
        """List all collections (calendars/task lists) for the user."""
        resp = self._request(
            "PROPFIND", f"{self.user}/",
            headers={"Depth": "1", "Content-Type": "text/xml"},
            data=b'<?xml version="1.0"?><propfind xmlns="DAV:"><prop><displayname/><resourcetype/></prop></propfind>'
        )
        if resp.status_code != 207:
            print(f"Failed to list collections: {resp.status_code}")
            return []
        import re
        collections = []
        seen_names = set()
        # Parse each response block
        responses = re.findall(r'<response>(.*?)</response>', resp.text, re.DOTALL)
        for response in responses:
            href_match = re.search(r'<href>([^<]+)</href>', response)
            displayname_match = re.search(r'<displayname>([^<]*)</displayname>', response)
            if href_match and displayname_match:
                href = href_match.group(1)
                displayname = displayname_match.group(1)
                # Skip the user principal itself (no displayname or empty)
                if not displayname:
                    continue
                # Skip non-calendar collections
                if '<C:calendar' not in response and '<C:task' not in response:
                    if 'calendar' not in response.lower():
                        continue
                # Deduplicate by displayname — prefer UUID paths over Chinese paths
                # because iPhone creates collections with UUID paths
                if displayname in seen_names:
                    # Already have this name, check if current is UUID path (prefer it)
                    existing = next((c for c in collections if c['name'] == displayname), None)
                    if existing:
                        # If current href is UUID path and existing is not, replace
                        if re.search(r'[A-F0-9-]{36}', href) and not re.search(r'[A-F0-9-]{36}', existing['href']):
                            existing['href'] = href
                    continue
                seen_names.add(displayname)
                collections.append({"href": href, "name": displayname})
        return collections

    def list_items(self, collection="Calendar"):
        """List items in a collection."""
        resp = self._request(
            "PROPFIND", f"{self.user}/{collection}/",
            headers={"Depth": "1", "Content-Type": "text/xml"},
            data=b'<?xml version="1.0"?><propfind xmlns="DAV:"><prop><resourcetype/></prop></propfind>'
        )
        if resp.status_code != 207:
            print(f"Failed to list: {resp.status_code}")
            return []
        # Parse hrefs from multistatus
        import re
        hrefs = re.findall(r'<href>([^<]+)</href>', resp.text)
        # Filter out the collection itself and non-.ics files
        items = [h for h in hrefs if h.endswith('.ics')]
        return items


def main():
    parser = argparse.ArgumentParser(description="Radicale CalDAV Client")
    sub = parser.add_subparsers(dest="cmd")

    p_event = sub.add_parser("event", help="Add a calendar event")
    p_event.add_argument("summary")
    p_event.add_argument("--start", default=None, help="Start time, e.g., 20260425T150000")
    p_event.add_argument("--end", default=None, help="End time")
    p_event.add_argument("--desc", default="", help="Description")
    p_event.add_argument("--calendar", default="Calendar", help="Calendar collection name (default: Calendar)")

    p_task = sub.add_parser("task", help="Add a todo task")
    p_task.add_argument("summary")
    p_task.add_argument("--due", default=None, help="Due time, e.g., 20260425T180000")
    p_task.add_argument("--desc", default="", help="Description")
    p_task.add_argument("--priority", type=int, default=0, help="Priority 0-9")
    p_task.add_argument("--list", default="提醒事项", dest="task_list", help="Task list collection name (default: 提醒事项)")

    p_del = sub.add_parser("delete", help="Delete an item")
    p_del.add_argument("uid")
    p_del.add_argument("--collection", default="calendar", help="Collection name")

    p_ls = sub.add_parser("list", help="List items")
    p_ls.add_argument("--collection", default="calendar", help="Collection name")

    args = parser.parse_args()
    if not args.cmd:
        parser.print_help()
        return

    client = CalDAVClient()

    if args.cmd == "event":
        client.add_event(
            summary=args.summary, start=args.start, end=args.end,
            description=args.desc, calendar=args.calendar
        )
    elif args.cmd == "task":
        client.add_task(
            summary=args.summary, due=args.due, description=args.desc,
            priority=args.priority, task_list=args.task_list
        )
    elif args.cmd == "delete":
        client.delete_item(args.uid, args.collection)
    elif args.cmd == "list":
        items = client.list_items(args.collection)
        for item in items:
            print(item)


if __name__ == "__main__":
    main()
