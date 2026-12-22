#!/usr/bin/env python3
"""Builds the standalone Sideline View Tagger (index.html) from the Sideline View app.

Run:  python3 build_tagger.py SRC_INDEX_HTML OUT_INDEX_HTML
Each step replaces an exact piece of the source and fails loudly if the piece is
missing, so a change in the main app shows up here straight away.
"""
import re, sys

src_path, out_path = sys.argv[1], sys.argv[2]
H = open(src_path, encoding='utf-8').read()


def rep(old, new, count=1):
    global H
    n = H.count(old)
    if n != count:
        raise SystemExit(f'rep: expected {count} match(es), found {n}:\n{old[:160]}')
    H = H.replace(old, new)


def cut(start, end, new='', keep_end=True):
    """Replace from `start` (inclusive) up to `end` (exclusive unless keep_end=False)."""
    global H
    if H.count(start) != 1:
        raise SystemExit(f'cut: start found {H.count(start)} times:\n{start[:160]}')
    i = H.index(start)
    j = H.find(end, i + len(start))
    if j < 0:
        raise SystemExit(f'cut: end not found after start:\n{end[:160]}')
    if not keep_end:
        j += len(end)
    H = H[:i] + new + H[j:]


exec(open(sys.argv[0].replace('build_tagger.py', 'tagger_steps.py'), encoding='utf-8').read())
exec(open(sys.argv[0].replace('build_tagger.py', 'teams_steps.py'), encoding='utf-8').read())
exec(open(sys.argv[0].replace('build_tagger.py', 'oneoff_steps.py'), encoding='utf-8').read())
exec(open(sys.argv[0].replace('build_tagger.py', 'quick_steps.py'), encoding='utf-8').read())
exec(open(sys.argv[0].replace('build_tagger.py', 'usp_steps.py'), encoding='utf-8').read())

open(out_path, 'w', encoding='utf-8').write(H)
print('built', out_path, len(H), 'bytes')
