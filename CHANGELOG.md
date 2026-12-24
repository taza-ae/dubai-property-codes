# Releases

Each release recounts the code lists from a fresh download of the DLD files. A label is never edited by hand in
`codes/`; corrections of our own columns are listed here with their date.

## v1.1.2, 24 December 2026

No code, label or count changed.

- `datapackage.json` describes every list and every column, with its type. Before, it held only the file names.
- Notes 5 and 6 on the community numbers corrected: five of the numbers missing from the map have a name in the building
  register, not four, and the 411 named Ras Al Khor is only in that register, not on the map.
- README: one of the 53 procedures, Property Evaluation, is in the valuation file only.
- Checks of the lists, the links and the release number on every push.

## v1.1.1, 17 December 2026

- First release archived on Zenodo, with a DOI. No change in the data.
- README: short FAQ, BibTeX, links to the editions on other platforms and to the rest of Taza's open data. No data
  changed.
- New cover and share picture.

## v1.1.0, 14 December 2026

- New list `codes/dm_community.csv`: the 241 Dubai Municipality community numbers (first digit = sector), each with
  the Municipality's English and Arabic name, the DLD area it belongs to, and whether the Municipality's community map
  and building register, its building permits, the RTA parking zones and the Dubai Statistics Center population table
  use it. Built by the new `tools/build_dm_communities.py`; `schema/lkp_areas.json` now points `municipality_number`
  to it. The README explains the numbers and the parcel-id rule (the first three digits of a DLD or Municipality
  parcel id are the community number).
- Read from the DLD areas lookup of 2 October 2026, the Municipality's community map of 20 October 2026, its building
  summary and building permits of 26 October 2026, the RTA parking spaces per zone of 18 December 2025 and the Dubai
  Statistics Center population table read on 24 November 2026; the parcel rule was checked on the DLD units, buildings
  and land registry of 1 December 2026.
- `llms.txt` and a README section for AI assistants.
- No change to the 24 lists or the 11 schemas of v1.0.0, except the `codeList` pointer in `lkp_areas.json`.

## v1.0.0, 13 December 2026

- First release: 24 code lists in `codes/`, 11 file schemas in `schema/`, `datapackage.json`, and the scripts that
  rebuild them in `tools/`.
- Counted from the DLD files as published on the Dubai Data portal on 1 December 2026 (transactions, rent contracts,
  units, buildings, projects, land registry, valuation), 2 October 2026 (areas lookup), 22 September 2026
  (owners association service charges) and 1 November 2026 (residential sale index), and the Dubai Municipality
  building usages lookup of 30 October 2026. Column descriptions from the portal's data catalogue of 24 November 2026.
