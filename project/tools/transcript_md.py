"""Convert a Claude Code session transcript (JSONL) into a readable Markdown AI-usage document.

Usage:
    python transcript_md.py <session.jsonl> <out.md> [--title "..."] [--start-at "..."] [--stop-at "..."]

Get the JSONL from the app's session menu -> Export (zip in Downloads; use transcript.jsonl inside),
or from C:\\Users\\adams\\.claude\\projects\\C--Users-adams-School-CAE\\<session-id>.jsonl.

Keeps: the student's messages, Claude's replies, and one line per tool call
(commands typed on CAE through Guacamole and commands run locally go in collapsible blocks).
Drops: hidden reasoning, tool output and screenshots, app/system context, Claude's memory notes,
and repeated browser bookkeeping. Scrubs gmail addresses.
--stop-at ends the document at the first user message starting with that text
(e.g. the message where you asked for the transcript), with a note saying the rest is omitted.
"""
import argparse, json, re, sys
from datetime import datetime, timedelta, timezone

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('out')
ap.add_argument('--title', default='ECE 553 Project: GenAI Transcript')
ap.add_argument('--stop-at', default=None)
ap.add_argument('--start-at', default=None, help='skip everything before the first user message starting with this text')
args = ap.parse_args()

CENTRAL = timezone(timedelta(hours=-6))  # CST
EMAIL = re.compile(r'[\w.+-]+@gmail\.com|adamsheb\w*|\|@gmail')
REMINDER = re.compile(r'<system-reminder>.*?</system-reminder>', re.S)
SKIP_TOOLS = {'mcp__ccd_turn__update_plan', 'mcp__ccd_turn__wrap_up', 'ToolSearch', 'TaskStop',
              'mcp__ccd_session__mark_chapter'}


def ts(o):
    t = o.get('timestamp')
    if not t:
        return ''
    d = datetime.fromisoformat(t.replace('Z', '+00:00')).astimezone(CENTRAL)
    return d.strftime('%I:%M %p').lstrip('0')


def clip(s, n=1500):
    s = s.rstrip()
    return s if len(s) <= n else s[:n] + f'\n… [{len(s) - n} more characters]'


def code_details(summary, body, lang=''):
    body = clip(body).replace('```', '`\u200b``')
    return f'<details><summary>{summary}</summary>\n\n```{lang}\n{body}\n```\n\n</details>\n'


def short(p):
    return str(p).replace('C:\\Users\\adams\\', '~\\').replace('C:/Users/adams/', '~/')


def chrome_action(inp):
    a = inp.get('action', '')
    if a in ('type', 'key'):
        return (a, inp.get('text', ''))
    if a in ('screenshot', 'zoom', 'wait', 'hover', 'scroll'):
        return (a, None)
    return (a, inp.get('action_summary') or '')


