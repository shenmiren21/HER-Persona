"""Filter host-verified facts in memory. No model calls or persistence."""
from datetime import date

def select(records, contact, today):
    if not isinstance(contact, str) or not contact.strip():
        return []
    day = date.fromisoformat(today)
    result = []
    for item in records:
        if not isinstance(item, dict) or item.get('contact') != contact:
            continue
        if item.get('approved') is not True or item.get('source') != 'user':
            continue
        if item.get('revoked', False) is not False:
            continue
        try:
            start = date.fromisoformat(item['date'])
            end = date.fromisoformat(item['expires'])
        except (KeyError, ValueError, TypeError):
            continue
        text = item.get('text')
        if start <= day <= end and isinstance(text, str) and text.strip():
            result.append({'date': start.isoformat(), 'text': text.strip()})
    return result
