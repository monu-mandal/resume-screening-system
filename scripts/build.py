"""Regenerate the occupation index from the supplied O*NET extracts."""
import csv
import json
from pathlib import Path

data = Path(__file__).resolve().parents[1] / 'data'


def rows(name):
    with (data / (name + '.txt')).open(encoding='utf-8-sig') as source:
        yield from csv.DictReader(source, delimiter='\t')


code = 'O*NET-SOC Code'
titles = {r[code]: r['Title'] for r in rows('occupation_data')}
skills = {title: set() for title in titles.values()}
for row in rows('Software Skills'):
    if row[code] in titles:
        skills[titles[row[code]]].add(row['Workplace Example'].strip().lower())
for row in rows('knowledge'):
    if (row[code] in titles and row['Scale ID'] == 'IM'
            and float(row['Data Value']) >= 3.5 and row['Recommend Suppress'] != 'Y'):
        skills[titles[row[code]]].add(row['Element Name'].strip().lower())
index = {k: sorted(v) for k, v in skills.items() if v}
(data / 'skills_brain.json').write_text(json.dumps(index, indent=1), encoding='utf8')
print(len(index), len(set.union(*skills.values())))
