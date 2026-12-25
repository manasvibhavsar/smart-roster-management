# roster.py - the brain: builds the monthly roster and finds problems

import calendar
from datetime import date

import data
import month_data

DAY_NAMES = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


# ---------- Small helpers ----------

def month_days(year, month):
    """All dates in the month, as date objects."""
    count = calendar.monthrange(year, month)[1]
    return [date(year, month, d) for d in range(1, count + 1)]


def is_holiday(day):
    return day.isoformat() in month_data.holidays


def needs_cover(brand_id, process, day):
    """Does this brand's process have to run on this day?"""
    rule = get_brand(brand_id)["needs"][process]["rule"]
    if rule == "ALL_DAYS":
        return True
    if rule == "NO_HOLIDAYS":
        return not is_holiday(day)
    if rule == "NO_SUN_NO_HOLIDAYS":
        return not is_holiday(day) and day.weekday() != 6
    return True


def get_brand(brand_id):
    for b in data.brands:
        if b["id"] == brand_id:
            return b


def get_employee(emp_id):
    for e in data.employees:
        if e["id"] == emp_id:
            return e


def is_floater(emp):
    return len(emp["works"]) == 0


def brands_of(emp):
    """The brands this employee works on (no repeats)."""
    result = []
    for brand_id, process in emp["works"]:
        if brand_id not in result:
            result.append(brand_id)
    return result


# ---------- Step 1: starting status for every person, every day ----------

def starting_roster(days):
    roster = {}
    for emp in data.employees:
        roster[emp["id"]] = {}
        leave_days = month_data.leaves.get(emp["id"], [])
        comp_days = month_data.comp_offs.get(emp["id"], [])
        for day in days:
            key = day.isoformat()
            if key in leave_days:
                status = "Leave"
            elif key in comp_days:
                status = "Comp-off"
            elif is_floater(emp):
                status = "Standby"
            else:
                needed = False
                for brand_id, process in emp["works"]:
                    if needs_cover(brand_id, process, day):
                        needed = True
                if needed:
                    status = "Work"
                elif is_holiday(day):
                    status = "Holiday"
                else:
                    status = "Closed"
            roster[emp["id"]][key] = status
    return roster


# ---------- Coverage counting ----------

def people_on(roster, covers, brand_id, process, day):
    """Who is covering this brand's process on this day."""
    key = day.isoformat()
    names = []
    for emp in data.employees:
        if (brand_id, process) in emp["works"] and roster[emp["id"]][key] == "Work":
            names.append(emp["name"])
    helper = covers.get(key, {}).get(brand_id)
    if helper:
        names.append(get_employee(helper)["name"] + " (cover)")
    return names


def find_helper(roster, covers, brand_id, day, away_id):
    """Find someone who can cover a brand on a day:
    first a working teammate on the same brand, then a free floater,
    then a working colleague from the same pod."""
    key = day.isoformat()
    for emp in data.employees:
        if emp["id"] != away_id and brand_id in brands_of(emp) and roster[emp["id"]][key] == "Work":
            return emp["id"]
    for emp in data.employees:
        if is_floater(emp) and brand_id in emp.get("backup", []) and roster[emp["id"]][key] == "Standby":
            return emp["id"]
    # Last option: a working colleague from the same pod, who covers at most
    # one extra brand a day. Pick the one who has covered the least so far (fair).
    pod = get_brand(brand_id)["pod"]
    best = None
    for emp in data.employees:
        if emp["id"] == away_id or is_floater(emp) or emp["pod"] != pod:
            continue
        if roster[emp["id"]][key] != "Work" or is_busy_covering(covers, emp["id"], day):
            continue
        if best is None or cover_count(covers, emp["id"]) < cover_count(covers, best):
            best = emp["id"]
    return best


def cover_count(covers, emp_id):
    """How many times this person has covered for someone this month."""
    total = 0
    for key in covers:
        total += list(covers[key].values()).count(emp_id)
    return total


def book_helper(roster, covers, brand_id, day, helper_id):
    key = day.isoformat()
    covers.setdefault(key, {})[brand_id] = helper_id
    helper = get_employee(helper_id)
    if is_floater(helper):
        roster[helper_id][key] = "Cover: " + get_brand(brand_id)["name"]


def is_busy_covering(covers, emp_id, day):
    return emp_id in covers.get(day.isoformat(), {}).values()


