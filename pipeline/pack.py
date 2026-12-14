"""Packs the hand-written text in content.py into the shape the page reads.

Shared by build.py (the daily data build) and preview.py (a quick preview of edited notes
that needs no data download), so both always produce the same thing.
"""
from content import IND, EVENTS, RHYMES, SETUP, TAGS, CHAPTERS, SIGNALS, TOPIC_SIGNAL, NOTE_DATE, RHYME_NOTES, RECESSION_NOTES


def pack(months):
    """months: the page's month list ('YYYY-MM'). An end month of 'now' (or any month past the data) means the latest month."""
    mi = {m: i for i, m in enumerate(months)}
    last = len(months) - 1
    ind = []
    for x in IND:
        y = dict(x); y['series'] = [{'k': a, 'label': b, 'color': c} for a, b, c in x['series']]
        y['chapters'] = [{'a': mi[f], 'b': min(mi.get(t, last), last), 't': ti, 'stat': s_, 'd': dd}
                         for f, t, ti, s_, dd in CHAPTERS.get(x['id'], []) if f in mi]
        y['signal'] = TOPIC_SIGNAL.get(x['id']); ind.append(y)
    ev = [{'i': mi[m], 'm': m, 't': t, 'cat': c, 'd': d, 'tags': TAGS.get(m, '').split()} for m, t, c, d in EVENTS if m in mi]
    rh = []
    for r in RHYMES:
        y = dict(r); y['eps'] = [{'i': mi[a], 'label': b, 'out': c, 'from': mi[f], 'to': mi.get(t, last), 'why': RHYME_NOTES.get(r['id'], {}).get(a, '')} for a, b, c, f, t in r['eps'] if a in mi]
        rh.append(y)
    sig = [dict(g, items=[{'label': a, 'v': v} for a, v in g['items']]) for g in SIGNALS]
    return dict(noteDate=NOTE_DATE, ind=ind, events=ev, rhymes=rh, setup=SETUP, signals=sig, recNotes=RECESSION_NOTES)
