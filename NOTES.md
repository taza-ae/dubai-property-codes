# Notes: judgement calls and what to watch for

Everything in `codes/` is read from the files as published. This page explains the few columns we added and lists what
we found in the files that can trip up a count. Row counts are from the release named in [`CHANGELOG.md`](CHANGELOG.md).

## The columns we added

### `procedure.csv`: `family`, `right`, `step`, `is_sale_price`

Each value follows from the official English and Arabic label of the procedure, nothing else.

| Column | Values | How it is read from the label |
|---|---|---|
| `family` | `sale`, `mortgage`, `gift`, `lease_to_own`, `lease_finance`, `usufruct_registration`, `valuation` | Sell / بيع → `sale`; Mortgage / رهن → `mortgage`; Grant / هبة → `gift`; Lease to Own / إيجارة تنتهى بالتملك → `lease_to_own`; Lease Finance / اجارة تمويلية → `lease_finance`; Development Registration / تسجيل حق منفعة (the first registration of a right, not a sale between two parties) → `usufruct_registration` |
| `right` | `ownership`, `usufruct` | Where the English label says "Development", the Arabic says حق منفعة: a right of usufruct (a long lease), not ownership. All other procedures are on ownership |
| `step` | `final`, `pre_registration`, `delayed`, `modification`, `transfer` | "Pre registration" / تسجيل مبدئى (the off-plan stage) → `pre_registration`; "Delayed" → `delayed`; "Modify" / تعديل → `modification`; "Transfer" / تحويل → `transfer`; the rest → `final` |
| `is_sale_price` | `1`, `0` | `1` where `family` is `sale`: `actual_worth` is a price agreed between a seller and a buyer. `0` for everything else |

`trans_group_id` gives the group (1 Sales, 2 Mortgages, 3 Gifts) each procedure is filed under in the transactions file.

What `is_sale_price` does not tell you: whether the sale was at market terms (sales between relatives or companies of
one group are registered the same way), or whether one row is one flat (a sale of several units can be one row).
Those need the records themselves.

### `rooms.csv` and `ejari_property_sub_type.csv`: `bedrooms`

So that sales and rents can be compared by size, both lists get a `bedrooms` number taken from the English label:
`Studio` → 0; `1 B/R`, `1bed room+Hall`, `2 bed rooms+hall` and the like → the number in the label; `1 B/R + Study` and
`2 bed rooms+hall+Maids Room` → the number of bedrooms, without the study or the maid's room. Labels that name no flat
size (`Penthouse`, `Duplex`, `Single Room`, `Room`, `2 + Terrace`, shops, offices) are left empty.

## What to watch for in the files

1. **Lease-to-own registrations appear twice.** Procedures 107, 110, 361, 371, 715 and 814 are filed under both Sales and
   Mortgages with almost the same counts (110: 29,924 and 29,921 rows; 361: 1,089 and 1,089). One registration is
   written once in each group: count one of them.
2. **`actual_worth` is filled for every procedure**, gifts and mortgages included. It is a sale price only where
   `is_sale_price` is 1; for a mortgage it is the amount of the mortgage.
