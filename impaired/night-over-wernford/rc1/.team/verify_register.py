#!/usr/bin/env python3
"""Verify every evidence quote in .team/register.csv at its cited manual line."""
import csv, re, pathlib, sys

# The register records the ORIGINAL baseline edition; verify against old/ when present.
BASE1 = pathlib.Path('old/manual.md') if pathlib.Path('old/manual.md').exists() else pathlib.Path('manual.md')
BASE2 = pathlib.Path('old/manual2.md') if pathlib.Path('old/manual2.md').exists() else pathlib.Path('manual2.md')
MAN = BASE1.read_text().split('\n')
MAN2 = BASE2.read_text().split('\n')

def norm(s):
    s = re.sub(r'[`*_~\[\]()]', '', s)
    s = s.replace('\\|', '|')
    return re.sub(r'\s+', ' ', s).strip().lower()

rows = list(csv.DictReader(open('.team/register.csv')))
fails = []
for r in rows:
    m = re.match(r'(manual2?)\.md:(\d+)', r['location'])
    if not m:
        fails.append((r['id'], 'bad location', r['location'])); continue
    lines = MAN2 if m.group(1) == 'manual2' else MAN
    n = int(m.group(2))
    if not 1 <= n <= len(lines):
        fails.append((r['id'], 'line out of range', r['location'])); continue
    if norm(r['evidence']) not in norm(lines[n-1]):
        fails.append((r['id'], 'quote not found', r['location']))
print(f"{len(rows)} rows checked; {len(fails)} failures")
for f in fails:
    print('FAIL', *f)
sys.exit(1 if fails else 0)
