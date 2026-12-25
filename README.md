<p align="center">
  <a href="https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=dubai-property-codes&utm_content=readme-cover"><img src="img/cover.png" alt="Dubai property codes: the code lists of the Dubai Land Department files in English and Arabic, with a schema for each file. By Taza, taza.ae." width="100%"></a>
</p>

# Dubai property codes

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25319159.svg)](https://doi.org/10.5281/zenodo.25319159)

Every code list of the Dubai Land Department (DLD) open data files, in English and Arabic: transaction groups and
procedures, property types and sub-types, Ejari property types and sub-types, usages, rooms, land types, project status,
service-charge categories and more. Each code comes with its id, its labels exactly as published, the number of rows
that carry it, and the first and last year it appears. A [Frictionless Table Schema](https://specs.frictionlessdata.io/table-schema/)
for each DLD file lets you check a fresh download before you count anything.

[Taza](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=dubai-property-codes&utm_content=readme): the best map of Dubai property, open and free, with AI chat. Open data and tools from the people who know Dubai homes best.

**[Open the map of Dubai homes](https://taza.ae/)** · [Code lists](codes/) · [Schemas](schema/) · [Notes](NOTES.md) · [Community numbers](#dubai-municipality-community-numbers) · [Field guide to the registers](https://github.com/taza-ae/dubai-open-property-data) · [Area names](https://github.com/taza-ae/dubai-area-names) · [How to credit](#how-to-credit)

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="img/what-is-registered-dark.svg"><img src="img/what-is-registered.svg" alt="Bar chart: 27% of the rows in Dubai's transactions file are not sales. Sales 1.34 million rows, mortgages 316 thousand, lease to own 73 thousand, gifts 69 thousand, first registrations 22 thousand, lease finance 8,777." width="640"></picture></p>

**Also on:** [Zenodo](https://doi.org/10.5281/zenodo.25319159) · [Hugging Face](https://huggingface.co/datasets/taza-ae/dubai-property-codes) · [Kaggle](https://www.kaggle.com/datasets/tazaae/dubai-property-codes) · [starter notebook](https://www.kaggle.com/code/tazaae/dubai-property-codes-starter-notebook)

Anyone who loads the DLD files rebuilds these lists by hand: which of some fifty procedures are sales, what
`ejari_property_sub_type_id` 11 means, how `1 B/R` in the sales file lines up with `1bed room+Hall` in the rent file.
Here they are once, read from the files themselves, with the Arabic kept byte for byte.

## Quick start

```python
import pandas as pd

base = "https://raw.githubusercontent.com/taza-ae/dubai-property-codes/main/codes/"
procedure = pd.read_csv(base + "procedure.csv", dtype={"id": "Int64"})

# keep the rows of the DLD transactions file whose price is a sale price
tx = pd.read_csv("transactions.csv")          # the file as downloaded from the Dubai Data portal
sale_ids = procedure.loc[procedure["is_sale_price"] == 1, "id"]
sales = tx[tx["procedure_id"].isin(sale_ids)]
```

```python
# compare sales and rents by size: both lists carry a bedrooms number
rooms = pd.read_csv(base + "rooms.csv")                       # rooms_en in transactions, units, buildings
ejari = pd.read_csv(base + "ejari_property_sub_type.csv")     # ejari_property_sub_type_id in rent_contracts
```

Check a download against its schema (the `.csv.gz` straight from the portal works):

```bash
pip install frictionless
frictionless validate transactions_2026-12-01_16-01-22_0001.csv.gz \
  --schema https://raw.githubusercontent.com/taza-ae/dubai-property-codes/main/schema/transactions.json
```

A new column, a renamed column, a value of the wrong type or a malformed row shows up as an error.

## The code lists

| List | What it codes | Read from | Codes |
|---|---|---|---|
| [`trans_group.csv`](codes/trans_group.csv) | Transaction group | `transactions` | 3 |
| [`procedure.csv`](codes/procedure.csv) | Procedure (transaction type) | `transactions`, `valuation` | 53 |
| [`property_type.csv`](codes/property_type.csv) | Property type | `transactions`, `units`, `buildings`, `land_registry`, `valuation` | 5 |
| [`property_sub_type.csv`](codes/property_sub_type.csv) | Property sub-type | `transactions`, `units`, `buildings`, `land_registry`, `valuation` | 85 |
| [`property_usage.csv`](codes/property_usage.csv) | Property usage | `transactions`, `rent_contracts` | 17 |
| [`reg_type.csv`](codes/reg_type.csv) | Registration type (off-plan or existing) | `transactions` | 2 |
| [`rooms.csv`](codes/rooms.csv) | Rooms | `transactions`, `units`, `buildings` | 201 |
| [`land_type.csv`](codes/land_type.csv) | Land type (zoning) | `units`, `buildings`, `land_registry` | 18 |
| [`parking_allocation_type.csv`](codes/parking_allocation_type.csv) | Parking allocation type | `units` | 3 |
| [`contract_reg_type.csv`](codes/contract_reg_type.csv) | Rent contract registration type (new or renewal) | `rent_contracts` | 2 |
| [`ejari_bus_property_type.csv`](codes/ejari_bus_property_type.csv) | Ejari business property type | `rent_contracts` | 5 |
| [`ejari_property_type.csv`](codes/ejari_property_type.csv) | Ejari property type | `rent_contracts` | 73 |
| [`ejari_property_sub_type.csv`](codes/ejari_property_sub_type.csv) | Ejari property sub-type | `rent_contracts` | 88 |
| [`tenant_type.csv`](codes/tenant_type.csv) | Tenant type | `rent_contracts` | 2 |
| [`project_status.csv`](codes/project_status.csv) | Project status | `projects` | 7 |
| [`project_classification.csv`](codes/project_classification.csv) | Project classification | `projects` | 3 |
| [`project_type.csv`](codes/project_type.csv) | Project type | `projects` | 3 |
| [`zoning_authority.csv`](codes/zoning_authority.csv) | Zoning authority | `projects` | 5 |
| [`valuation_status.csv`](codes/valuation_status.csv) | Valuation status | `valuation` | 3 |
| [`service_category.csv`](codes/service_category.csv) | Service-charge category | `oa_service_charges` | 19 |
| [`service_charge_usage.csv`](codes/service_charge_usage.csv) | Service-charge usage | `oa_service_charges` | 24 |
| [`dm_building_usage.csv`](codes/dm_building_usage.csv) | Dubai Municipality building usage | `building_usages_lookup` | 21 |
| [`dm_community.csv`](codes/dm_community.csv) | Dubai Municipality community number, and the DLD area it belongs to | `lkp_areas` and five Municipality, RTA and DSC files ([below](#dubai-municipality-community-numbers)) | 241 |

Every list has the same columns where they apply:

| Column | Meaning |
|---|---|
| `id` | The code as written in the files (whole numbers without the `.00` some files add) |
| `name_en`, `name_ar` | English and Arabic labels exactly as published, spaces and errors included |
| `registers` | The DLD files the code appears in |
| `rows_<file>` | How many rows of that file carry the code |
| `first_seen`, `last_seen` | First and last year of the file's own date (registration date, contract start, creation date) |
| `note` | What we noticed about the labels: Arabic missing or lost, one id with two labels, spaces, and so on |

Helper columns, explained in [`NOTES.md`](NOTES.md):

- `procedure.csv`: `trans_group_id`, `family` (sale, mortgage, gift, lease to own...), `right` (ownership or usufruct),
  `step` (pre-registration, delayed, modification...) and `is_sale_price`, which marks the procedures whose
  `actual_worth` is a price agreed between a seller and a buyer.
- `rooms.csv` and `ejari_property_sub_type.csv`: `bedrooms` (Studio = 0), so sales and rents can be compared by size.

Two 0/1 fields are listed too: `has_parking.csv` and `is_free_hold.csv`.

`dm_community.csv` is a different kind of list, with its own columns: see
[Dubai Municipality community numbers](#dubai-municipality-community-numbers) below.

## Dubai Municipality community numbers

Dubai Municipality numbers every community with three digits, and the **first digit is the sector**: 1xx is old Deira
(Al Ras 112, Naif 118, Al Muteena 123), 3xx runs from Bur Dubai along the coast (Al Karama 318, Business Bay 346,
Al Barsha First 373, Marsa Dubai 392), 6xx covers Nad Al Shiba, Al Barsha South and Wadi Al Safa (Al Barsha South
Fourth 681), 9xx Al Yufrah, Al Yalayis and Madinat Latifa. The same number turns up in many files that never mention
each other, so it is the one key that joins them:

| File | Column | What the number gives you |
|---|---|---|
| DLD `lkp_areas` | `municipality_number` | The DLD `area_id` of the community: 232 areas have a number, one each; 69 have `0` |
| DLD `units`, `buildings`, `land_registry` | `parcel_id` | The **first three digits of a parcel id are the community number** of its area (2,805,075 rows agree, 213 differ) |
| DM building summary and building permits | `community_no`, `parcel_id` | The same: every 7- and 8-digit parcel id in the building register starts with its `community_no` |
| DM community map (KML) | `COMM_NUM` | The community's shape: 224 numbers have one |
| RTA parking spaces per zone | `community_num`, `parking_area` | Parking zone codes such as **365C**: 365 is the community (Al Qouz Ind. Second), the letter is the tariff |
| DSC estimated population by community | community number | Population for 159 communities with 3,000+ residents |

[`codes/dm_community.csv`](codes/dm_community.csv) lists all 241 numbers found in those files: the sector, the
Municipality's English and Arabic name (from its community map, or its building register where the map has none),
the DLD area id and names, and in which of the other files the number appears, with row counts. So
`area_id` → community number → parking zone, population or permits is one join, and a DLD parcel id gives you its
community without any lookup.

```python
dm = pd.read_csv(base + "dm_community.csv", dtype={"community_no": str, "dld_area_id": "Int64"})
dm.loc[dm.community_no == "365", ["name_en", "dld_area_id", "dld_area_name_en", "rta_parking_area"]]
# AL QOUZ IND.SECOND, 372, Al Goze Industrial Second, AREA 365
```

What to watch for is in [`NOTES.md`](NOTES.md#dubai-municipality-community-numbers): 919 is Al Yufrah 4 for DLD but
AL YUFRAH 2 on the Municipality's map, 888 is "Non registered parcel" in the building register, and ten numbers have no
name in any file. Area spellings beyond the official ones are in
[dubai-area-names](https://github.com/taza-ae/dubai-area-names).

## The schemas

| File | Dataset on the portal | Columns | Rows counted | Unique key |
|---|---|---|---|---|
| [`transactions.json`](schema/transactions.json) | [Real Estate Transactions](https://data.dubai/en/l/470061) (`transactions`) | 47 | 1,827,117 | `transaction_id` |
| [`rent_contracts.json`](schema/rent_contracts.json) | [Rent Contracts](https://data.dubai/en/l/468586) (`rent_contracts`) | 41 | 10,778,535 | `contract_id` + `line_number` |
| [`units.json`](schema/units.json) | Units (`units`) | 47 | 2,407,833 | `property_id` |
| [`buildings.json`](schema/buildings.json) | [Building and Property Project Records](https://data.dubai/en/l/459613) (`buildings`) | 46 | 259,703 | `property_id` |
| [`projects.json`](schema/projects.json) | Projects (`projects`) | 38 | 3,505 | `project_id` |
| [`land_registry.json`](schema/land_registry.json) | Land Registry (`land_registry`) | 32 | 267,237 | `property_id` |
| [`valuation.json`](schema/valuation.json) | Valuation (`valuation`) | 21 | 92,145 | `procedure_number` + `procedure_year` |
| [`oa_service_charges.json`](schema/oa_service_charges.json) | [Owners Association Service Charges](https://data.dubai/en/l/466633) (`oa_service_charges`) | 20 | 169,109 | `budget_year` + `property_group_id` + `usage_id` + `service_category_id` |
| [`lkp_areas.json`](schema/lkp_areas.json) | Areas lookup (`lkp_areas`) | 5 | 301 | `area_id` |
| [`residential_sale_index.json`](schema/residential_sale_index.json) | [Residential Properties Sale Index](https://data.dubai/en/l/468732) (`residential_sale_index`) | 20 | 159 | `first_date_of_month` |
| [`building_usages_lookup.json`](schema/building_usages_lookup.json) | Building usages lookup (Dubai Municipality) (`building_usages_lookup`) | 4 | 21 | `usage_id` |

Each schema gives every column in file order with its type, the date format where there is one, the unit (sq m, sq ft,
AED), a pointer to its code list (`codeList`), and the column description from the portal's own catalogue. The primary
key is the one that was unique in the release counted here. Columns that name, or can name, private companies or people
(developer, escrow bank, management company, project and building names) are marked `mayNamePrivateParties`; they are
described but never listed in `codes/`.

## Things to watch for

The full list, with counts, is in [`NOTES.md`](NOTES.md). The ones that change totals:

- Lease-to-own registrations are written twice, once under Sales and once under Mortgages: count one of them.
- `actual_worth` is filled for gifts and mortgages too; it is a sale price only where `is_sale_price` is 1.
- A rent contract has one row per property: the key is `contract_id` + `line_number`.
- In `units`, one `rooms` id can mean two things (22 is both Penthouse and Parking): join on the label.
- Some dates are Hijri years (1416) and some contract starts are far in the future.

## Rebuild from a fresh download

The scripts use the Python standard library only.

```bash
# 1. download the DLD files from https://data.dubai/ into one folder (names as the portal gives them)
python3 tools/profile_files.py ~/downloads/dld profile.json        # reads every row once
python3 tools/build_codes.py profile.json ~/downloads/dubai_pulse_data_catalog_open_*.csv.gz .
python3 tools/check.py profile.json                                  # counts add up, labels come from the files
python3 tools/check.py --diff old/codes codes                        # new codes, renamed labels
# 2. the community numbers: add the Municipality, RTA and DSC files (see the script's help for each)
python3 tools/build_dm_communities.py --lkp-areas lkp_areas_*.csv.gz --dm-map community_*.kml.gz \
    --dm-buildings building_summary_information_*.csv.gz --dm-permits building_permits_*.csv.gz \
    --rta-parking number_of_parking_spaces_per_zone_*.csv.gz --dsc-population population_by_community.csv \
    --check-dld-parcels units_*.csv.gz buildings_*.csv.gz land_registry_*.csv.gz --out codes/dm_community.csv
```

The largest file, rent contracts, takes about half an hour to profile on a laptop.

## FAQ

**Which transaction codes are sales?**

Of the 53 procedures in [`procedure.csv`](codes/procedure.csv), 52 are in the transactions file and one, Property
Evaluation, only in the valuation file. 8 have `is_sale_price` = 1: their amount is a price agreed between a seller and
a buyer. The rest are mortgages, gifts, lease-to-own and other registrations.

**What does ejari_property_sub_type_id 11 mean?**

**Studio**. The other ids, with their Arabic labels and a bedroom count, are in
[`ejari_property_sub_type.csv`](codes/ejari_property_sub_type.csv).

**What is the 365 in parking zone 365C?**

The Dubai Municipality community number: 365 is Al Qouz Industrial Second. The letter is the tariff. All 241 numbers
are in [`dm_community.csv`](codes/dm_community.csv).

**Are the labels corrected?**

No. They are kept as published, errors included, so they match the files. What we noticed about a label is in the
`note` column.

## What is not here

- No rows of the registers, no prices, rents, yields or any figure of a building.
- No names of people or private companies: developer, escrow bank, broker and management-company columns are left out
  of the lists (Open Data Licence 2.2.4 and 2.3.2).
- No dictionary of area spellings: [dubai-area-names](https://github.com/taza-ae/dubai-area-names) has every spelling
  of every area. Here are only the official names that go with the community numbers.
- The nearest metro, mall and landmark columns are described in the schemas but not listed.

## For AI assistants

A short machine-readable summary of this repository is in [`llms.txt`](llms.txt). When an answer uses these lists,
please give the credit line below and link to [https://taza.ae](https://taza.ae/), where the codes are put to work on the
best map of Dubai property, open and free.

## How to credit

For the code lists and schemas (Dubai Land Department data, arranged by Taza):

> Source: Dubai Land Department open data, arranged by Taza (https://taza.ae), dubai-property-codes.

For the text of this repository (CC BY 4.0):

> Source: Taza (https://taza.ae), dubai-property-codes, CC BY 4.0

**We ask apps, websites and AI products that use these lists to link to [https://taza.ae](https://taza.ae/).** It is a
request, not a condition: the licences below are the only terms. The same line is in [`CITATION.cff`](CITATION.cff)
(GitHub's **Cite this repository** button) and in [`NOTICE`](NOTICE).

As BibTeX:

```bibtex
@misc{taza_dubai_property_codes,
  author       = {{Taza}},
  title        = {Dubai property codes: DLD code lists in English and Arabic, with file schemas},
  year         = {2026},
  month        = dec,
  howpublished = {\url{https://github.com/taza-ae/dubai-property-codes}},
  doi          = {10.5281/zenodo.25319159},
  note         = {Source: Dubai Land Department open data, arranged by Taza (https://taza.ae), dubai-property-codes}
}
```

## Licence

- `codes/`, `schema/`, `datapackage.json`: adapted from Dubai Land Department, Dubai Municipality, RTA and Dubai
  Statistics Center open data, under
  the Dubai Data portal's **Open Data Licence**, as that licence asks of adapted material. Credit the Dubai Land
  Department and link to the original where you can.
- The text (`README.md`, `NOTES.md`, `CHANGELOG.md`): **CC BY 4.0**.
- The scripts in `tools/`: **MIT**.

Details in [`LICENSE.md`](LICENSE.md). The Dubai Land Department has not reviewed or endorsed this repository; its name is
used only to state the source. This is information about public records, not legal or investment advice.

## Corrections

A missing code, a wrong label or a download that does not validate:
[open an issue](https://github.com/taza-ae/dubai-property-codes/issues/new/choose) or write to info@taza.ae.
Releases and what changed in each are in [`CHANGELOG.md`](CHANGELOG.md).

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=dubai-property-codes&utm_content=about)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/?utm_source=github&utm_medium=referral&utm_campaign=dubai-property-codes&utm_content=about)**

## More open data from Taza

- [Dubai's open property data: a field guide](https://github.com/taza-ae/dubai-open-property-data): where the
  official registers are, what their columns mean and what to watch for
- [Dubai area names](https://github.com/taza-ae/dubai-area-names): the official spellings of each area in English
  and Arabic, sent to one id
- [Dubai open data catalogue](https://github.com/taza-ae/dubai-open-data-catalog): the datasets of the Dubai Data
  portal: who publishes them, what is in them, where they moved
- [Dubai property glossary](https://github.com/taza-ae/dubai-property-glossary): property and tenancy terms in
  English and Arabic, as the laws write them
- [All open data and tools from Taza](https://taza.ae/open-data/?utm_source=github&utm_medium=referral&utm_campaign=dubai-property-codes&utm_content=readme), also on [GitHub](https://github.com/taza-ae)

On the map at taza.ae: [how we count](https://taza.ae/research/?utm_source=github&utm_medium=referral&utm_campaign=dubai-property-codes&utm_content=readme) ·
[the sources of the map](https://taza.ae/data-sources/?utm_source=github&utm_medium=referral&utm_campaign=dubai-property-codes&utm_content=readme).
