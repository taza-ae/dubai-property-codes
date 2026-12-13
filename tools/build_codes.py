#!/usr/bin/env python3
"""Turn the profile written by profile_files.py into codes/*.csv, schema/*.json and datapackage.json.

Usage:
    python3 tools/build_codes.py profile.json CATALOGUE.csv.gz [OUT_DIR]

CATALOGUE is the portal's own data catalogue (dataset dubai_pulse_data_catalog_open); the column descriptions in
schema/*.json are taken from it word for word. Standard library only. Files are written only when they change.
"""
import csv, gzip, io, json, os, re, sys, collections

ARABIC = re.compile('[؀-ۿ]')
LISTS = {  # list name -> (title, registers it is read from, in order)
    'trans_group': ('Transaction group', ['transactions']),
    'procedure': ('Procedure (transaction type)', ['transactions', 'valuation']),
    'property_type': ('Property type', ['transactions', 'units', 'buildings', 'land_registry', 'valuation']),
    'property_sub_type': ('Property sub-type', ['transactions', 'units', 'buildings', 'land_registry', 'valuation']),
    'property_usage': ('Property usage', ['transactions', 'rent_contracts']),
    'reg_type': ('Registration type (off-plan or existing)', ['transactions']),
    'rooms': ('Rooms', ['transactions', 'units', 'buildings']),
    'land_type': ('Land type (zoning)', ['units', 'buildings', 'land_registry']),
    'parking_allocation_type': ('Parking allocation type', ['units']),
    'contract_reg_type': ('Rent contract registration type (new or renewal)', ['rent_contracts']),
    'ejari_bus_property_type': ('Ejari business property type', ['rent_contracts']),
    'ejari_property_type': ('Ejari property type', ['rent_contracts']),
    'ejari_property_sub_type': ('Ejari property sub-type', ['rent_contracts']),
    'tenant_type': ('Tenant type', ['rent_contracts']),
    'project_status': ('Project status', ['projects']),
    'project_classification': ('Project classification', ['projects']),
    'project_type': ('Project type', ['projects']),
    'zoning_authority': ('Zoning authority', ['projects']),
    'valuation_status': ('Valuation status', ['valuation']),
    'service_category': ('Service-charge category', ['oa_service_charges']),
    'service_charge_usage': ('Service-charge usage', ['oa_service_charges']),
    'dm_building_usage': ('Dubai Municipality building usage', ['building_usages_lookup']),
}
FLAG_LISTS = {'has_parking': 'transactions', 'is_free_hold': ['rent_contracts', 'units', 'buildings', 'land_registry']}
DATED = {'transactions', 'rent_contracts', 'units', 'buildings', 'valuation', 'projects', 'oa_service_charges'}