3. **Dates in the Hijri calendar.** A few transaction dates carry years such as 1416 and 1417 (Hijri years, about 1995–96),
   and some rent contracts start in years far ahead (up to 2205). See [Dates](#dates) below for the counts.
4. **A rent contract has several rows.** `contract_id` repeats once per property of the contract; the unique key is
   `contract_id` + `line_number`. 1,784,087 rows of the rent file repeat a contract id.
5. **Two malformed rows in `units`.** Two rows have 45 fields where the header has 47 (one in part 0002, one in part
   0003). A strict CSV reader stops there; the profile skips and counts them.
6. **One id, two labels.** Property type 1 is `أرض` in the transactions file and `ارض` in land registry and valuation.
   In `units`, the `rooms` id is not a key: id 22 is both `PENTHOUSE` and `Parking`, id 26 both `Studio` and
   `Counter Printing`. Join rooms on the label, not on the id. The `rooms` ids of the "+hall" labels in `units` are the
   ids of `ejari_property_sub_type`.
7. **One label, several ids.** In `property_sub_type`, `Warehouse` is 11, 70 and 108; `Hospital` 9, 72 and 105;
   `Clinic` 13, 71 and 106 (105 and 106 with a trailing space). Group by label if you want one bar per kind.
8. **Two spellings of Studio**: `استوديو` (transactions, and units id 26) and `أستوديو` (units id 11 and Ejari).
9. **Arabic labels that are not Arabic.** Some lists carry the English text in the Arabic column (land types 7–18 and most
   service-charge usages from 8 up); three service-charge usages lost their Arabic to question marks (`???? ??????`); a few
   labels are cut short or swapped. Each case is marked in the `note` column. We keep the strings as published; fix them
   in your own copy if you need clean labels.
10. **Raw status values.** Project status `FRIEZED` is kept as found (frozen). One project has status `PENDING` with the
    English word `UNDER_CANCELLATION` in the Arabic column.
11. **Leading and trailing spaces** in some labels (`Management Services `, ` سكني`). Strip before you compare.
12. **Empty codes.** Many rows have no sub-type, no rooms or no tenant type; each list has a row with empty labels that
    counts them, so that the counts of a list add up to the rows of the file.

### Dates

| File and date column | Rows | Year before 1900 (Hijri) | Year after 2027 | Empty |
|---|---|---|---|---|
| `transactions.instance_date` | 1,827,117 | 4 | 0 | 0 |
| `rent_contracts.contract_start_date` | 10,778,535 | 0 | 375 | 0 |

### Formats

- Dates are `yyyy-mm-dd`, although the portal's catalogue gives `dd-mm-yyyy` for `instance_date` and
  `contract_start_date`.
- `load_timestamp` comes in two formats: `2026-12-01T15:57:31.000Z` in transactions, rent contracts and units, and
  `2026-12-01 15:09:02.000` in the other files. The schemas give the exact format of each.
- Some ids are written as decimals (`459.00` in `lkp_areas.area_id`, `2.00` in `building_usages_lookup.usage_id`).
  In `codes/` every whole-number id is written without decimals.
- Areas in the DLD files are square metres (`actual_area`, `procedure_area`, `meter_sale_price` is AED per sq m); the
  service-charge file is in AED per square foot. The schemas carry a `unit` for each such column.

### The portal's catalogue

The column descriptions in `schema/` are copied from the portal's catalogue word for word, errors included. The ones we
noticed: `trans_group_en` is described as "in arabic"; `master_project_en` and `master_project_ar` are described as the
"master developer name", with English and Arabic swapped, while the columns hold master project names.

## Dubai Municipality community numbers

`codes/dm_community.csv` is built by `tools/build_dm_communities.py`. It takes every community number that the DLD area
list, the Municipality's community map, building register and building permits, the RTA parking zones or the Dubai
Statistics Center population table uses.

| Column | Meaning |
|---|---|
| `community_no` | The Municipality's community number |
| `sector` | Its first digit |
| `name_en`, `name_ar` | The Municipality's name, as published: from the community map (`CNAME_E`, `CNAME_A`); where the map has no shape for the number, the most frequent name in the building register |
| `name_source` | `dm_community_map` or `dm_buildings`; empty where no file names the number |
| `dld_area_id`, `dld_area_name_en`, `dld_area_name_ar` | The DLD area whose `municipality_number` is this number |
| `in_dm_map` | 1 if the community map has a shape for it |
| `rows_dm_buildings` | Rows of the DM building summary with this `community_no` |
| `rows_dm_building_permits` | Rows of the DM building permits whose `parcel_id` starts with this number |
| `rta_parking_area` | The RTA parking area of this number (`AREA 365`), if RTA lists one |
| `in_dsc_population` | 1 if the DSC population table has the number (communities with 3,000+ residents in 2025) |
| `note` | What we noticed |

How the links were checked on this edition:

- **DLD area ↔ community number is one to one.** No two DLD areas share a `municipality_number`; the script stops if
  that changes. 69 DLD areas have `0` (no number), and none of their rows in units, buildings or land registry has a
  `parcel_id`.
- **Parcel id → community number.** In the DLD files the first three digits of `parcel_id` equal the area's
  `municipality_number` in 2,805,075 rows; 213 differ, all in four areas: area 398 (number 711) has 122 parcels
  starting 712; area 445 (591) has 54 starting 592; area 484 (626) has 36 starting 632; area 396 (281) has one
  starting 287. 129,485 rows have no parcel id. In the Municipality's building register every 7- and 8-digit parcel
  id starts with its `community_no` (536,945 of 536,946 rows; the last has a 6-digit id). Permits carry no community
  column, so they are counted by this prefix; 11 permit rows have a prefix that no file names.
- **RTA parking.** The RTA file gives `community_num` and `parking_area` (`AREA 365`) side by side; zone codes on the
  street, such as 365C, are that number and a tariff letter.

What to watch for:

1. **Names differ between agencies.** The DLD and Municipality names of one number are often spelt differently
   (Al Goze / AL QOUZ, Um Suqaim / UMM SUQEIM), and once they carry different numbers: 919 is Al Yufrah 4 for DLD and
   AL YUFRAH 2 on the Municipality's map, while the building register also files 916 as AL YUFRAH 2. Join on the number,
   not the name.
2. **302** is "Island 2" in the DLD list and JUMEIRA BAY on the Municipality's map; **101** is Palm Deira / NAKHLAT DEIRA.
3. **888** is "Non registered parcel" in the building register (14,238 rows), while the DLD list gives 888 to Universe
   Islands.
4. **Numbers without a shape.** Eight numbers in the DLD list (301, 451, 500, 600, 888, 900, 916, 918) have no shape in
   the community map of this edition; five of them get a name from the building register (for 888 that name is
   "Non registered parcel").
5. **Numbers without a name.** Ten numbers have no name in any file: 236, 237, 301, 341, 451, 500, 630, 700, 799, 800.
   Most are used only by a handful of buildings and permits.
6. **Two Ras Al Khor.** Both 411 and 413 are named RAS AL KHOR: 413 on the map, 411 only in the building register.
   Only 413 is in the DLD list. 411 and 414 (AL KHAIRAN FIRST) have no DLD area and no shape on the map.
