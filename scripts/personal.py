"""Local, opt-in summaries. No disk writes or network calls."""
import json
import re
import sys
from pathlib import Path
from statistics import median

if __package__:
    from .materials import select
else:
    from materials import select


def voice(rows, contact):
    if not isinstance(contact, str) or not contact.strip():
        raise ValueError('缺少联系人标识')
    turns = []
    for row in rows:
        if not isinstance(row, dict) or row.get('contact') != contact:
            continue
        if row.get('source') != 'user' or row.get('sent') is not True:
            continue
        if row.get('approved') is not True or row.get('revoked', False) is not False:
            continue
        text = row.get('text')
        if isinstance(text, str) and text.strip():
            turns.append(text.strip())
    lengths = [len(s.strip()) for t in turns for s in t.splitlines() if s.strip()]
    return dict(turns=len(turns), bubbles=len(lengths),
                median_length=median(lengths) if lengths else None,
                multi=sum(len(t.splitlines()) > 1 for t in turns),
                laughter=sum('哈哈' in t for t in turns),
                question_marks=sum(bool(re.search('[?？]', t)) for t in turns),
                markers={w: sum(bool(re.search(p, t)) for t in turns)
                         for w, p in [('中',r'^中(?:$|[，。！,\s]|那|啊|吧)'),('俺','俺'),('好嘞','好嘞')]})


def topics(records, contact, today, tags):
    """Only surface explicitly relevant, active topics from this contact."""
    if not isinstance(tags, list):
        return []
    allowed = {t for t in tags if isinstance(t, str) and t.strip()}
    eligible = [r for r in records if isinstance(r, dict)
                and r.get('state') == 'open' and isinstance(r.get('tag'), str)
                and r['tag'] in allowed and r.get('declined', False) is False]
    return select(eligible, contact, today)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('python scripts/personal.py input.json')
    data = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
    print(json.dumps(voice(data['rows'], data['contact']), ensure_ascii=False, indent=2))
