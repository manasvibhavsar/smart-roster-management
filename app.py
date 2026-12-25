# app.py - the website for our roster app (built with Streamlit)

import pandas as pd
import streamlit as st

import data
import month_data
import roster
import settings

st.set_page_config(page_title="Smart Roster", page_icon="📅", layout="wide")

# Short codes so a whole month fits on screen
SHORT = {"Work": "W", "Off": "OFF", "Leave": "L", "Comp-off": "CO",
         "Holiday": "H", "Closed": "-", "Standby": "SB"}

COLOURS = {"W": "#d8f3dc", "OFF": "#e9ecef", "L": "#ffe5b4", "CO": "#ffd6e0",
           "H": "#cfe2ff", "-": "#f8f9fa", "SB": "#fff3bf", "COV": "#e5dbff",
           "OK": "#d8f3dc", "GAP": "#ffc9c9"}


def short_status(status):
    if status.startswith("Cover"):
        return "COV"
    return SHORT.get(status, status)


def colour_cell(value):
    text = str(value)
    if text.startswith("GAP"):
        key = "GAP"
    elif text.startswith("OK"):
        key = "OK"
    else:
        key = text
    return "background-color: " + COLOURS.get(key, "white")


def day_label(day):
    return str(day.day) + " " + roster.DAY_NAMES[day.weekday()]


def people_table(people, days, result_roster):
    """Rows = people, columns = days, cells = short status codes."""
    rows = {}
    for emp in people:
        rows[emp["name"]] = [short_status(result_roster[emp["id"]][d.isoformat()]) for d in days]
    table = pd.DataFrame.from_dict(rows, orient="index", columns=[day_label(d) for d in days])
    return table.style.map(colour_cell)


def coverage_table(brand_list, process_filter, days, result_roster, covers):
    """Rows = brand + process, cells = how many people / minimum needed."""
    rows = {}
    for brand in brand_list:
        for process, need in brand["needs"].items():
            if process_filter and process != process_filter:
                continue
            cells = []
            for d in days:
                if not roster.needs_cover(brand["id"], process, d):
                    cells.append("-")
                    continue
                have = len(roster.people_on(result_roster, covers, brand["id"], process, d))
                tag = "OK" if have >= need["min"] else "GAP"
                cells.append(tag + " " + str(have) + "/" + str(need["min"]))
            rows[brand["name"] + " - " + process] = cells
    table = pd.DataFrame.from_dict(rows, orient="index", columns=[day_label(d) for d in days])
    return table.style.map(colour_cell)


def legend():
    st.caption("W = Work  |  OFF = Weekly off  |  L = Leave  |  CO = Comp-off  |  H = Holiday  |  "
               "COV = Covering a brand  |  SB = Standby  |  - = Brand closed  |  OK / GAP = people working / minimum needed")


def card(column, number, label):
    column.metric(label, number, border=True)


# ---------- Setup (editable in the app, no code changes) ----------
if "cfg" not in st.session_state:
    st.session_state["cfg"] = settings.default_config()
    st.session_state["cfg_version"] = 0
settings.use_config(st.session_state["cfg"])

# ---------- Page ----------
st.title("Smart Roster Management")
st.caption("Plans monthly shifts across brands, processes and pods, and flags coverage gaps before you publish.")