# Helper columns. Every value below follows from the official label of the code; the reasons are in NOTES.md.
# procedure_id -> (family, right, step, is_sale_price)
PROCEDURE = {
    '11': ('sale', 'ownership', 'final', 1), '102': ('sale', 'ownership', 'pre_registration', 1),
    '41': ('sale', 'ownership', 'delayed', 1), '460': ('sale', 'ownership', 'final', 1),
    '4': ('sale', 'ownership', 'final', 1),
    '45': ('sale', 'usufruct', 'final', 1), '852': ('sale', 'usufruct', 'pre_registration', 1),
    '93': ('sale', 'usufruct', 'delayed', 1),
    '133': ('usufruct_registration', 'usufruct', 'final', 0), '851': ('usufruct_registration', 'usufruct', 'pre_registration', 0),
    '95': ('usufruct_registration', 'usufruct', 'delayed', 0), '150': ('usufruct_registration', 'usufruct', 'final', 0),
    '371': ('usufruct_registration', 'usufruct', 'final', 0), '372': ('usufruct_registration', 'usufruct', 'modification', 0),
    '13': ('mortgage', 'ownership', 'final', 0), '14': ('mortgage', 'ownership', 'modification', 0),
    '190': ('mortgage', 'ownership', 'delayed', 0), '105': ('mortgage', 'ownership', 'pre_registration', 0),
    '44': ('mortgage', 'ownership', 'transfer', 0), '43': ('mortgage', 'ownership', 'final', 0),
    '49': ('mortgage', 'ownership', 'modification', 0), '101': ('mortgage', 'ownership', 'pre_registration', 0),
    '191': ('mortgage', 'ownership', 'modification', 0), '113': ('mortgage', 'ownership', 'transfer', 0),
    '108': ('mortgage', 'ownership', 'modification', 0), '135': ('mortgage', 'ownership', 'modification', 0),
    '60': ('mortgage', 'ownership', 'delayed', 0), '111': ('mortgage', 'ownership', 'transfer', 0),
    '39': ('mortgage', 'usufruct', 'final', 0), '56': ('mortgage', 'usufruct', 'modification', 0),
    '151': ('mortgage', 'usufruct', 'final', 0), '861': ('mortgage', 'usufruct', 'pre_registration', 0),
    '152': ('mortgage', 'usufruct', 'modification', 0), '57': ('mortgage', 'usufruct', 'transfer', 0),
    '9': ('gift', 'ownership', 'final', 0), '120': ('gift', 'ownership', 'pre_registration', 0),
    '219': ('gift', 'ownership', 'delayed', 0), '59': ('gift', 'usufruct', 'final', 0),
    '110': ('lease_to_own', 'ownership', 'final', 0), '107': ('lease_to_own', 'ownership', 'pre_registration', 0),
    '361': ('lease_to_own', 'ownership', 'delayed', 0), '37': ('lease_to_own', 'ownership', 'transfer', 0),
    '715': ('lease_to_own', 'ownership', 'delayed', 0), '814': ('lease_to_own', 'usufruct', 'final', 0),
    '32': ('lease_to_own', 'ownership', 'modification', 0), '103': ('lease_to_own', 'ownership', 'transfer', 0),
    '815': ('lease_to_own', 'usufruct', 'modification', 0), '363': ('lease_to_own', 'ownership', 'transfer', 0),
    '362': ('lease_to_own', 'ownership', 'modification', 0), '716': ('lease_to_own', 'ownership', 'modification', 0),
    '810': ('lease_finance', 'ownership', 'final', 0), '811': ('lease_finance', 'ownership', 'modification', 0),
    '24': ('valuation', '', 'final', 0),
}

# Hand-checked notes on single labels, added to the automatic ones: (list, id, English label) -> note
KNOWN = {
    ('property_usage', '', 'Other'): 'the Arabic label reads "million" (مليون), not "other"',
    ('property_usage', '', 'أخرى'): 'English and Arabic labels are swapped: this is "Other" (أخرى)',
    ('service_category', '14', 'Fire Related Provisions'): 'the Arabic label reads "master community", not fire provisions',
    ('rooms', '106229782', 'Warehouse with a mezzanine'): 'the Arabic label is cut short',
    ('rooms', '137235566', 'Coffe shop,Fast Food'): 'the Arabic label is cut short',
    ('rooms', '106231550', 'WorkShop with a mezzanine'): 'the Arabic label does not match the English one',
    ('ejari_property_sub_type', '106229782', 'Warehouse with a mezzanine'): 'the Arabic label is cut short',
    ('ejari_property_sub_type', '137235566', 'Coffe shop,Fast Food'): 'the Arabic label is cut short',
    ('ejari_property_sub_type', '106231550', 'WorkShop with a mezzanine'): 'the Arabic label does not match the English one',
    ('dm_building_usage', '3', 'Resedential'): 'English label misspelt in the file (Residential)',
}

def bedrooms(label):
    """Bedrooms from a rooms label of the DLD files or an Ejari sub-type label; '' when the label names no flat size."""
    if label is None: return ''
    s = label.strip().lower()
    if s in ('studio', 'studio flat'): return '0'
    m = re.match(r'^(\d+)\s*(b/r|br|bed ?rooms?|bedrooms?)\b', s)
    if m: return m.group(1)
    words = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10}
    m = re.match(r'^(one|two|three|four|five|six|seven|eight|nine|ten)\s+(bed ?rooms?|bedrooms?|b/r)\b', s)
    if m: return str(words[m.group(1)])
    return ''

def norm_id(v):
    if v is None: return ''
    m = re.fullmatch(r'(-?\d+)\.0+', v)
    return m.group(1) if m else v

