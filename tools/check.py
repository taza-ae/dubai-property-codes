#!/usr/bin/env python3
"""Checks on the code lists. Standard library only.

    python3 tools/check.py                         # what needs no outside file; this is what runs on every push
    python3 tools/check.py profile.json            # the tables in codes/ agree with a profile of the files
    python3 tools/check.py --diff OLD_DIR NEW_DIR  # what changed between two releases of codes/

The second form checks: every row of every list comes from the files byte for byte; the row counts of a list add up
to the row count of each file it is read from; no column that names private parties became a list; and in
dm_community.csv each community number and each DLD area appears once.
The third form prints new codes, codes that left, renamed labels and big changes in row counts.
With no argument: datapackage.json is what tools/build_datapackage.py writes, with every file in codes/ and every column
described, every list is UTF-8 without a byte-order
mark and has no repeated row, no column names private parties, every codeList in schema/ points to a list that
exists, and the checks on dm_community.csv.
"""
import csv, glob, json, os, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)

def read(path):
    with open(path, encoding='utf-8', newline='') as fh: return list(csv.DictReader(fh))

def check_profile(prof_path):
    from build_codes import LISTS, FLAG_LISTS, PRIVATE, norm_id
    prof = json.load(open(prof_path)); bad = 0
    for name, (title, regs) in LISTS.items():
        path = os.path.join(REPO, 'codes', name + '.csv')
        rows = read(path)
        seen = set()
        for reg in regs:
            p = prof.get(reg)
            if not p or name not in p['codes']: continue
            seen |= {(c['en'] or '', c['ar'] or '') for c in p['codes'][name]}
            col = f'rows_{reg}'
            total = sum(int(r[col]) for r in rows if r.get(col))
            expect = p['rows'] - len(p.get('bad_rows', []))
            if total != expect:
                print(f'FAIL {name}: rows_{reg} add up to {total}, the file has {expect} readable rows'); bad += 1
        for r in rows:
            if (r.get('name_en', ''), r.get('name_ar', '')) not in seen:
                print(f'FAIL {name}: labels {r.get("name_en")!r} / {r.get("name_ar")!r} are not in the files'); bad += 1
        for h in rows[0].keys() if rows else []:
            if h in PRIVATE: print(f'FAIL {name}: column {h} names private parties'); bad += 1
    bad += check_dm_community()
    for name in FLAG_LISTS:
        if not os.path.exists(os.path.join(REPO, 'codes', name + '.csv')): print(f'FAIL missing codes/{name}.csv'); bad += 1
    print('checks failed:', bad) if bad else print('all checks passed')
    return bad

def check_dm_community():
    """codes/dm_community.csv: one row per number, one number per DLD area, sector = first digit."""
    bad = 0
    rows = read(os.path.join(REPO, 'codes', 'dm_community.csv'))
    nos = [r['community_no'] for r in rows]; areas = [r['dld_area_id'] for r in rows if r['dld_area_id']]
    if len(nos) != len(set(nos)): print('FAIL dm_community: a community number repeats'); bad += 1
    if len(areas) != len(set(areas)): print('FAIL dm_community: a DLD area has two community numbers'); bad += 1
    for r in rows:
        if len(r['community_no']) == 3 and r['sector'] != r['community_no'][0]:
            print(f'FAIL dm_community: {r["community_no"]} has sector {r["sector"]}'); bad += 1
    return bad

def check_tree():
    from build_codes import PRIVATE
    bad = check_dm_community()
    lists = sorted(glob.glob(os.path.join(REPO, 'codes', '*.csv')))
    with open(os.path.join(REPO, 'datapackage.json'), encoding='utf-8') as fh: package = json.load(fh)
    if sorted(r['path'] for r in package['resources']) != ['codes/' + os.path.basename(p) for p in lists]:
        print('FAIL datapackage.json does not list exactly the files in codes/'); bad += 1
    import build_datapackage
    try: fresh = build_datapackage.package(REPO)
    except KeyError as e: print(f'FAIL columns.json does not describe {e}'); bad += 1
    else:
        if fresh != package: print('FAIL datapackage.json is out of date: run python3 tools/build_datapackage.py'); bad += 1
    for path in lists:
        name = os.path.basename(path)
        with open(path, 'rb') as fh: raw = fh.read()
        if raw.startswith(b'\xef\xbb\xbf'): print(f'FAIL {name}: has a byte-order mark'); bad += 1
        try: raw.decode('utf-8')
        except UnicodeDecodeError: print(f'FAIL {name}: not UTF-8'); bad += 1; continue
        rows = read(path)
        if not rows: print(f'FAIL {name}: no rows'); bad += 1; continue
        twice = [k for k, n in collections.Counter(tuple(r.values()) for r in rows).items() if n > 1]
        if twice: print(f'FAIL {name}: a row repeats: {twice[0]}'); bad += 1
        for h in rows[0]:
            if h in PRIVATE: print(f'FAIL {name}: column {h} names private parties'); bad += 1
    pointers = 0
    for path in sorted(glob.glob(os.path.join(REPO, 'schema', '*.json'))):
        with open(path, encoding='utf-8') as fh: fields = json.load(fh)['fields']
        for f in fields:
            if 'codeList' in f:
                pointers += 1
                if not os.path.isfile(os.path.join(REPO, f['codeList'])):
                    print(f'FAIL schema/{os.path.basename(path)}: {f["name"]} points to {f["codeList"]}, which is missing'); bad += 1
    print('checks failed:', bad) if bad else print(f'{len(lists)} lists, {pointers} code list pointers: all checks passed')
    return bad

def key(r): return (r.get('id', ''), r.get('name_en', ''), r.get('name_ar', ''))

def diff(old, new):
    for path in sorted(glob.glob(os.path.join(new, '*.csv'))):
        name = os.path.basename(path); op = os.path.join(old, name)
        if not os.path.exists(op): print(f'{name}: new list'); continue
        o = {key(r): r for r in read(op)}; n = {key(r): r for r in read(path)}
        oid = collections.defaultdict(set); [oid[k[0]].add(k[1:]) for k in o if k[0]]
        for k in n.keys() - o.keys():
            if k[0] and k[0] in oid: print(f'{name}: id {k[0]} relabelled {sorted(oid[k[0]])} -> {k[1:]}')
            else: print(f'{name}: new code {k}')
        for k in o.keys() - n.keys():
            if not (k[0] and any(x[0] == k[0] for x in n)): print(f'{name}: code gone {k}')
        for k in o.keys() & n.keys():
            for c in n[k]:
                if c.startswith('rows_') and o[k].get(c) and n[k].get(c):
                    a, b = int(o[k][c]), int(n[k][c])
                    if b < a: print(f'{name}: {k} {c} fell from {a} to {b}')

if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == '--diff': diff(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 2: sys.exit(1 if check_profile(sys.argv[1]) else 0)
    elif len(sys.argv) == 1: sys.exit(1 if check_tree() else 0)
    else: print(__doc__); sys.exit(2)
