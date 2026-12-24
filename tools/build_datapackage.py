#!/usr/bin/env python3
"""Write datapackage.json: what each code list is, and the type and meaning of each of its columns.

    python3 tools/build_datapackage.py

The descriptions are those of the Hugging Face and Kaggle editions (.github/editions/.../columns.json), so there is one
text for all three. Standard library only.
"""
import csv, glob, json, os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXTS = os.path.join('.github', 'editions', 'dubai-property-codes', 'columns.json')

def column_type(values):
    filled = [v for v in values if v]
    if filled and all(v.lstrip('-').isdigit() and str(int(v)) == v for v in filled): return 'integer'
    return 'string'

def package(repo=REPO):
    with open(os.path.join(repo, 'datapackage.json'), encoding='utf-8') as fh: out = json.load(fh)
    with open(os.path.join(repo, TEXTS), encoding='utf-8') as fh: texts = json.load(fh)
    paths = {os.path.basename(p): p for p in glob.glob(os.path.join(repo, 'codes', '*.csv'))}
    order = [os.path.basename(r['path']) for r in out['resources']]
    out['resources'] = []
    for name in [n for n in order if n in paths] + sorted(set(paths) - set(order)):
        with open(paths[name], encoding='utf-8', newline='') as fh: rows = list(csv.DictReader(fh))
        about = texts[name]
        fields = [{'name': c, 'type': column_type([r[c] for r in rows]), 'description': about['columns'][c]} for c in rows[0]]
        out['resources'].append({'name': name[:-4].replace('_', '-'), 'path': 'codes/' + name, 'description': about['description'],
                                 'format': 'csv', 'encoding': 'utf-8', 'schema': {'fields': fields, 'missingValues': ['']}})
    return out

def text(repo=REPO): return json.dumps(package(repo), ensure_ascii=False, indent=2) + '\n'

if __name__ == '__main__':
    fresh = text()
    with open(os.path.join(REPO, 'datapackage.json'), 'w', encoding='utf-8', newline='\n') as fh: fh.write(fresh)
    print(len(json.loads(fresh)['resources']), 'code lists described')