def write_if_changed(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    b = data.encode('utf-8') if isinstance(data, str) else data
    if os.path.exists(path) and open(path, 'rb').read() == b: return False
    open(path, 'wb').write(b); return True

def to_csv(header, rows):
    buf = io.StringIO(); w = csv.writer(buf, lineterminator='\n'); w.writerow(header); w.writerows(rows); return buf.getvalue()

def label_notes(en, ar, ids_for_label, labels_for_id):
    n = []
    if en == '' and ar == '': n.append('empty in the file')
    if en and ARABIC.search(en): n.append('English label is in Arabic script')
    if ar and '?' in ar and not ARABIC.search(ar): n.append('Arabic label lost to question marks in the file')
    elif ar and not ARABIC.search(ar): n.append('Arabic label is not in Arabic script')
    for v, which in ((en, 'English'), (ar, 'Arabic')):
        if v and v != v.strip(): n.append(f'{which} label has leading or trailing spaces')
    if labels_for_id > 1: n.append(f'id appears with {labels_for_id} different labels')
    if ids_for_label > 1: n.append(f'same English label under {ids_for_label} ids')
    return '; '.join(n)

def build_lists(prof, out):
    written = {}
    for name, (title, regs) in LISTS.items():
        agg = collections.OrderedDict()
        have_id = have_en = have_ar = False
        # registers that carry an id go first; a register without one joins the row with the same labels and an id
        # when there is exactly one such row
        with_id = [r for r in regs if prof.get(r) and name in prof[r]['codes'] and any(c['id'] is not None for c in prof[r]['codes'][name])]
        for reg in with_id + [r for r in regs if r not in with_id]:
            p = prof.get(reg)
            if not p or name not in p['codes']: continue
            for c in p['codes'][name]:
                cid, en, ar = norm_id(c['id']), c['en'], c['ar']
                have_id |= c['id'] is not None; have_en |= en is not None; have_ar |= ar is not None
                k = (cid, en or '', ar or '')
                if c['id'] is None and (en or ar):
                    m = [x for x in agg if x[1:] == k[1:] and x[0]]
                    if len(m) == 1: k = m[0]
                a = agg.setdefault(k, {'rows': collections.Counter(), 'fy': None, 'ly': None})
                a['rows'][reg] += c['rows']
                if reg in DATED and c['first_year'] is not None:
                    a['fy'] = c['first_year'] if a['fy'] is None else min(a['fy'], c['first_year'])
                    a['ly'] = c['last_year'] if a['ly'] is None else max(a['ly'], c['last_year'])
        regs_present = [r for r in regs if prof.get(r) and name in prof[r]['codes']]
        labels_for_id = collections.Counter(k[0] for k in agg if k[0])
        ids_for_label = collections.Counter(k[1] for k in {(k[0], k[1]) for k in agg if k[1] and k[0]})
        header = (['id'] if have_id else []) + (['name_en'] if have_en else []) + (['name_ar'] if have_ar else [])
        extra = []
        if name == 'procedure': extra = ['trans_group_id', 'family', 'right', 'step', 'is_sale_price']
        if name in ('rooms', 'ejari_property_sub_type'): extra = ['bedrooms']
        header += extra + ['registers'] + [f'rows_{r}' for r in regs_present] + ['first_seen', 'last_seen', 'note']
        rows = []
        def sort_key(kv):
            k, a = kv
            return (k == ('', '', ''), int(k[0]) if re.fullmatch(r'-?\d+', k[0] or '') else 10 ** 12, k[0], k[1], k[2])
        for k, a in sorted(agg.items(), key=sort_key):
            cid, en, ar = k
            r = ([cid] if have_id else []) + ([en] if have_en else []) + ([ar] if have_ar else [])
            if name == 'procedure':
                f = PROCEDURE.get(cid)
                grp = sorted({norm_id(x['en']) for x in prof.get('transactions', {}).get('codes', {}).get('procedure_group', [])
                              if norm_id(x['id']) == cid})
                r += [';'.join(grp)] + (list(map(str, f)) if f else ['', '', '', ''])
            if name in ('rooms', 'ejari_property_sub_type'): r += [bedrooms(en)]
            r += [';'.join(x for x in regs_present if a['rows'][x])]
            r += [str(a['rows'][x]) if a['rows'][x] else '' for x in regs_present]
            r += [str(a['fy'] or ''), str(a['ly'] or '')]
            note = label_notes(en, ar, ids_for_label[en] if en else 0, labels_for_id[cid] if cid else 0)
            extra_note = KNOWN.get((name, cid, en))
            if name == 'project_status' and ar == 'UNDER_CANCELLATION': extra_note = 'the Arabic column holds an English status'
            if extra_note: note = (note + '; ' if note else '') + extra_note
            r += [note]
            rows.append(r)
        write_if_changed(os.path.join(out, 'codes', name + '.csv'), to_csv(header, rows))
        written[name] = (title, header, rows, regs_present)
    # 0/1 flags
    for name, regs in FLAG_LISTS.items():
        regs = [regs] if isinstance(regs, str) else regs
        vals = collections.OrderedDict()
        for reg in regs:
            for c in prof.get(reg, {}).get('codes', {}).get(name, []):
                vals.setdefault(norm_id(c['id']), collections.Counter())[reg] += c['rows']
        header = ['value', 'meaning'] + [f'rows_{r}' for r in regs]
        mean = {'1': 'yes', '0': 'no', '': 'empty in the file'}
        rows = [[v, mean.get(v, '')] + [str(c[r]) if c[r] else '' for r in regs] for v, c in sorted(vals.items(), key=lambda x: (x[0] == '', x[0]))]
        write_if_changed(os.path.join(out, 'codes', name + '.csv'), to_csv(header, rows))
        written[name] = (name, header, rows, regs)
    return written

# ---- schema ----
FILE_INFO = {  # file -> (portal dataset title, dataset page, issuing entity)
    'transactions': ('Real Estate Transactions', 'https://data.dubai/en/l/470061', 'Dubai Land Department'),
    'rent_contracts': ('Rent Contracts', 'https://data.dubai/en/l/468586', 'Dubai Land Department'),
    'units': ('Units', '', 'Dubai Land Department'),
    'buildings': ('Building and Property Project Records', 'https://data.dubai/en/l/459613', 'Dubai Land Department'),
    'projects': ('Projects', '', 'Dubai Land Department'),
    'land_registry': ('Land Registry', '', 'Dubai Land Department'),
    'valuation': ('Valuation', '', 'Dubai Land Department'),
    'oa_service_charges': ('Owners Association Service Charges', 'https://data.dubai/en/l/466633', 'Dubai Land Department'),
    'lkp_areas': ('Areas lookup', '', 'Dubai Land Department'),
    'residential_sale_index': ('Residential Properties Sale Index', 'https://data.dubai/en/l/468732', 'Dubai Land Department'),
    'building_usages_lookup': ('Building usages lookup', '', 'Dubai Municipality'),
}
CATALOGUE_ENTITY = {'building_usages_lookup': 'dm'}
UNITS = {  # (file, column) -> unit; areas in the DLD files are square metres, service charges AED per square foot
    'actual_area': 'sq m', 'procedure_area': 'sq m', 'built_up_area': 'sq m', 'common_area': 'sq m',
    'actual_common_area': 'sq m', 'unit_balcony_area': 'sq m',
    'actual_worth': 'AED', 'meter_sale_price': 'AED per sq m', 'rent_value': 'AED', 'meter_rent_price': 'AED per sq m',
    'annual_amount': 'AED', 'contract_amount': 'AED', 'property_total_value': 'AED', 'service_cost': 'AED per sq ft',
    'percent_completed': 'percent',
}
# columns that name people or private companies: described, never listed in codes/
# columns that name, or can name, private companies or people (Open Data Licence 2.2.4, 2.3.2): described in the
# schema, never listed in codes/. Project and building names are included because some are names of persons or firms.
PRIVATE = {'developer_name', 'master_developer_name', 'escrow_agent_name', 'management_company_name_ar',
           'management_company_name_en', 'project_name', 'project_name_ar', 'project_name_en', 'building_name_ar',
           'building_name_en', 'property_group_name_ar', 'property_group_name_en', 'project_description_ar',
           'project_description_en'}
def code_list_for(file, col):
    for name, (title, regs) in LISTS.items():
        if file not in regs: continue
        from_profile = PROFILE_CODES.get(file, {}).get(name)
        if from_profile and col in [c for c in from_profile if c]: return f'codes/{name}.csv'
    for name, regs in FLAG_LISTS.items():
        regs = [regs] if isinstance(regs, str) else regs
        if file in regs and col == name: return f'codes/{name}.csv'
    return None
PROFILE_CODES = {}

def field_type(c):
    pats = set(c['patterns'])
    if not pats: return {'type': 'string'}
    if pats <= {'integer'}: return {'type': 'integer'}
    if pats <= {'integer', 'decimal'}: return {'type': 'number'}
    if pats == {'date'}: return {'type': 'date'}
    if pats == {'datetime_T_Z'}: return {'type': 'datetime', 'format': '%Y-%m-%dT%H:%M:%S.%fZ'}
    if pats == {'datetime_space_ms'}: return {'type': 'datetime', 'format': '%Y-%m-%d %H:%M:%S.%f'}
    if pats == {'datetime_space'}: return {'type': 'datetime', 'format': '%Y-%m-%d %H:%M:%S'}
    return {'type': 'string'}

def catalogue(path):
    cat = collections.defaultdict(dict)
    with gzip.open(path, 'rt', encoding='utf-8', newline='') as fh:
        for x in csv.DictReader(fh):
            cat[(x['entity'], x['dataset'])][x['attribute_name']] = x
    return cat

def build_schemas(prof, cat, out):
    made = []
    for f, (title, url, entity) in FILE_INFO.items():
        p = prof.get(f)
        if not p: continue
        cc = cat.get((CATALOGUE_ENTITY.get(f, 'dld'), f), {})
        fields = []
        for c in p['columns']:
            fd = {'name': c['name']}
            fd.update(field_type(c))
            k = cc.get(c['name'])
            if k and k['attribute_description'].strip(): fd['description'] = k['attribute_description'].strip()
            if c['name'] in UNITS and fd['type'] in ('number', 'integer'): fd['unit'] = UNITS[c['name']]
            cl = code_list_for(f, c['name'])
            if cl: fd['codeList'] = cl
            if c['name'] in PRIVATE: fd['mayNamePrivateParties'] = True
            if c['empty'] == p['rows']: fd['emptyInExport'] = True
            if c['name'] == 'load_timestamp': fd.setdefault('description', 'time the row was loaded to the portal')
            fields.append(fd)
        sch = {'fields': fields, 'missingValues': ['']}
        for k in p['keys']:
            if k['unique']:
                sch['primaryKey'] = k['columns'] if len(k['columns']) > 1 else k['columns'][0]
                for fd in fields:
                    if fd['name'] in k['columns']: fd['constraints'] = {'required': True}
                break
        write_if_changed(os.path.join(out, 'schema', f + '.json'), json.dumps(sch, ensure_ascii=False, indent=2) + '\n')
        made.append(f)
    return made

def main():
    prof_path, cat_path = sys.argv[1], sys.argv[2]
    out = sys.argv[3] if len(sys.argv) > 3 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    prof = json.load(open(prof_path))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from profile_files import CODES
    PROFILE_CODES.update(CODES)
    lists = build_lists(prof, out)
    made = build_schemas(prof, catalogue(cat_path), out)
    # data package: the code lists as resources (their own simple schemas inferred by frictionless) + file schemas
    res = [{'name': n.replace('_', '-'), 'path': f'codes/{n}.csv', 'format': 'csv', 'encoding': 'utf-8'} for n in lists]
    dp = {'name': 'dubai-property-codes', 'title': 'Dubai property codes: DLD code lists in English and Arabic, with file schemas',
          'homepage': 'https://github.com/taza-ae/dubai-property-codes',
          'licenses': [{'name': 'Dubai Open Data Licence', 'path': 'https://data.dubai/', 'title': 'Open Data Licence of the Dubai Data portal'}],
          'sources': [{'title': 'Dubai Land Department open data on the Dubai Data portal', 'path': 'https://data.dubai/'}],
          'contributors': [{'title': 'Taza', 'path': 'https://taza.ae/', 'role': 'author'}],
          'resources': res}
    write_if_changed(os.path.join(out, 'datapackage.json'), json.dumps(dp, ensure_ascii=False, indent=2) + '\n')
    summary = {'files': {f: {'rows': prof[f]['rows'], 'parts': prof[f]['parts'], 'bad_rows': prof[f].get('bad_rows', [])} for f in made},
               'lists': {n: len(v[2]) for n, v in lists.items()}}
    print(json.dumps(summary, indent=1))

if __name__ == '__main__':
    main()
