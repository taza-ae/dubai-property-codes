# %% [markdown]
# # Dubai property codes: starter notebook
#
# The Dubai Land Department publishes its registers with numeric codes: `procedure_id`, `property_sub_type_id`,
# `ejari_property_sub_type_id`… This dataset by [Taza](https://taza.ae/) gives every code with its English and Arabic
# label, how many rows carry it and when it was used, plus a schema for each DLD file.
#
# [Taza](https://taza.ae/): the best map of Dubai property, open and free, with AI chat. Open data and tools from the people who know Dubai homes best.
#
# GitHub: [taza-ae/dubai-property-codes](https://github.com/taza-ae/dubai-property-codes) ·
# Prices and rents of each Dubai building: [taza.ae](https://taza.ae/)

# %%
import glob
import json
import urllib.request

import matplotlib.pyplot as plt
import pandas as pd

pd.set_option("display.max_colwidth", 60)
GITHUB = "https://raw.githubusercontent.com/taza-ae/dubai-property-codes/main/"


def codes(name):
    hits = glob.glob(f"/kaggle/input/**/{name}.csv", recursive=True)
    return pd.read_csv(hits[0] if hits else GITHUB + f"codes/{name}.csv", dtype={"id": str})


def schema(name):
    hits = glob.glob(f"/kaggle/input/**/{name}.json", recursive=True)
    if hits:
        return json.load(open(hits[0]))
    return json.load(urllib.request.urlopen(GITHUB + f"schema/{name}.json"))


procedure = codes("procedure")
procedure.head()

# %% [markdown]
# ## Which transactions are sales?
#
# Only rows whose procedure has `is_sale_price` = 1 carry a price agreed between a seller and a buyer. Mortgages and
# gifts carry an amount too.

# %%
cols = ["id", "name_en", "name_ar", "family", "step", "is_sale_price", "rows_transactions"]
procedure.sort_values("rows_transactions", ascending=False)[cols].head(15)

# %%
by_family = procedure.groupby("family")["rows_transactions"].sum().sort_values()
fig, ax = plt.subplots(figsize=(8, 4))
ax.barh(by_family.index, by_family.values / 1e3, color="#0f3b5f")
ax.set_xlabel("Rows of the DLD transactions file, thousands")
ax.set_title("What the DLD transactions file holds, by kind of procedure")
ax.spines[["top", "right"]].set_visible(False)
fig.text(0.01, 0.005, "Source: Dubai Land Department open data, arranged by Taza (https://taza.ae), dubai-property-codes", fontsize=8, color="#555")
plt.tight_layout()
plt.show()

# %% [markdown]
# ## Comparing sales and rents by size
#
# The sales file writes `1 B/R`, the rent file `1bed room+Hall`. Both lists carry a `bedrooms` number.

# %%
rooms = codes("rooms")
ejari = codes("ejari_property_sub_type")
(rooms.dropna(subset=["bedrooms"])[["id", "name_en", "bedrooms", "rows_transactions"]]
      .sort_values("rows_transactions", ascending=False).head(8))

# %%
(ejari.dropna(subset=["bedrooms"])[["id", "name_en", "bedrooms", "rows_rent_contracts"]]
      .sort_values("rows_rent_contracts", ascending=False).head(8))

# %% [markdown]
# ## The schema of a DLD file
#
# Every column with its type, unit, code list and the portal's own description.

# %%
tx = schema("transactions")
pd.DataFrame(tx["fields"])[["name", "type", "description"]].head(20)

# %% [markdown]
# Check a fresh download against it outside Kaggle:
#
# ```bash
# pip install frictionless
# frictionless validate transactions.csv.gz --schema https://raw.githubusercontent.com/taza-ae/dubai-property-codes/main/schema/transactions.json
# ```
#
# ## Next steps
#
# - Area names in every spelling: [dubai-area-names](https://github.com/taza-ae/dubai-area-names).
# - Rental yields by area: [dubai-net-rental-yields](https://github.com/taza-ae/dubai-net-rental-yields).
# - Registered prices and rents of each building: [taza.ae](https://taza.ae/).
#
# **Credit:** Source: Dubai Land Department open data, arranged by Taza (https://taza.ae), dubai-property-codes.
