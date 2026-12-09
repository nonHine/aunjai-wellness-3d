"""Audit KhonKaen_Wellness_Financial_Model.xlsx formulas and export single-source-of-truth financial_summary.json."""
import json
import pathlib
import openpyxl

ROOT = pathlib.Path(r"C:\Users\NonHi\Desktop\Semester 2\HS001004\khon_kaen_wellness_nursing_home")
XLSX = ROOT / "deliverables" / "KhonKaen_Wellness_Financial_Model.xlsx"
JSON_OUT = ROOT / "scripts" / "financial_summary.json"

wb = openpyxl.load_workbook(XLSX, data_only=False)
expected_sheets = [
    "01_Assumptions", "02_CAPEX_and_Depr", "03_OPEX_Staffing",
    "04_Base_Case_5Yr", "05_Low_Occupancy_Case",
    "06_Prompt_Formula_Demo", "07_Sensitivity_Optimization"
]
assert wb.sheetnames == expected_sheets, f"Unexpected sheets: {wb.sheetnames}"

# 1. Verify all formula cells contain '=' and zero Excel error literals
errors = []
formula_count = 0
for sname in expected_sheets:
    ws = wb[sname]
    for row in ws.iter_rows():
        for cell in row:
            v = cell.value
            if isinstance(v, str):
                if v.startswith("="):
                    formula_count += 1
                    if "XLOOKUP" in v.upper():
                        errors.append(f"{sname}!{cell.coordinate} uses XLOOKUP")
                for err in ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A"):
                    if err in v:
                        errors.append(f"{sname}!{cell.coordinate} contains {err}")

# Check specific mandatory formula cells in Base & Low-Occupancy
for sname in ("04_Base_Case_5Yr", "05_Low_Occupancy_Case"):
    ws = wb[sname]
    for r in (8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24):
        for c in range(4, 10):
            v = ws.cell(r, c).value
            if not (isinstance(v, str) and v.startswith("=")):
                errors.append(f"{sname}!R{r}C{c} expected formula, got {v!r}")
    for r in (27, 28, 29, 30, 31, 32):
        v = ws.cell(r, 4).value
        if not (isinstance(v, str) and v.startswith("=")):
            errors.append(f"{sname}!D{r} expected formula, got {v!r}")

# Check mandatory formula cells in 06_Prompt_Formula_Demo (Revenue + Cost/ROI/Payback comparison)
ws6 = wb["06_Prompt_Formula_Demo"]
for r in (8, 9, 13, 14, 15, 16, 17, 18, 19, 20, 21):
    for c in (2, 3, 4):
        v = ws6.cell(r, c).value
        if not (isinstance(v, str) and v.startswith("=")):
            errors.append(f"06_Prompt_Formula_Demo!R{r}C{c} expected formula, got {v!r}")

assert not errors, f"Audit failures: {errors}"

# 2. Mirror-evaluate exact workbook logic from 01_Assumptions inputs
a = wb["01_Assumptions"]
s3 = wb["03_OPEX_Staffing"]

single_beds = int(a["B5"].value)
single_fee = float(a["C5"].value)
twin_beds = int(a["B6"].value)
twin_fee = float(a["C6"].value)
total_beds = single_beds + twin_beds
blended_fee = (single_beds * single_fee + twin_beds * twin_fee) / total_beds
dc_slots = int(a["B8"].value)
dc_fee = float(a["C8"].value)

paid_up = float(a["B11"].value)
inv_reserve = float(a["B12"].value)
interest_rate = float(a["B14"].value)
infl = float(a["B15"].value)
rent_step = float(a["B16"].value)
depr_life = int(a["B17"].value)
sso_rate = float(a["B18"].value)

rent_mo = float(a["B30"].value)
deposit = rent_mo * 3
reno_sqm = float(a["B22"].value)
reno_rate = float(a["C22"].value)
reno_cost = reno_sqm * reno_rate
equip_cost = float(a["B23"].value)
smart_cost = float(a["B24"].value)
setup_cost = float(a["B25"].value)
wc_cost = float(a["B26"].value)

depreciable = reno_cost + equip_cost + smart_cost
non_depreciable = deposit + setup_cost + wc_cost
total_capex = depreciable + non_depreciable
depr_yr = depreciable / depr_life

# Staffing from 03_OPEX_Staffing
staff_mo = sum(int(s3.cell(r, 2).value) * float(s3.cell(r, 3).value) for r in range(4, 9))
ft_count = sum(int(s3.cell(r, 2).value) for r in range(4, 8))
sso_mo = ft_count * (15000.0 * sso_rate)
staff_total_mo = staff_mo + sso_mo