# ---------- Step 2: weekly offs ----------

def can_take_off(roster, covers, emp, day):
    """Can this person be off on this day? If someone must cover for them,
    return the list of (brand, helper) bookings needed. None means no."""
    key = day.isoformat()
    if roster[emp["id"]][key] not in ("Work", "Standby"):
        return None
    if is_busy_covering(covers, emp["id"], day):
        return None
    bookings = []
    for brand_id in brands_of(emp):
        short = False
        for brand_id2, process in emp["works"]:
            if brand_id2 != brand_id or not needs_cover(brand_id, process, day):
                continue
            others = len(people_on(roster, covers, brand_id, process, day)) - 1
            if others < get_brand(brand_id)["needs"][process]["min"]:
                short = True
        if short and covers.get(key, {}).get(brand_id) is None:
            helper = find_helper(roster, covers, brand_id, day, emp["id"])
            if helper is None:
                return None
            bookings.append((brand_id, helper))
    return bookings


def give_weekly_offs(roster, covers, days):
    # Split the month into Mon-Sun weeks
    weeks = []
    current = []
    for day in days:
        current.append(day)
        if day.weekday() == 6:
            weeks.append(current)
            current = []
    if current:
        weeks.append(current)

    # Floaters choose first, so we know when they are free to help
    order = [e for e in data.employees if is_floater(e)] + [e for e in data.employees if not is_floater(e)]

    for week in weeks:
        if len(week) < 4:
            continue  # short week: its off falls in the neighbouring month
        for emp in order:
            statuses = [roster[emp["id"]][d.isoformat()] for d in week]
            if "Closed" in statuses:
                continue  # their brand is closed one day this week: that is their off
            # Try the preferred day first, then the rest of the week
            preferred = [d for d in week if DAY_NAMES[d.weekday()] == emp["pref_off"]]
            others = [d for d in week if d not in preferred]
            chosen = None
            for day in preferred + others:
                bookings = can_take_off(roster, covers, emp, day)
                if bookings is not None:
                    for brand_id, helper in bookings:
                        book_helper(roster, covers, brand_id, day, helper)
                    chosen = day
                    break
            if chosen is None:
                # No safe day: give the preferred day anyway, the check will flag it
                for day in preferred + others:
                    if roster[emp["id"]][day.isoformat()] in ("Work", "Standby"):
                        chosen = day
                        break
            if chosen:
                roster[emp["id"]][chosen.isoformat()] = "Off"


# ---------- Step 3: fill gaps left by leaves and comp-offs ----------

def fill_gaps(roster, covers, days):
    for day in days:
        for brand in data.brands:
            for process in brand["needs"]:
                if not needs_cover(brand["id"], process, day):
                    continue
                have = len(people_on(roster, covers, brand["id"], process, day))
                if have < brand["needs"][process]["min"] and covers.get(day.isoformat(), {}).get(brand["id"]) is None:
                    helper = find_helper(roster, covers, brand["id"], day, None)
                    if helper:
                        book_helper(roster, covers, brand["id"], day, helper)


# ---------- Step 4: check everything and explain problems ----------

def possible_helpers(roster, covers, brand_id, day):
    """Up to 3 people who could cover this brand on this day, best first."""
    key = day.isoformat()
    pod = get_brand(brand_id)["pod"]
    found = []
    # 1. A floater whose backup list has this brand
    for emp in data.employees:
        if is_floater(emp) and brand_id in emp.get("backup", []) and roster[emp["id"]][key] == "Standby":
            found.append(emp["id"])
    # 2. Any other free floater
    for emp in data.employees:
        if is_floater(emp) and emp["id"] not in found and roster[emp["id"]][key] == "Standby":
            found.append(emp["id"])
    # 3. Working colleagues from the same pod who are not already covering today
    colleagues = []
    for emp in data.employees:
        if is_floater(emp) or emp["pod"] != pod or brand_id in brands_of(emp):
            continue
        if roster[emp["id"]][key] == "Work" and not is_busy_covering(covers, emp["id"], day):
            colleagues.append(emp["id"])
    colleagues.sort(key=lambda emp_id: cover_count(covers, emp_id))
    found = found + colleagues
    return found[:3]


