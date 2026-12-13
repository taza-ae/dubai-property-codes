#!/usr/bin/env python3
"""Read a folder of Dubai Data portal downloads and write one profile JSON.

The profile holds, for each DLD file: row count, column order, and for every column the empty count, the value
patterns seen (integer, decimal, date, datetime...), the longest value, and whether the values are unique; and for
every coded field the (id, English, Arabic) combinations with their row counts and first/last year.
build_codes.py turns this profile into codes/*.csv and schema/*.json.

Standard library only. Usage:
    python3 tools/profile_files.py DOWNLOAD_DIR profile.json

DOWNLOAD_DIR holds the files as the portal names them, e.g. transactions_2026-12-01_16-01-22_0001.csv.gz
(.csv or .csv.gz; a file split in parts _0001, _0002... is read as one).
"""
import csv, glob, gzip, json, os, re, sys, collections, hashlib

csv.field_size_limit(10 ** 9)

# coded fields: list name -> (id column or None, English column or None, Arabic column or None)
CODES = {
    'transactions': {
        'trans_group': ('trans_group_id', 'trans_group_en', 'trans_group_ar'),
        'procedure': ('procedure_id', 'procedure_name_en', 'procedure_name_ar'),
        'property_type': ('property_type_id', 'property_type_en', 'property_type_ar'),
        'property_sub_type': ('property_sub_type_id', 'property_sub_type_en', 'property_sub_type_ar'),
        'property_usage': (None, 'property_usage_en', 'property_usage_ar'),
        'reg_type': ('reg_type_id', 'reg_type_en', 'reg_type_ar'),
        'rooms': (None, 'rooms_en', 'rooms_ar'),
        'has_parking': ('has_parking', None, None),
        'procedure_group': ('procedure_id', 'trans_group_id', None),  # which group each procedure sits in
    },
    'rent_contracts': {
        'contract_reg_type': ('contract_reg_type_id', 'contract_reg_type_en', 'contract_reg_type_ar'),
        'ejari_bus_property_type': ('ejari_bus_property_type_id', 'ejari_bus_property_type_en', 'ejari_bus_property_type_ar'),
        'ejari_property_type': ('ejari_property_type_id', 'ejari_property_type_en', 'ejari_property_type_ar'),
        'ejari_property_sub_type': ('ejari_property_sub_type_id', 'ejari_property_sub_type_en', 'ejari_property_sub_type_ar'),
        'property_usage': (None, 'property_usage_en', 'property_usage_ar'),
        'tenant_type': ('tenant_type_id', 'tenant_type_en', 'tenant_type_ar'),
        'is_free_hold': ('is_free_hold', None, None),
    },
    'units': {
        'property_type': ('property_type_id', 'property_type_en', 'property_type_ar'),
        'property_sub_type': ('property_sub_type_id', 'property_sub_type_en', 'property_sub_type_ar'),
        'rooms': ('rooms', 'rooms_en', 'rooms_ar'),
        'land_type': ('land_type_id', 'land_type_en', 'land_type_ar'),
        'parking_allocation_type': ('parking_allocation_type', 'parking_allocation_type_en', 'parking_allocation_type_ar'),
        'is_free_hold': ('is_free_hold', None, None),
    },
    'buildings': {
        'property_type': ('property_type_id', 'property_type_en', 'property_type_ar'),
        'property_sub_type': ('property_sub_type_id', 'property_sub_type_en', 'property_sub_type_ar'),
        'rooms': ('rooms', 'rooms_en', 'rooms_ar'),
        'land_type': ('land_type_id', 'land_type_en', 'land_type_ar'),
        'is_free_hold': ('is_free_hold', None, None),
    },
    'land_registry': {
        'property_type': ('property_type_id', 'property_type_en', 'property_type_ar'),
        'property_sub_type': ('property_sub_type_id', 'property_sub_type_en', 'property_sub_type_ar'),
        'land_type': ('land_type_id', 'land_type_en', 'land_type_ar'),
        'is_free_hold': ('is_free_hold', None, None),
    },
    'valuation': {
        'procedure': ('procedure_id', 'procedure_name_en', 'procedure_name_ar'),
        'property_type': ('property_type_id', 'property_type_en', 'property_type_ar'),
        'property_sub_type': ('property_sub_type_id', 'property_sub_type_en', 'property_sub_type_ar'),
        'valuation_status': (None, 'row_status_code', None),
    },
    'projects': {
        'project_status': (None, 'project_status', 'project_status_ar'),
        'project_classification': ('project_classification_id', None, 'project_classification_ar'),
        'project_type': ('project_type_id', None, 'project_type_ar'),
        'zoning_authority': ('zoning_authority_id', 'zoning_authority_en', 'zoning_authority_ar'),
    },
    'oa_service_charges': {
        'service_category': ('service_category_id', 'service_category_name_en', 'service_category_name_ar'),
        'service_charge_usage': ('usage_id', 'usage_name_en', 'usage_name_ar'),
    },
    'building_usages_lookup': {
        'dm_building_usage': ('usage_id', 'usage_description_english', 'usage_description_arabic'),
    },
}
# the date that gives first/last year of a code
YEAR_COL = {'transactions': 'instance_date', 'rent_contracts': 'contract_start_date', 'units': 'creation_date',
            'buildings': 'creation_date', 'valuation': 'instance_date', 'projects': 'project_start_date',
            'oa_service_charges': 'budget_year'}