other_fixed_mo = sum(float(a.cell(r, 2).value) for r in range(31, 35))
var_res_mo = float(a["B35"].value)
var_dc_mo = float(a["B36"].value)

def sme_tax(ebt, tot_rev):
    if ebt <= 0:
        return 0.0
    if paid_up <= 5_000_000 and tot_rev <= 30_000_000:
        return max(0.0, min(ebt, 3_000_000.0) - 300_000.0) * 0.15 + max(0.0, ebt - 3_000_000.0) * 0.20
    return ebt * 0.20

def eval_case(occ_row, dc_row):
    occs = [float(a.cell(occ_row, c).value) for c in range(2, 7)]
    dc_occs = [float(a.cell(dc_row, c).value) for c in range(2, 7)]
    cum = -total_capex
    payback = None
    years = []
    for i in range(5):
        yr = i + 1
        o = occs[i]
        dco = dc_occs[i]
        care_rev = total_beds * o * blended_fee * 12.0
        dc_rev = dc_slots * dco * dc_fee * 12.0
        tot_rev = care_rev + dc_rev
        f = (1.0 + infl) ** i
        staff_yr = staff_total_mo * 12.0 * f
        rent_yr = rent_mo * 12.0 * (1.0 if yr <= 3 else (1.0 + rent_step))
        other_yr = other_fixed_mo * 12.0 * f
        var_yr = (total_beds * o * var_res_mo + dc_slots * dco * var_dc_mo) * 12.0 * f
        cash_opex = staff_yr + rent_yr + other_yr + var_yr
        op_cash = tot_rev - cash_opex
        interest = 0.0
        ebt = op_cash - depr_yr - interest
        tax = sme_tax(ebt, tot_rev)
        np = ebt - tax
        ncf = np + depr_yr
        prev_cum = cum
        cum += ncf
        if payback is None and prev_cum < 0 and cum >= 0:
            payback = (yr - 1) + (-prev_cum / ncf)
        years.append({
            "year": yr,
            "res_occ": o,
            "occupied_beds": round(total_beds * o, 2),
            "dc_occ": dco,
            "care_rev": round(care_rev, 2),
            "dc_rev": round(dc_rev, 2),
            "total_rev": round(tot_rev, 2),
            "staff_opex": round(staff_yr, 2),
            "rent_opex": round(rent_yr, 2),
            "other_fixed_opex": round(other_yr, 2),
            "var_opex": round(var_yr, 2),
            "total_cash_opex": round(cash_opex, 2),
            "operating_cash": round(op_cash, 2),
            "depreciation": round(depr_yr, 2),
            "interest": 0.0,
            "ebt": round(ebt, 2),
            "tax": round(tax, 2),
            "net_profit": round(np, 2),
            "net_cash_flow": round(ncf, 2),
            "cum_net_cash_flow": round(cum, 2),
        })
    avg_np = sum(y["net_profit"] for y in years) / 5.0
    roi_pct = (avg_np / total_capex) * 100.0
    shortfall = -cum if cum < 0 else 0.0
    return {
        "avg_occ_pct": round(sum(occs) / 5.0 * 100.0, 2),
        "total_5yr_rev": round(sum(y["total_rev"] for y in years), 2),
        "total_5yr_opex": round(sum(y["total_cash_opex"] for y in years), 2),
        "total_5yr_op_cash": round(sum(y["operating_cash"] for y in years), 2),
        "avg_net_profit": round(avg_np, 2),
        "roi_pct": round(roi_pct, 2),
        "payback_years": round(payback, 2) if payback is not None else None,
        "end_cum_cash_flow": round(cum, 2),
        "shortfall_yr5": round(shortfall, 2),
        "years": years,
    }

base = eval_case(40, 41)
low = eval_case(42, 43)

# Break-even Year 3 at blended fee 29,800
y3_fixed = base["years"][2]["staff_opex"] + base["years"][2]["rent_opex"] + base["years"][2]["other_fixed_opex"]
y3_dc_var = dc_slots * base["years"][2]["dc_occ"] * var_dc_mo * 12.0 * ((1.0 + infl) ** 2)
y3_dc_rev = base["years"][2]["dc_rev"]
y3_contrib_per_bed = (blended_fee - var_res_mo * ((1.0 + infl) ** 2)) * 12.0
be_ebitda_occ = (y3_fixed + y3_dc_var - y3_dc_rev) / (total_beds * y3_contrib_per_bed)
be_ebt_occ = (y3_fixed + depr_yr + y3_dc_var - y3_dc_rev) / (total_beds * y3_contrib_per_bed)

