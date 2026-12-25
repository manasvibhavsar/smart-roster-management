# settings.py - lets the manager edit the setup inside the app (no code changes).
# It turns the data into simple tables, and turns edited tables back into data,
# checking for mistakes first.

import copy
from datetime import date

import pandas as pd

import data
import month_data

RULE_NAMES = ["ALL_DAYS", "NO_HOLIDAYS", "NO_SUN_NO_HOLIDAYS"]
DAY_NAMES = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def default_config():
    """The sample data from data.py and month_data.py, as one dictionary."""
    return {
        "pods": copy.deepcopy(data.pods),
        "processes": list(data.processes),
        "brands": copy.deepcopy(data.brands),
        "employees": copy.deepcopy(data.employees),
        "year": month_data.year,
        "month": month_data.month,
        "holidays": dict(month_data.holidays),
        "leaves": copy.deepcopy(month_data.leaves),
        "comp_offs": copy.deepcopy(month_data.comp_offs),
    }


def use_config(cfg):
    """Make the roster engine use this setup."""
    data.pods = cfg["pods"]
    data.processes = cfg["processes"]
    data.brands = cfg["brands"]
    data.employees = cfg["employees"]
    month_data.year = cfg["year"]
    month_data.month = cfg["month"]
    month_data.holidays = cfg["holidays"]
    month_data.leaves = cfg["leaves"]
    month_data.comp_offs = cfg["comp_offs"]


# ---------- data -> tables ----------

def pods_table(cfg):
    return pd.DataFrame(cfg["pods"], columns=["id", "name", "lead"])


def brands_table(cfg):
    rows = []
    for b in cfg["brands"]:
        for process, need in b["needs"].items():
            rows.append({"brand_id": b["id"], "brand_name": b["name"], "pod": b["pod"],
                         "process": process, "rule": need["rule"], "min_people": need["min"]})
    return pd.DataFrame(rows, columns=["brand_id", "brand_name", "pod", "process", "rule", "min_people"])


def employees_table(cfg):
    rows = []
    for e in cfg["employees"]:
        rows.append({
            "id": e["id"], "name": e["name"], "pod": e["pod"], "pref_off": e["pref_off"],
            "works_on": "; ".join(b + ":" + p for b, p in e["works"]),
            "backup_for": ", ".join(e.get("backup", [])),
        })
    return pd.DataFrame(rows, columns=["id", "name", "pod", "pref_off", "works_on", "backup_for"])


def holidays_table(cfg):
    rows = [{"date": date.fromisoformat(d), "name": n} for d, n in sorted(cfg["holidays"].items())]
    return pd.DataFrame(rows, columns=["date", "name"])


def absences_table(cfg):
    rows = []
    for kind, source in (("Leave", cfg["leaves"]), ("Comp-off", cfg["comp_offs"])):
        for emp_id, days in source.items():
            for d in days:
                rows.append({"employee_id": emp_id, "date": date.fromisoformat(d), "type": kind})
    return pd.DataFrame(rows, columns=["employee_id", "date", "type"])


# ---------- tables -> data (with checks) ----------