def find_problems(roster, covers, days):
    problems = []
    for day in days:
        key = day.isoformat()
        for brand in data.brands:
            for process, need in brand["needs"].items():
                if not needs_cover(brand["id"], process, day):
                    continue
                have = people_on(roster, covers, brand["id"], process, day)
                if len(have) < need["min"]:
                    away = []
                    for emp in data.employees:
                        if (brand["id"], process) in emp["works"]:
                            away.append(emp["name"] + " is " + roster[emp["id"]][key])
                    helpers = possible_helpers(roster, covers, brand["id"], day)
                    if helpers:
                        tip = "Book " + " or ".join(get_employee(h)["name"] for h in helpers)
                    else:
                        tip = "Nobody free in the pod: move someone's weekly off or ask another pod"
                    problems.append({
                        "date": key,
                        "brand": brand["name"],
                        "brand_id": brand["id"],
                        "process": process,
                        "need": need["min"],
                        "have": len(have),
                        "why": ", ".join(away),
                        "suggestion": tip,
                        "helpers": helpers,
                    })
    return problems


def find_rest_warnings(roster, days):
    """Warn when someone has no day off at all in a full Mon-Sun week."""
    warnings = []
    week = []
    for day in days:
        week.append(day)
        if day.weekday() == 6:
            if len(week) == 7:
                for emp in data.employees:
                    statuses = [roster[emp["id"]][d.isoformat()] for d in week]
                    busy = [s for s in statuses if s == "Work" or s.startswith("Cover")]
                    if len(busy) == 7:
                        warnings.append(emp["name"] + " works all 7 days in the week starting " + week[0].isoformat())
            week = []
    return warnings


def find_preference_notes(roster, days):
    """Preferences are wishes, not rules. List the weeks where someone did not
    get their preferred weekly off, because brand coverage came first."""
    notes = []
    week = []
    for day in days:
        week.append(day)
        if day.weekday() == 6 or day == days[-1]:
            for emp in data.employees:
                offs = [d for d in week if roster[emp["id"]][d.isoformat()] == "Off"]
                pref = [d for d in week if DAY_NAMES[d.weekday()] == emp["pref_off"]]
                if offs and pref and pref[0] not in offs:
                    pref_status = roster[emp["id"]][pref[0].isoformat()]
                    if pref_status in ("Work", "Standby") or pref_status.startswith("Cover"):
                        why = "A brand needed them on " + emp["pref_off"] + ", so another day was given"
                    else:
                        why = "They were already on " + pref_status + " on " + emp["pref_off"]
                    notes.append({"employee": emp["name"], "week_of": week[0].isoformat(),
                                  "wanted": emp["pref_off"], "got": DAY_NAMES[offs[0].weekday()],
                                  "why": why})
            week = []
    return notes


# ---------- Changes after the roster is made ----------

def set_status(roster, covers, emp_id, date_key, new_status):
    """Change one person's day by hand. If they were covering a brand that
    day, that cover is cancelled, so the check will show the new gap."""
    roster[emp_id][date_key] = new_status
    day_covers = covers.get(date_key, {})
    for brand_id in list(day_covers):
        if day_covers[brand_id] == emp_id and new_status != "Work" and not new_status.startswith("Cover"):
            del day_covers[brand_id]


def apply_fix(roster, covers, brand_id, date_key, helper_id):
    """Book a helper for a brand on a day (the manager clicked a suggestion)."""
    day = date.fromisoformat(date_key)
    book_helper(roster, covers, brand_id, day, helper_id)


# ---------- Put it all together ----------

def generate():
    days = month_days(month_data.year, month_data.month)
    roster = starting_roster(days)
    covers = {}
    give_weekly_offs(roster, covers, days)
    fill_gaps(roster, covers, days)
    problems = find_problems(roster, covers, days)
    return days, roster, covers, problems


if __name__ == "__main__":
    days, roster, covers, problems = generate()
    print("Roster for", month_data.month, "/", month_data.year, "-", len(days), "days,", len(roster), "people")
    print()
    print("Karan (Zoom Shoes) this month:")
    for day in days[:14]:
        print(" ", day.isoformat(), DAY_NAMES[day.weekday()], roster["E04"][day.isoformat()])
    print()
    print("Problems found:", len(problems))
    for p in problems:
        print(" ", p["date"], p["brand"], p["process"], "needs", p["need"], "has", p["have"], "->", p["why"])