# columns checked for uniqueness (alone or together)
KEYS = {'transactions': [['transaction_id']], 'rent_contracts': [['contract_id'], ['contract_id', 'line_number']],
        'units': [['property_id']], 'buildings': [['property_id']], 'land_registry': [['property_id']],
        'projects': [['project_id'], ['project_number']], 'lkp_areas': [['area_id']],
        'valuation': [['procedure_number', 'procedure_year']],
        'residential_sale_index': [['first_date_of_month']],
        'oa_service_charges': [['budget_year', 'property_group_id', 'usage_id', 'service_category_id']],
        'building_usages_lookup': [['usage_id']]}
FILES = list(CODES) + ['lkp_areas', 'residential_sale_index']

PATTERNS = [
    ('integer', re.compile(r'-?\d+\Z')),
    ('decimal', re.compile(r'-?\d+\.\d+\Z')),
    ('date', re.compile(r'\d{4}-\d{2}-\d{2}\Z')),
    ('datetime_T_Z', re.compile(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z\Z')),
    ('datetime_space_ms', re.compile(r'\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d{3}\Z')),
    ('datetime_space', re.compile(r'\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\Z')),
]

def parts(folder, name):
    fs = sorted(glob.glob(os.path.join(folder, name + '_[0-9][0-9][0-9][0-9]-*.csv*')))
    if not fs: return []
    # keep only the newest export (several downloads of one file may sit in the folder)
    stamp = lambda p: os.path.basename(p)[len(name) + 1:len(name) + 20]
    newest = max(stamp(p) for p in fs)
    return [p for p in fs if stamp(p) == newest]

def opener(p):
    return gzip.open(p, 'rt', encoding='utf-8', newline='') if p.endswith('.gz') else open(p, encoding='utf-8', newline='')

def year_of(v):
    return int(v[:4]) if len(v) >= 4 and v[:4].isdigit() else None

def profile(folder, name):
    fs = parts(folder, name)
    if not fs: return None
    header = None; rows = 0; bad = []
    empties = None; pats = None; maxlen = None; samples = None; distinct = None
    codes = {k: collections.Counter() for k in CODES.get(name, {})}
    years = {k: {} for k in CODES.get(name, {})}
    keys = {tuple(k): set() for k in KEYS.get(name, [])}; dup = {tuple(k): 0 for k in KEYS.get(name, [])}
    for p in fs:
        with opener(p) as fh:
            r = csv.reader(fh)
            h = next(r)
            if header is None:
                header = h; n = len(h); ix = {c: i for i, c in enumerate(h)}
                empties = [0] * n; pats = [set() for _ in range(n)]; maxlen = [0] * n
                samples = [None] * n; distinct = [set() for _ in range(n)]
                open_pats = [list(PATTERNS) for _ in range(n)]
                cspec = {k: tuple(ix.get(c) if c else None for c in v) for k, v in CODES.get(name, {}).items()}
                yi = ix.get(YEAR_COL.get(name, ''), None)
                kix = {k: [ix[c] for c in k] for k in keys}
            elif h != header:
                raise SystemExit(f'{p}: header differs from the first part')
            for row in r:
                rows += 1
                if len(row) != n:
                    bad.append({'part': os.path.basename(p), 'row': rows, 'fields': len(row)}); continue
                for i, v in enumerate(row):
                    if v == '': empties[i] += 1; continue
                    if len(v) > maxlen[i]: maxlen[i] = len(v)
                    if samples[i] is None: samples[i] = v
                    d = distinct[i]
                    if d is not None:
                        d.add(v)
                        if len(d) > 300: distinct[i] = None
                    op = open_pats[i]
                    if op:
                        for t in op:
                            if t[1].match(v): pats[i].add(t[0]); break
                        else:
                            pats[i].add('text'); open_pats[i] = None
                    elif 'text' not in pats[i]:
                        pats[i].add('text')
                y = year_of(row[yi]) if yi is not None else None
                for k, (a, b, c) in cspec.items():
                    t = (row[a] if a is not None else None, row[b] if b is not None else None, row[c] if c is not None else None)
                    codes[k][t] += 1
                    if y is not None:
                        lo_hi = years[k].get(t)
                        if lo_hi is None: years[k][t] = [y, y]
                        else:
                            if y < lo_hi[0]: lo_hi[0] = y
                            if y > lo_hi[1]: lo_hi[1] = y
                for k, idx in kix.items():
                    s = keys[k]
                    if s is None: continue
                    val = '\x1f'.join(row[i] for i in idx)
                    hv = hashlib.blake2b(val.encode(), digest_size=8).digest()
                    if hv in s: dup[k] += 1
                    else: s.add(hv)
    cols = []
    for i, c in enumerate(header):
        cols.append({'name': c, 'empty': empties[i], 'patterns': sorted(pats[i]), 'maxlen': maxlen[i],
                     'sample': samples[i], 'distinct': (sorted(distinct[i]) if distinct[i] is not None else None)})
    return {'file': name, 'parts': [os.path.basename(p) for p in fs], 'rows': rows, 'bad_rows': bad, 'columns': cols,
            'keys': [{'columns': list(k), 'duplicates': dup[k], 'unique': dup[k] == 0} for k in keys],
            'codes': {k: [{'id': t[0], 'en': t[1], 'ar': t[2], 'rows': cnt,
                           'first_year': years[k].get(t, [None, None])[0], 'last_year': years[k].get(t, [None, None])[1]}
                          for t, cnt in sorted(codes[k].items(), key=lambda x: -x[1])] for k in codes}}

def main():
    folder, out = sys.argv[1], sys.argv[2]
    only = sys.argv[3:] or FILES
    res = json.load(open(out)) if os.path.exists(out) else {}
    for name in only:
        print('reading', name, flush=True)
        p = profile(folder, name)
        if p is None: print('  no file for', name); continue
        res[name] = p
        print(f"  {p['rows']:,} rows, {len(p['columns'])} columns", flush=True)
        json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