def clean(value):
    """Turn an empty cell into "" and trim spaces."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return ""
    return str(value).strip()


def to_date_text(value):
    if value is None or (not isinstance(value, str) and pd.isna(value)):
        return ""
    if isinstance(value, str):
        return value.strip()
    return pd.Timestamp(value).date().isoformat()


def build_config(year, month, pods_df, brands_df, emps_df, hol_df, abs_df):
    """Read the edited tables. Returns (config, errors). If there are errors,
    config is None and nothing changes."""
    errors = []

    # Pods
    pods = []
    for _, r in pods_df.iterrows():
        if not clean(r["id"]):
            continue
        pods.append({"id": clean(r["id"]), "name": clean(r["name"]) or clean(r["id"]), "lead": clean(r["lead"])})
    pod_ids = [p["id"] for p in pods]
    if len(set(pod_ids)) != len(pod_ids):
        errors.append("Two pods have the same id.")

    # Brands (one row per brand + process)
    brands = {}
    processes = []
    for _, r in brands_df.iterrows():
        bid = clean(r["brand_id"])
        if not bid:
            continue
        process = clean(r["process"])
        rule = clean(r["rule"])
        if not process:
            errors.append("Brand " + bid + " has a row with no process.")
            continue
        if rule not in RULE_NAMES:
            errors.append("Brand " + bid + " " + process + ": rule must be one of " + ", ".join(RULE_NAMES) + ".")
            continue
        try:
            need = int(r["min_people"])
        except (TypeError, ValueError):
            need = 0
        if need < 1:
            errors.append("Brand " + bid + " " + process + ": min_people must be 1 or more.")
            continue
        pod = clean(r["pod"])
        if pod not in pod_ids:
            errors.append("Brand " + bid + " is in pod " + pod + ", which does not exist.")
        if bid not in brands:
            brands[bid] = {"id": bid, "name": clean(r["brand_name"]) or bid, "pod": pod, "needs": {}}
        brands[bid]["needs"][process] = {"rule": rule, "min": need}
        if process not in processes:
            processes.append(process)

    # Employees
    employees = []
    for _, r in emps_df.iterrows():
        eid = clean(r["id"])
        if not eid:
            continue
        pref = clean(r["pref_off"])
        if pref not in DAY_NAMES:
            errors.append(eid + ": pref_off must be one of " + ", ".join(DAY_NAMES) + ".")
        pod = clean(r["pod"])
        if pod not in pod_ids:
            errors.append(eid + " is in pod " + pod + ", which does not exist.")
        works = []
        for part in clean(r["works_on"]).split(";"):
            part = part.strip()
            if not part:
                continue
            if ":" not in part:
                errors.append(eid + ": write works_on like B01:CS; B01:NDR")
                continue
            bid, process = [x.strip() for x in part.split(":", 1)]
            if bid not in brands or process not in brands[bid]["needs"]:
                errors.append(eid + " works on " + bid + ":" + process + ", but that brand/process is not in the Brands table.")
                continue
            works.append((bid, process))
        backup = [x.strip() for x in clean(r["backup_for"]).split(",") if x.strip()]
        for bid in backup:
            if bid not in brands:
                errors.append(eid + " is backup for " + bid + ", which is not a brand.")
        emp = {"id": eid, "name": clean(r["name"]) or eid, "pod": pod, "pref_off": pref, "works": works}
        if backup:
            emp["backup"] = backup
        employees.append(emp)
    emp_ids = [e["id"] for e in employees]
    if len(set(emp_ids)) != len(emp_ids):
        errors.append("Two employees have the same id.")

    for p in pods:
        if p["lead"] not in emp_ids:
            errors.append("Pod " + p["id"] + " lead " + p["lead"] + " is not an employee.")

    # Every brand process needs at least one assigned person
    for b in brands.values():
        for process in b["needs"]:
            if not any((b["id"], process) in e["works"] for e in employees):
                errors.append(b["name"] + " " + process + " has nobody assigned.")

    # Holidays
    holidays = {}
    for _, r in hol_df.iterrows():
        d = to_date_text(r["date"])
        if d:
            holidays[d] = clean(r["name"]) or "Holiday"

    # Leaves and comp-offs
    leaves, comp_offs = {}, {}
    for _, r in abs_df.iterrows():
        eid = clean(r["employee_id"])
        d = to_date_text(r["date"])
        if not eid or not d:
            continue
        if eid not in emp_ids:
            errors.append("Leave/comp-off for " + eid + ", who is not an employee.")
            continue
        target = comp_offs if clean(r["type"]) == "Comp-off" else leaves
        target.setdefault(eid, []).append(d)

    if errors:
        return None, errors
    cfg = {"pods": pods, "processes": processes, "brands": list(brands.values()),
           "employees": employees, "year": int(year), "month": int(month),
           "holidays": holidays, "leaves": leaves, "comp_offs": comp_offs}
    return cfg, []
