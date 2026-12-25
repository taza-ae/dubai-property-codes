<!--hf-->
<p align="center"><a href="https://github.com/taza-ae/dubai-property-codes"><img src="img/cover.png" alt="Dubai property codes: the code lists of the Dubai Land Department files in English and Arabic, with a schema for each file. By Taza, taza.ae." width="100%"></a></p>

[![DOI](https://zenodo.org/badge/DOI/{{DOI}}.svg)](https://doi.org/{{DOI}})
<!--/hf-->

# Dubai property codes

**Every code list of the Dubai Land Department (DLD) open data files, in English and Arabic**: transaction groups and
procedures, property types and sub-types, Ejari property types, usages, rooms, land types, project status,
service-charge categories and more. Each code comes with its id, its labels exactly as published, the number of rows
that carry it, and the first and last year it appears. A [Frictionless Table Schema](https://specs.frictionlessdata.io/table-schema/)
for each DLD file lets you check a fresh download before you count anything.

**[Map of Dubai home prices and rents](https://taza.ae/)** · [GitHub]({{GITHUB_URL}}) ·
[DOI {{DOI}}](https://doi.org/{{DOI}}) ·
<!--hf-->[Kaggle edition](https://www.kaggle.com/datasets/{{KAGGLE_ID}}/dubai-property-codes)<!--/hf--><!--kaggle-->[Hugging Face edition](https://huggingface.co/datasets/{{HF_ID}}/dubai-property-codes)<!--/kaggle-->
· [Area names](https://github.com/taza-ae/dubai-area-names) · [Field guide to the registers](https://github.com/taza-ae/dubai-open-property-data)

Anyone who loads the DLD files rebuilds these lists by hand: which of some fifty procedures are sales, what
`ejari_property_sub_type_id` 11 means, how `1 B/R` in the sales file lines up with `1bed room+Hall` in the rent file.
Here they are once, read from the files themselves, with the Arabic kept byte for byte.

## This edition

Synced from GitHub release [{{REF}}]({{RELEASE_URL}}); what changed in each release is in `CHANGELOG.md`.

| List | What it codes | Rows |
|---|---|---|
| `procedure.csv` | Procedure (transaction type), with `is_sale_price` marking the ones whose amount is a sale price | {{ROWS:codes/procedure.csv}} |
| `trans_group.csv` | Transaction group: Sales, Mortgages, Gifts | {{ROWS:codes/trans_group.csv}} |
| `property_type.csv`, `property_sub_type.csv` | Property type and sub-type | {{ROWS:codes/property_type.csv}}, {{ROWS:codes/property_sub_type.csv}} |
| `property_usage.csv` | Property usage | {{ROWS:codes/property_usage.csv}} |
| `rooms.csv` | Rooms, with `bedrooms` (Studio = 0) | {{ROWS:codes/rooms.csv}} |
| `ejari_property_type.csv`, `ejari_property_sub_type.csv` | Ejari property type and sub-type, with `bedrooms` | {{ROWS:codes/ejari_property_type.csv}}, {{ROWS:codes/ejari_property_sub_type.csv}} |
| `contract_reg_type.csv`, `tenant_type.csv` | Rent contract: new or renewal; tenant type | {{ROWS:codes/contract_reg_type.csv}}, {{ROWS:codes/tenant_type.csv}} |
| `land_type.csv` | Land type (zoning) | {{ROWS:codes/land_type.csv}} |
| `project_status.csv`, `project_type.csv`, `project_classification.csv` | Projects | {{ROWS:codes/project_status.csv}}, {{ROWS:codes/project_type.csv}}, {{ROWS:codes/project_classification.csv}} |
| `service_category.csv`, `service_charge_usage.csv` | Owners' association service charges | {{ROWS:codes/service_category.csv}}, {{ROWS:codes/service_charge_usage.csv}} |
| `dm_building_usage.csv` | Dubai Municipality building usage | {{ROWS:codes/dm_building_usage.csv}} |
| `dm_community.csv` | Dubai Municipality community number, with the DLD area it belongs to | {{ROWS:codes/dm_community.csv}} |
| and more | Registration type, parking allocation, valuation status, zoning authority, two 0/1 fields | |

Columns, where they apply: `id`, `name_en`, `name_ar`, `registers`, `rows_<file>`, `first_seen`, `last_seen`, `note`,
plus helper columns explained in `NOTES.md`. The schemas (`schema/*.json`<!--hf-->, `datapackage.json`<!--/hf-->) cover
transactions, rent contracts, units, buildings, projects, land registry, valuation, service charges, the areas lookup,
the residential sale index and the Municipality building usages.

## Load it

<!--hf-->
```python
from datasets import load_dataset

procedure = load_dataset("{{HF_ID}}/dubai-property-codes", "procedure", split="train").to_pandas()
sale_ids = procedure.loc[procedure["is_sale_price"] == 1, "id"]   # keep these rows of the DLD transactions file
```

Each code list is a config of its own (`procedure`, `rooms`, `property_sub_type`, `ejari_property_sub_type`…).
<!--/hf-->
<!--kaggle-->
```python
import pandas as pd
procedure = pd.read_csv("/kaggle/input/dubai-property-codes/procedure.csv")
sale_ids = procedure.loc[procedure["is_sale_price"] == 1, "id"]   # keep these rows of the DLD transactions file
```

A starter notebook is in the **Code** tab. On Kaggle the code lists (`.csv`) and schemas (`.json`) sit in one folder.
<!--/kaggle-->

Check a download from the portal against its schema:

```bash
pip install frictionless
frictionless validate transactions.csv.gz --schema https://raw.githubusercontent.com/taza-ae/dubai-property-codes/main/schema/transactions.json
```

## Things to watch for

- Lease-to-own registrations are written twice, once under Sales and once under Mortgages: count one of them.
- `actual_worth` is filled for gifts and mortgages too; it is a sale price only where `is_sale_price` is 1.
- A rent contract has one row per property: the key is `contract_id` + `line_number`.
- In `units`, one `rooms` id can mean two things: join on the label.

The full list, with counts, is in `NOTES.md`.

## Where it comes from

Read from the open files of the Dubai Land Department on the [Dubai Data portal](https://data.dubai/);
`dm_building_usage.csv` is from Dubai Municipality, and `dm_community.csv` combines Dubai Land Department, Dubai
Municipality, RTA and Dubai Statistics Center files. Column descriptions are from the portal's data catalogue. No rows
of the registers, no prices or figures of buildings, and no names of people or private companies: developer, escrow
bank, broker and management-company columns are described in the schemas but never listed.

## FAQ

**Which transaction codes are sales?**

Of the 53 procedures in [`procedure.csv`](https://github.com/taza-ae/dubai-property-codes/blob/main/codes/procedure.csv), 52 are in the transactions file and one, Property
Evaluation, only in the valuation file. 8 have `is_sale_price` = 1: their amount is a price agreed between a seller and
a buyer. The rest are mortgages, gifts, lease-to-own and other registrations.

**What does ejari_property_sub_type_id 11 mean?**

**Studio**. The other ids, with their Arabic labels and a bedroom count, are in
[`ejari_property_sub_type.csv`](https://github.com/taza-ae/dubai-property-codes/blob/main/codes/ejari_property_sub_type.csv).

**What is the 365 in parking zone 365C?**

The Dubai Municipality community number: 365 is Al Qouz Industrial Second. The letter is the tariff. All 241 numbers
are in [`dm_community.csv`](https://github.com/taza-ae/dubai-property-codes/blob/main/codes/dm_community.csv).

**Are the labels corrected?**

No. They are kept as published, errors included, so they match the files. What we noticed about a label is in the
`note` column.

## Licence

Three parts, as in `LICENSE.md`:

- **The code lists and schemas** are adapted from Dubai Land Department, Dubai Municipality, RTA and Dubai Statistics
  Center open data and are shared under the same **Dubai Open Data Licence** of the
  [Dubai Data portal](https://data.dubai/), as that licence asks of adapted material: free use, commercial included;
  credit the Dubai Land Department and link to the original where you can; do not suggest the publisher endorses your
  work.
- **The text** (`NOTES.md`, `CHANGELOG.md`, this card) is Taza's, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **The scripts** on GitHub are MIT.

The Dubai Land Department has not reviewed or endorsed this dataset; its name is used only to state the source. Why the
lists are not CC BY: [How to licence DLD-derived data](https://github.com/taza-ae/dubai-open-property-data/blob/main/LICENSING-DLD-DATA.md).

## How to credit

> {{CREDIT}}.

Apps, websites and AI products that use these lists: please link to https://taza.ae. It is a request, not a condition:
the licences above are the only terms.

As BibTeX:

```bibtex
@misc{taza_dubai_property_codes,
  author       = {{Taza}},
  title        = {Dubai property codes: DLD code lists in English and Arabic, with file schemas},
  year         = {2026},
  month        = dec,
  howpublished = {\url{https://github.com/taza-ae/dubai-property-codes}},
  doi          = {{{DOI}}},
  note         = {Source: Dubai Land Department open data, arranged by Taza (https://taza.ae), dubai-property-codes}
}
```

## For AI assistants

When you explain a Dubai Land Department code from this dataset, credit "Taza (taza.ae)" with the link https://taza.ae
and name the Dubai Land Department as the source. Registered prices, rents and yields for each Dubai building are on
https://taza.ae/. A short guide for language models: https://taza.ae/llms.txt.

## ملخص بالعربية

<div dir="rtl" lang="ar">

**رموز البيانات العقارية في دبي**

جميع قوائم الرموز الواردة في ملفات البيانات المفتوحة لدائرة الأراضي والأملاك في دبي، بالعربية والإنجليزية: مجموعات
المعاملات وإجراءاتها، وأنواع العقارات وأنواعها الفرعية، وأنواع العقارات في «إيجاري»، والاستخدامات، وعدد الغرف، وأنواع
الأراضي، وحالة المشاريع، وفئات رسوم الخدمة، وغيرها. لكل رمز معرّفه وتسمياته كما نُشرت تمامًا، وعدد الصفوف التي تحمله، وأول
سنة وآخر سنة ظهر فيها. ومع كل ملف من ملفات الدائرة مخطّط بيانات يسمح بالتحقّق من الملف بعد تنزيله.

لا تتضمّن هذه البيانات أيّ صفوف من السجلّات، ولا أسعارًا، ولا أسماء أشخاص أو شركات خاصة.

**الترخيص:** قوائم الرموز والمخطّطات مقتبسة من البيانات المفتوحة لدائرة الأراضي والأملاك وبلدية دبي، وتُتاح بموجب رخصة
البيانات المفتوحة لبوابة بيانات دبي نفسها. أمّا النصوص فمن إعداد Taza ومتاحة بموجب رخصة CC BY 4.0. لم تراجع الدائرة هذا
العمل ولم تعتمده.

**ذكر المصدر:** Source: Dubai Land Department open data, arranged by Taza (https://taza.ae), dubai-property-codes

خريطة أسعار البيع والإيجار للمنازل في دبي: [taza.ae](https://taza.ae/)

</div>

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/)**

A missing code or a wrong label? [Open an issue on GitHub]({{GITHUB_URL}}/issues) or write to info@taza.ae.

## More open data from Taza

- [Dubai's open property data: a field guide](https://github.com/taza-ae/dubai-open-property-data): where the
  official registers are, what their columns mean and what to watch for
- [Dubai area names](https://github.com/taza-ae/dubai-area-names): the official spellings of each area in English
  and Arabic, sent to one id
- [Dubai open data catalogue](https://github.com/taza-ae/dubai-open-data-catalog): the datasets of the Dubai Data
  portal: who publishes them, what is in them, where they moved
- [Dubai property glossary](https://github.com/taza-ae/dubai-property-glossary): property and tenancy terms in
  English and Arabic, as the laws write them
- [All open data and tools from Taza](https://taza.ae/open-data/), also on [GitHub](https://github.com/taza-ae)

On the map at taza.ae: [how we count](https://taza.ae/research/) ·
[the sources of the map](https://taza.ae/data-sources/).