with st.expander("⚙️ Settings: month, team, brands, rules, holidays and leaves"):
    st.caption("Edit any table, add rows at the bottom, or select a row and delete it. "
               "Then press Save. The app checks your changes before using them.")
    v = str(st.session_state["cfg_version"])
    cfg = st.session_state["cfg"]
    m1, m2 = st.columns(2)
    month_names = [pd.Timestamp(year=2000, month=i, day=1).strftime("%B") for i in range(1, 13)]
    pick_month = m1.selectbox("Month", month_names, index=cfg["month"] - 1, key="month_" + v)
    pick_year = m2.number_input("Year", min_value=2024, max_value=2035, value=cfg["year"], step=1, key="year_" + v)

    t1, t2, t3, t4, t5 = st.tabs(["Employees", "Brands and rules", "Pods", "Holidays", "Leaves and comp-offs"])
    with t1:
        st.caption("works_on: brand:process pairs, like B01:CS; B01:NDR. Leave it empty for a floater, "
                   "and list the brands they can cover in backup_for, like B05, B06.")
        emps_df = st.data_editor(settings.employees_table(cfg), num_rows="dynamic", hide_index=True, width="stretch",
                                 key="emps_" + v,
                                 column_config={"pref_off": st.column_config.SelectboxColumn(options=settings.DAY_NAMES)})
    with t2:
        st.caption("One row per brand and process. Rules: ALL_DAYS = 365 days, NO_HOLIDAYS = every day except "
                   "public holidays, NO_SUN_NO_HOLIDAYS = Sundays and public holidays off.")
        brands_df = st.data_editor(settings.brands_table(cfg), num_rows="dynamic", hide_index=True, width="stretch",
                                   key="brands_" + v,
                                   column_config={"rule": st.column_config.SelectboxColumn(options=settings.RULE_NAMES),
                                                  "min_people": st.column_config.NumberColumn(min_value=1, step=1)})
    with t3:
        pods_df = st.data_editor(settings.pods_table(cfg), num_rows="dynamic", hide_index=True, width="stretch",
                                 key="pods_" + v)
    with t4:
        hol_df = st.data_editor(settings.holidays_table(cfg), num_rows="dynamic", hide_index=True, width="stretch",
                                key="hol_" + v, column_config={"date": st.column_config.DateColumn(format="YYYY-MM-DD")})
    with t5:
        abs_df = st.data_editor(settings.absences_table(cfg), num_rows="dynamic", hide_index=True, width="stretch",
                                key="abs_" + v,
                                column_config={"date": st.column_config.DateColumn(format="YYYY-MM-DD"),
                                               "type": st.column_config.SelectboxColumn(options=["Leave", "Comp-off"])})

    b1, b2 = st.columns(2)
    if b1.button("Save settings", type="primary"):
        new_cfg, errors = settings.build_config(pick_year, month_names.index(pick_month) + 1,
                                                pods_df, brands_df, emps_df, hol_df, abs_df)
        if errors:
            st.error("Not saved. Please fix these first:")
            for err in errors:
                st.write("- " + err)
        else:
            st.session_state["cfg"] = new_cfg
            st.session_state["cfg_version"] += 1
            st.session_state.pop("result", None)
            st.session_state["saved_msg"] = "Settings saved. Press Generate to build the roster with them."
            st.rerun()
    if b2.button("Reset to sample data"):
        st.session_state["cfg"] = settings.default_config()
        st.session_state["cfg_version"] += 1
        st.session_state.pop("result", None)
        st.rerun()

if "saved_msg" in st.session_state:
    st.success(st.session_state.pop("saved_msg"))

month_name = pd.Timestamp(year=month_data.year, month=month_data.month, day=1).strftime("%B %Y")

if st.button("Generate roster for " + month_name, type="primary"):
    days, new_roster, new_covers, first_problems = roster.generate()
    st.session_state["result"] = (days, new_roster, new_covers)
    st.session_state["log"] = []

if "result" not in st.session_state:
    st.info("Press the button above to build the roster.")
    st.stop()

days, result_roster, covers = st.session_state["result"]
day_keys = [d.isoformat() for d in days]

# Check the roster again on every page refresh, so every change is re-validated
problems = roster.find_problems(result_roster, covers, days)
rest_warnings = roster.find_rest_warnings(result_roster, days)
pref_notes = roster.find_preference_notes(result_roster, days)

# Summary cards
c1, c2, c3, c4, c5 = st.columns(5)
card(c1, len(data.employees), "Employees")
card(c2, len(data.brands), "Brands")
card(c3, len(data.pods), "Pods")
card(c4, sum(len(covers[k]) for k in covers), "Cover shifts booked")
card(c5, len(problems), "Problems found")

st.write("")
if problems:
    st.error(str(len(problems)) + " coverage problems need attention before publishing.")
    shown = pd.DataFrame(problems).drop(columns=["brand_id", "helpers"])
    st.dataframe(shown, width="stretch", hide_index=True)
else:
    st.success("All brands and processes have enough people on every working day.")
for warning in rest_warnings:
    st.warning(warning)
if pref_notes:
    with st.expander("Preferred weekly off not given (" + str(len(pref_notes)) + "): preferences are wishes, coverage comes first"):
        st.dataframe(pd.DataFrame(pref_notes), width="stretch", hide_index=True)

# ---------- Make a change after generation ----------
st.write("")
st.subheader("Make a change")
st.caption("Mark someone unavailable or edit any day by hand. The roster is checked again straight away.")

left, right = st.columns(2)

with left:
    st.markdown("**1. Change a person's day**")
    names = [e["name"] for e in data.employees]
    who = st.selectbox("Employee", names, key="edit_who")
    emp = data.employees[names.index(who)]
    when = st.selectbox("Date", day_keys, key="edit_when")
    st.caption("Right now: " + result_roster[emp["id"]][when])
    new_status = st.selectbox("New status", ["Leave", "Comp-off", "Off", "Work"], key="edit_status")
    if st.button("Apply change and re-check"):
        old = result_roster[emp["id"]][when]
        roster.set_status(result_roster, covers, emp["id"], when, new_status)
        st.session_state["log"].append(when + ": " + who + " changed from " + old + " to " + new_status)
        st.rerun()