y1_fixed_yr = (staff_total_mo + rent_mo + other_fixed_mo) * 12.0
demo_rev_80 = 30 * 0.80 * 25000.0 * 12.0
demo_rev_65 = 30 * 0.65 * 25000.0 * 12.0
demo_opex_80 = y1_fixed_yr + 30 * 0.80 * var_res_mo * 12.0
demo_opex_65 = y1_fixed_yr + 30 * 0.65 * var_res_mo * 12.0
demo_ebitda_80 = demo_rev_80 - demo_opex_80
demo_ebitda_65 = demo_rev_65 - demo_opex_65
demo_ebt_80 = demo_ebitda_80 - depr_yr
demo_ebt_65 = demo_ebitda_65 - depr_yr
demo_np_80 = demo_ebt_80 - sme_tax(demo_ebt_80, demo_rev_80)
demo_np_65 = demo_ebt_65 - sme_tax(demo_ebt_65, demo_rev_65)
demo_ncf_80 = demo_np_80 + depr_yr
demo_ncf_65 = demo_np_65 + depr_yr

summary = {
    "meta": {
        "formula_cells_audited": formula_count,
        "audit_status": "PASS",
        "beds": total_beds,
        "single_beds": single_beds,
        "single_fee": single_fee,
        "twin_beds": twin_beds,
        "twin_fee": twin_fee,
        "blended_fee": blended_fee,
        "daycare_slots": dc_slots,
        "daycare_fee": dc_fee,
    },
    "capex": {
        "deposit": deposit,
        "renovation": reno_cost,
        "equipment": equip_cost,
        "smart_tech": smart_cost,
        "setup_licensing": setup_cost,
        "working_capital": wc_cost,
        "depreciable_total": depreciable,
        "non_depreciable_total": non_depreciable,
        "initial_capex_total": total_capex,
        "annual_depreciation": depr_yr,
    },
    "opex_y1": {
        "staff_monthly": staff_total_mo,
        "rent_monthly": rent_mo,
        "other_fixed_monthly": other_fixed_mo,
        "total_fixed_monthly": staff_total_mo + rent_mo + other_fixed_mo,
        "var_resident_monthly": var_res_mo,
        "var_daycare_monthly": var_dc_mo,
    },
    "prompt_demo": {
        "beds": 30,
        "fee": 25000,
        "rev_80pct": demo_rev_80,
        "rev_65pct": demo_rev_65,
        "diff": demo_rev_65 - demo_rev_80,
        "opex_80pct": demo_opex_80,
        "opex_65pct": demo_opex_65,
        "ebitda_80pct": demo_ebitda_80,
        "ebitda_65pct": demo_ebitda_65,
        "net_profit_80pct": demo_np_80,
        "net_profit_65pct": demo_np_65,
        "roi_80pct": round(demo_np_80 / total_capex * 100.0, 2),
        "roi_65pct": round(demo_np_65 / total_capex * 100.0, 2),
        "payback_80pct_yrs": round(total_capex / demo_ncf_80, 2) if demo_ncf_80 > 0 else None,
        "payback_65pct_yrs": round(total_capex / demo_ncf_65, 2) if demo_ncf_65 > 0 else None,
    },
    "breakeven_y3": {
        "ebitda_occ_pct": round(be_ebitda_occ * 100.0, 2),
        "ebt_occ_pct": round(be_ebt_occ * 100.0, 2),
    },
    "base_case": base,
    "low_occupancy_case": low,
}

JSON_OUT.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"PASS | Audited {formula_count} formula cells | 0 errors")
print(f"CAPEX={total_capex:,.0f} | Depr/yr={depr_yr:,.0f} | Staff/mo={staff_total_mo:,.0f}")
print(f"BASE: AvgOcc={base['avg_occ_pct']}% | AvgNP={base['avg_net_profit']:,.0f} | ROI={base['roi_pct']}% | Payback={base['payback_years']} yrs | CumCF_Y5={base['end_cum_cash_flow']:,.0f}")
print(f"LOW : AvgOcc={low['avg_occ_pct']}% | AvgNP={low['avg_net_profit']:,.0f} | ROI={low['roi_pct']}% | Payback={low['payback_years']} | Shortfall_Y5={low['shortfall_yr5']:,.0f}")
print(f"BreakEven Y3: EBITDA={summary['breakeven_y3']['ebitda_occ_pct']}% | NetProfit={summary['breakeven_y3']['ebt_occ_pct']}%")
