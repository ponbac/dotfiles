#!/usr/bin/env python3
"""Print what the user wrote in one T3 thread, oldest first. Read-only.

  user_messages.py [THREAD_ID]      defaults to $T3CODE_THREAD_ID

Agent, delegate and PR-watch messages are left out, except the opening brief when an agent
started the thread. A quoted reply is shown as the quote followed by the user's comment on
it, because T3 stores both inside one link. A short reply ("yes, do that") comes with the
end of the agent message it answers.
"""
import json
import os
import re
import sqlite3
import sys
from urllib.parse import parse_qs, urlsplit

DB = os.path.expanduser('~/.t3/userdata/statev2.sqlite')
CITATION = re.compile(r'\[Assistant quote\]\((t3-citation://[^)\s]+)\)')


def expand(match):
    query = parse_qs(urlsplit(match[1]).query)
    quote = ' '.join(query.get('text', [''])[0].split())
    quote = quote if len(quote) <= 200 else quote[:200] + '…'
    comment = query.get('comment', [''])[0].strip()
    return f'> {quote}\n{comment}'.rstrip() + '\n'


def main():
    thread = sys.argv[1] if len(sys.argv) > 1 else os.environ.get('T3CODE_THREAD_ID')
    if not thread:
        sys.exit('No thread: pass an id or set T3CODE_THREAD_ID.')
    db = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
    rows = db.execute("select created_at, role, payload_json from orchestration_v2_projection_messages "
                      "where thread_id = ? and role in ('user', 'assistant') order by created_at", (thread,))
    shown = 0
    previous = ''
    for created, role, payload in rows:
        message = json.loads(payload)
        text = (message.get('text') or '').strip()
        if role == 'assistant':
            previous = text or previous
            continue
        by_user = message.get('createdBy') == 'user'
        if text == '/compact' or not (by_user or not shown):
            continue
        shown += 1
        files = len(message.get('attachments') or [])
        if by_user and previous and len(text) <= 60:
            text = f"> [agent] …{' '.join(previous.split())[-300:]}\n{text}"
        note = ('' if by_user else ' (brief from an agent)') + (f' ({files} attached)' if files else '')
        print(f"## {created[:16]}{note}\n{CITATION.sub(expand, text)}\n")
    if not shown:
        sys.exit(f'No messages stored here for {thread}. It may live on another machine: '
                 'read it with t3_thread_read.')


if __name__ == '__main__':
    main()