with right:
    st.markdown("**2. Fix a gap**")
    if not problems:
        st.write("No gaps to fix.")
    else:
        labels = [p["date"] + " - " + p["brand"] + " " + p["process"] for p in problems]
        pick = st.selectbox("Problem", labels, key="fix_pick")
        problem = problems[labels.index(pick)]
        st.caption("Why: " + problem["why"])
        if problem["helpers"]:
            helper_names = [roster.get_employee(h)["name"] for h in problem["helpers"]]
            helper = st.selectbox("Suggested helper (best first)", helper_names, key="fix_helper")
            if st.button("Book this helper"):
                helper_id = problem["helpers"][helper_names.index(helper)]
                roster.apply_fix(result_roster, covers, problem["brand_id"], problem["date"], helper_id)
                st.session_state["log"].append(problem["date"] + ": " + helper + " booked to cover " + problem["brand"])
                st.rerun()
        else:
            st.write(problem["suggestion"])

if st.session_state["log"]:
    st.caption("Changes made after generation")
    for line in st.session_state["log"]:
        st.write("- " + line)

# ---------- Download ----------
full = {}
for e in data.employees:
    full[e["name"]] = [result_roster[e["id"]][k] for k in day_keys]
csv_table = pd.DataFrame.from_dict(full, orient="index", columns=day_keys)
st.download_button("Download roster as CSV", csv_table.to_csv(), file_name="roster-" + month_name + ".csv")

st.write("")
legend()

tab_company, tab_pod, tab_brand, tab_process, tab_person = st.tabs(
    ["Company", "Pod", "Brand", "Process", "Employee"])

with tab_company:
    st.subheader("Whole company, " + month_name)
    st.dataframe(people_table(data.employees, days, result_roster), width="stretch", height=900)

with tab_pod:
    pod_names = [p["name"] for p in data.pods]
    chosen = st.selectbox("Choose a pod", pod_names)
    pod = data.pods[pod_names.index(chosen)]
    st.write("Pod lead: **" + roster.get_employee(pod["lead"])["name"] + "**")
    members = [e for e in data.employees if e["pod"] == pod["id"]]
    st.dataframe(people_table(members, days, result_roster), width="stretch")
    st.caption("Daily coverage for this pod's brands")
    pod_brands = [b for b in data.brands if b["pod"] == pod["id"]]
    st.dataframe(coverage_table(pod_brands, None, days, result_roster, covers), width="stretch")

with tab_brand:
    brand_names = [b["name"] for b in data.brands]
    chosen = st.selectbox("Choose a brand", brand_names)
    brand = data.brands[brand_names.index(chosen)]
    for process, need in brand["needs"].items():
        st.write("- **" + process + "**: " + data.rules[need["rule"]] + ", at least " + str(need["min"]) + " person(s)")
    team = [e for e in data.employees if brand["id"] in roster.brands_of(e)]
    st.caption("Assigned people")
    st.dataframe(people_table(team, days, result_roster), width="stretch")
    st.caption("Daily coverage (people working / minimum needed)")
    st.dataframe(coverage_table([brand], None, days, result_roster, covers), width="stretch")

with tab_process:
    chosen = st.selectbox("Choose a process", data.processes)
    st.caption("Every brand running " + chosen + " (people working / minimum needed)")
    st.dataframe(coverage_table(data.brands, chosen, days, result_roster, covers), width="stretch")
    staff = [e for e in data.employees if any(p == chosen for b, p in e["works"])]
    st.caption("People who do " + chosen)
    st.dataframe(people_table(staff, days, result_roster), width="stretch")

with tab_person:
    names = [e["name"] for e in data.employees]
    chosen = st.selectbox("Choose an employee", names)
    emp = data.employees[names.index(chosen)]
    jobs = ", ".join(roster.get_brand(b)["name"] + " " + p for b, p in emp["works"]) or "Floater (covers other brands)"
    st.write("**Works on:** " + jobs + "  |  **Preferred off:** " + emp["pref_off"])
    statuses = [result_roster[emp["id"]][d.isoformat()] for d in days]
    k1, k2, k3, k4 = st.columns(4)
    card(k1, sum(s == "Work" or s.startswith("Cover") for s in statuses), "Working days")
    card(k2, statuses.count("Off") + statuses.count("Closed"), "Days off")
    card(k3, statuses.count("Leave") + statuses.count("Comp-off"), "Leave / comp-off")
    card(k4, statuses.count("Holiday"), "Holidays")
    st.write("")
    detail = pd.DataFrame({"Date": [d.isoformat() for d in days],
                           "Day": [roster.DAY_NAMES[d.weekday()] for d in days],
                           "Status": statuses})
    st.dataframe(detail, width="stretch", hide_index=True, height=600)