def describe_tool(name, inp):
    """Markdown for one tool call, or None to omit it."""
    if name in SKIP_TOOLS or name == 'Skill':
        return None
    fp = str(inp.get('file_path', ''))
    if name in ('Bash', 'PowerShell'):
        return code_details(f'🖥️ Ran locally ({name}): {inp.get("description") or "command"}',
                            inp.get('command', ''), 'bash' if name == 'Bash' else 'powershell')
    if name == 'mcp__terminal__run_in_terminal':
        return code_details('🖥️ Started in your Terminal panel', inp.get('command', ''), 'powershell')
    if name in ('Write', 'Edit', 'Read') and ('.claude' in fp or 'scratchpad' in fp or '\\Temp\\' in fp):
        return None  # Claude's own memory notes / temp files, not project work
    if name == 'Write':
        return f'> 📝 Wrote `{short(fp)}` ({inp.get("content", "").count(chr(10)) + 1} lines)\n'
    if name == 'Edit':
        return f'> ✏️ Edited `{short(fp)}`\n'
    if name == 'Read':
        return f'> 📖 Read `{short(fp)}`\n'
    if name in ('Grep', 'Glob'):
        return f'> 🔎 {name} `{inp.get("pattern")}`' + (f' in `{short(inp["path"])}`' if inp.get('path') else '') + '\n'
    if name == 'mcp__claude-in-chrome__javascript_tool':
        return code_details('🌐 Ran JavaScript in the Guacamole page', inp.get('text', ''), 'js')
    if name in ('mcp__claude-in-chrome__computer', 'mcp__claude-in-chrome__browser_batch'):
        acts = [inp] if name.endswith('computer') else [a.get('input', {}) for a in inp.get('actions', [])]
        typed, notes = [], []
        for a in acts:
            kind, val = chrome_action(a)
            if kind == 'type':
                typed.append(val)
            elif kind == 'key':
                typed.append(f'[{val}]')
            elif kind in ('screenshot', 'zoom'):
                notes.append('screenshot')
            elif kind in ('left_click', 'double_click', 'right_click', 'triple_click', 'left_click_drag'):
                notes.append(val or 'click')
        lines, cur = [], ''
        for t in typed:  # one line per command: text + [Return]
            if t in ('[Return]', '[Enter]'):
                lines.append(cur); cur = ''
            elif t.startswith('['):
                if cur:
                    lines.append(cur); cur = ''
                lines.append(t)
            else:
                cur += t
        if cur:
            lines.append(cur)
        summ = '🌐 In the CAE desktop (Guacamole)'
        if notes:
            summ += ': ' + '; '.join(dict.fromkeys(notes))[:160]
        return code_details(summ + ' — typed:', '\n'.join(lines), 'bash') if lines else f'> {summ}\n'
    if name.startswith('mcp__claude-in-chrome__'):
        tool = name.split('__')[-1]
        return None if tool.startswith('tabs_') else f'> 🌐 Browser: {tool}\n'
    if name == 'mcp__ccd_session_mgmt__export_transcript':
        return '> 📦 Exported the session transcript\n'
    if name == 'Agent':
        return f'> 🤖 Sub-agent: {inp.get("description")}\n'
    return f'> 🔧 {name.split("__")[-1]}\n'


out = [f'# {args.title}\n',
       'Conversation between the student and **Claude (Anthropic) in Claude Code** (desktop app). Claude operated the '
       'CAE Linux desktop through the Guacamole tab in Chrome (Claude in Chrome extension) and ran commands on the '
       'local laptop.\n',
       '**How to read this:** the student\'s messages and Claude\'s replies appear in full. Each tool call is a one-line '
       'note; commands typed on CAE or run locally are in collapsible blocks. Omitted: Claude\'s hidden reasoning, raw '
       'tool output and screenshots, and app/system context. Times are Central.\n', '---\n']

last_role = None
started = args.start_at is None
for line in open(args.src, encoding='utf-8'):
    o = json.loads(line)
    t = o.get('type')
    if t == 'system' and o.get('subtype') == 'compact_boundary' and started:
        out.append('\n---\n\n> ⚙️ *The conversation got long, so the app compacted the earlier part into a summary and '
                   'Claude continued from it.*\n\n---\n')
        last_role = None
        continue
    if t == 'user':
        if o.get('isMeta') or o.get('isCompactSummary'):
            continue
        c = o['message']['content']
        if isinstance(c, list):
            c = '\n'.join(b.get('text', '') for b in c if b.get('type') == 'text')
        c = REMINDER.sub('', c or '').strip()
        if not c or c.startswith('Tool loaded') or c.startswith('Base directory for this skill'):
            continue
        if not started:
            if not c.lower().startswith(args.start_at.lower()):
                continue
            started = True
        if args.stop_at and c.lower().startswith(args.stop_at.lower()):
            out.append('\n---\n\n> *The rest of the session was about exporting this transcript and is omitted.*\n')
            break
        out.append(f'\n## 🧑 Student · {ts(o)}\n\n{c}\n')
        last_role = 'user'
    elif t == 'assistant' and started:
        for b in o['message'].get('content', []):
            bt = b.get('type')
            md = None
            if bt == 'text' and b.get('text', '').strip():
                md = b['text'].strip() + '\n'
            elif bt == 'tool_use':
                md = describe_tool(b.get('name', ''), b.get('input', {}) or {})
                if md and out and out[-1] == '\n' + md:
                    continue  # collapse identical consecutive notes
            if md:
                if last_role != 'assistant':
                    out.append(f'\n## 🤖 Claude · {ts(o)}\n')
                    last_role = 'assistant'
                out.append('\n' + md)

text = re.sub(r'\n{3,}', '\n\n', EMAIL.sub('[email]', '\n'.join(out)))
open(args.out, 'w', encoding='utf-8').write(text)
print('wrote', args.out, len(text), 'chars,', text.count('## 🧑'), 'student messages')
