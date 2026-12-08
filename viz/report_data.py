"""Build docs/data.js: every number the storyline report draws, from export.csv."""
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
df = pd.read_csv(ROOT / "export.csv", low_memory=False)
df.columns = [c.strip() for c in df.columns]
ST = sorted(s for s in df.LocationAbbr.unique() if s not in ("US", "GU", "PR", "VI"))
NAME = dict(zip(df.LocationAbbr, df.LocationDesc))
LO, HI = "Less than $15,000", "$75,000 or greater"
BR = [LO, "$15,000 - $24,999", "$25,000 - $34,999", "$35,000 - $49,999", "$50,000 - $74,999", HI]

def r1(v):
    return None if pd.isna(v) else round(float(v), 1)

tot = df[df.StratificationCategory1 == "Total"]
us = tot[tot.LocationAbbr == "US"].pivot_table(index="YearStart", columns="QuestionID", values="Data_Value")
st = tot[tot.LocationAbbr.isin(ST)]

def by_state(q):
    p = st[st.QuestionID == q].pivot_table(index="LocationAbbr", columns="YearStart", values="Data_Value")
    return {s: {int(y): r1(p.loc[s, y]) for y in p.columns if not pd.isna(p.loc[s, y])} for s in p.index}

inc = df[df.StratificationCategory1 == "Income"]
us_inc = {q: {b: {int(y): r1(v) for y, v in inc[(inc.LocationAbbr == "US") & (inc.QuestionID == q) & (inc.Stratification1 == b)]
                  .set_index("YearStart").Data_Value.items()} for b in BR}
          for q in ["Q036", "Q047", "Q018", "Q019"]}
si = inc[inc.LocationAbbr.isin(ST) & inc.Stratification1.isin([LO, HI])].pivot_table(
    index=["LocationAbbr", "YearStart", "QuestionID"], columns="Stratification1", values="Data_Value")
si["gap"] = si[LO] - si[HI]
gap = {}
for (s, y, q), v in si.gap.dropna().items():
    gap.setdefault(q, {}).setdefault(s, {})[int(y)] = r1(v)

# obesity by income group, per state and year: [estimate, CI low, CI high] for each bracket in BR order
ob_inc = inc[inc.LocationAbbr.isin(ST) & (inc.QuestionID == "Q036") & inc.Stratification1.isin(BR)]
inc_st = {}
for r in ob_inc.itertuples():
    row = inc_st.setdefault(r.LocationAbbr, {}).setdefault(int(r.YearStart), [None] * len(BR))
    if not pd.isna(r.Data_Value):
        row[BR.index(r.Stratification1)] = [r1(r.Data_Value), r1(r.Low_Confidence_Limit), r1(r.High_Confidence_Limit)]

# 2021 regrouping: share of national respondents (sample counts) in >=$75k and "Data not reported",
# their obesity rates, and ">=$75k + not reported" pooled (sample-weighted) as a definition that is the same before and after 2021
NR = "Data not reported"
inc["n"] = pd.to_numeric(inc.Sample_Size.astype(str).str.replace(",", ""), errors="coerce")
comp = {"share": {}, "val": {}, "pool": {}}
for q in ["Q036", "Q047", "Q018", "Q019"]:
    u = inc[(inc.LocationAbbr == "US") & (inc.QuestionID == q)]
    n = u.pivot_table(index="YearStart", columns="Stratification1", values="n", aggfunc="sum")
    v = u.pivot_table(index="YearStart", columns="Stratification1", values="Data_Value")
    pool = (v[HI] * n[HI] + v[NR] * n[NR]) / (n[HI] + n[NR])
    comp["pool"][q] = {int(y): r1(x) for y, x in pool.dropna().items()}
    comp["val"][q] = {int(y): r1(x) for y, x in v[NR].dropna().items()}
    if q == "Q036":
        sh = n.div(n.sum(axis=1), axis=0) * 100
        comp["share"] = {k: {int(y): r1(x) for y, x in sh[k].items()} for k in [HI, NR]}

data = {
    "names": {s: NAME[s] for s in ST},
    "us": {q: {int(y): r1(v) for y, v in us[q].dropna().items()} for q in ["Q036", "Q037", "Q047", "Q018", "Q019"]},
    "ob": by_state("Q036"), "inact": by_state("Q047"), "fruit": by_state("Q018"), "veg": by_state("Q019"),
    "usInc": us_inc, "gap": gap, "incSt": inc_st, "comp": comp,
}
(ROOT / "docs" / "data.js").write_text("const D=" + json.dumps(data, separators=(",", ":")) + ";\n")
print("wrote docs/data.js", len(json.dumps(data)) // 1024, "KB")
