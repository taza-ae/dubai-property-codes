#!/usr/bin/env python3
"""Build codes/dm_community.csv: the Dubai Municipality community numbers and where each one is used.

Standard library only. Files may be plain or .gz, as the portal gives them.

    python3 tools/build_dm_communities.py \
        --lkp-areas      lkp_areas_*.csv.gz \
        --dm-map         community_*.kml.gz \
        --dm-buildings   building_summary_information_*.csv.gz \
        --dm-permits     building_permits_*.csv.gz \
        --rta-parking    number_of_parking_spaces_per_zone_*.csv.gz \
        --dsc-population population_by_community.csv \
        --out codes/dm_community.csv

Every option except --out takes one or more files (parts of one dataset). The community number is read from:
  lkp_areas            municipality_number (0 = none)
  dm-map               COMM_NUM of each community shape
  dm-buildings         community_no
  dm-permits           the first three digits of parcel_id (checked against dm-buildings, where it always holds)
  rta-parking          community_num
  dsc-population       the first column of each row whose first cell is a number

With --check-dld-parcels units_*.csv.gz buildings_*.csv.gz land_registry_*.csv.gz the script also reports how many
DLD rows have a parcel_id whose first three digits are the municipality_number of their area_id.
"""
import argparse, collections, csv, gzip, io, re, sys

HEADER = ["community_no", "sector", "name_en", "name_ar", "name_source", "dld_area_id", "dld_area_name_en",
          "dld_area_name_ar", "in_dm_map", "rows_dm_buildings", "rows_dm_building_permits", "rta_parking_area",
          "in_dsc_population", "note"]


def opener(path):
    return gzip.open(path, "rt", encoding="utf-8-sig", newline="") if path.endswith(".gz") else \
        open(path, encoding="utf-8-sig", newline="")


def rows(paths):
    for p in paths:
        with opener(p) as fh:
            yield from csv.DictReader(fh)


def num(v):
    """'459.00' -> '459'; '' or non-numbers -> ''."""
    v = (v or "").strip()
    m = re.fullmatch(r"(\d+)(?:\.0+)?", v)
    return str(int(m.group(1))) if m else ""


def clean(s):
    return re.sub(r"[‎‏‪-‮﻿]", "", (s or "")).strip()


ORD = {w: i for i, w in enumerate("first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth "
                                    "thirteenth fourteenth fifteenth".split(), 1)}


def ordinals(name):
    """The numbers a name carries, as digits or English ordinal words: 'AL YUFRAH 2' -> (2,), 'Al Barsha First' -> (1,)."""
    words = re.findall(r"[a-z]+|\d+", name.lower())
    return tuple(int(w) if w.isdigit() else ORD[w] for w in words if w.isdigit() or w in ORD)


def read_map(paths):
    out = {}
    for p in paths:
        with opener(p) as fh:
            text = fh.read()
        for pm in re.findall(r"<Placemark.*?</Placemark>", text, flags=re.S):
            f = dict(re.findall(r'<SimpleData name="([A-Za-z_]+)">([^<]*)</SimpleData>', pm))
            no = num(f.get("COMM_NUM"))
            if no:
                out.setdefault(no, (clean(f.get("CNAME_E")), clean(f.get("CNAME_A"))))
    return out


def main(a):
    lkp = {}
    for r in rows(a.lkp_areas):
        no = num(r["municipality_number"])
        if no and no != "0":
            if no in lkp:
                sys.exit(f"municipality_number {no} is given to two DLD areas: stop and look")
            lkp[no] = (num(r["area_id"]), clean(r["name_en"]), clean(r["name_ar"]))

    dm_map = read_map(a.dm_map)

    b_rows, b_names = collections.Counter(), collections.defaultdict(collections.Counter)
    for r in rows(a.dm_buildings):
        no = num(r["community_no"])
        if not no:
            continue
        b_rows[no] += 1
        en, ar = clean(r["community_name_english"]), clean(r["community_name_arabic"])
        if en and not en.isdigit():
            b_names[no][(en, ar)] += 1
        p = num(r["parcel_id"])
        if len(p) >= 7 and p[:3] != no:
            sys.exit(f"parcel {p} filed under community {no}: the parcel rule no longer holds")

    permits = collections.Counter()
    for r in rows(a.dm_permits):
        p = num(r["parcel_id"])
        if len(p) >= 7:
            permits[p[:3]] += 1

    parking, park_names = {}, {}
    for r in rows(a.rta_parking):
        no = num(r["community_num"])
        if no:
            parking[no] = clean(r["parking_area"])
            park_names[no] = (clean(r["community_name_en"]), clean(r["community_name_ar"]))

    dsc = set()
    for p in a.dsc_population:
        with opener(p) as fh:
            for line in csv.reader(l for l in fh if not l.startswith("#")):
                if line and num(line[0]):
                    dsc.add(num(line[0]))

    # a community number is one that the Municipality's own files use; other files only add flags to it
    nos = set(dm_map) | set(b_rows) | set(lkp) | set(parking) | dsc
    out = []
    for no in sorted(nos, key=int):
        if no in dm_map:
            (en, ar), src = dm_map[no], "dm_community_map"
        elif b_names.get(no):
            (en, ar), src = b_names[no].most_common(1)[0][0], "dm_buildings"
        elif no in park_names:
            (en, ar), src = park_names[no], "rta_parking"
        else:
            en, ar, src = "", "", ""
        notes = []
        if len(no) != 3:
            notes.append("not a three-digit number")
        if no not in dm_map and no in lkp:
            notes.append("no shape in the community map")
        if not src:
            notes.append("no file gives it a name")
        if en.lower() == "non registered parcel":
            notes.append("the building register files parcels not yet registered under this number")
        if en and no in lkp and ordinals(en) and ordinals(lkp[no][1]) and ordinals(en) != ordinals(lkp[no][1]):
            notes.append("the Municipality and DLD names carry different numbers")
        area = lkp.get(no, ("", "", ""))
        out.append([no, no[0] if len(no) == 3 else "", en, ar, src, *area,
                    int(no in dm_map), b_rows.get(no) or "", permits.get(no) or "", parking.get(no, ""),
                    int(no in dsc), "; ".join(notes)])

    stray = sorted(set(permits) - nos, key=int)
    with open(a.out, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(HEADER)
        w.writerows(out)
    if a.check_dld_parcels:
        to_no = {v[0]: k for k, v in lkp.items()}
        tally, odd = collections.Counter(), collections.Counter()
        for r in rows(a.check_dld_parcels):
            p, no = num(r.get("parcel_id")), to_no.get(num(r.get("area_id")))
            if not p:
                tally["no parcel_id"] += 1
            elif not no:
                tally["area without a municipality number"] += 1
            elif len(p) >= 7 and p[:3] == no:
                tally["prefix = municipality number"] += 1
            else:
                tally["prefix differs"] += 1
                odd[(num(r.get("area_id")), no, p[:3])] += 1
        print("DLD parcel check:", dict(tally), "most common differences (area_id, number, prefix):", odd.most_common(5))

    print(f"{len(out)} community numbers written to {a.out}; "
          f"{sum(1 for r in out if r[5])} linked to a DLD area; "
          f"{sum(permits[s] for s in stray)} permit rows under {len(stray)} parcel prefixes no Municipality file names")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for o in ("lkp-areas", "dm-map", "dm-buildings", "dm-permits", "rta-parking", "dsc-population"):
        ap.add_argument("--" + o, nargs="+", required=True)
    ap.add_argument("--check-dld-parcels", nargs="*", default=[])
    ap.add_argument("--out", required=True)
    main(ap.parse_args())
