# Smart Roster Management System

**Builds a month's roster for a multi-brand support team, proves every brand is covered on every required day, and tells the manager exactly what to fix when it isn't.**

**Live app:** https://smart-roster-management-manasvi.streamlit.app/ (no login needed)

---

## In 30 seconds

| | |
|---|---|
| **Problem** | 30+ people, 24 brands, 4 processes, 4 pods, and every brand has its own working days. One badly placed weekly off can leave a client with nobody. |
| **What I built** | A scheduling engine plus a web app. Pick a month, press Generate, and get a full roster that is checked brand by brand, process by process, day by day. |
| **Result on the sample data** | January 2027: 32 people, 24 brands, 3 holidays, 6 leave days and 2 comp-offs. **0 coverage gaps**, with 95 cover shifts booked automatically. |
| **When something changes** | Mark anyone unavailable after generation. The month is re-checked instantly, the gap is explained, and the best helpers are suggested. One click books the fix. |
| **Core idea** | Place what can't move first, then fit flexible things around it, then verify everything. The app never hides a gap. |

---

## Try it in 1 minute

1. Open the [live app](https://smart-roster-management-manasvi.streamlit.app/) and press **Generate roster for January 2027**. You'll see **0 problems**.
2. Open the **Brand** tab and pick **Zoom Shoes**. Karan is its only employee and is on leave on 11 and 12 Jan, yet both days show **OK**, because the engine already booked a colleague from his pod.
3. Under **Make a change**, set **Meera Pillai** to **Leave** on **2027-01-18** and press Apply. Farhan is also on leave that day, so **UrbanKicks drops to 1 of the 2 people it needs**. The app flags it, says why, and suggests who can cover.
4. Under **Fix a gap**, pick a suggested helper and press **Book**. Problems go back to **0**.
5. Open **Settings**, switch the month to **February**, press Save, then Generate. A new roster appears, with no code changed.

---

## Features

**Plan**
- Central setup of employees, brands, processes, pods and pod leads.
- Per-process working rules: 365 days, every day except public holidays, or Sundays and holidays off.
- Per-process minimum staffing, so one brand can need 2 people on CS and 1 on ACC.

**Generate**
- Month and year picker.
- Weekly offs that respect each person's preferred day where coverage allows.
- Automatic cover for leaves, comp-offs and weekly offs.

**Validate**
- Every brand, process and day is checked against its minimum.
- Each gap shows who is away and why, plus up to 3 ranked helpers.
- Preferred offs that couldn't be given are listed with the reason, so preferences never silently override client needs.
- A warning if any manual edit leaves someone working 7 days in a week.

**Adjust**
- Manual edits (Leave, Comp-off, Off, Work) re-validate the whole month instantly.
- One-click booking of a suggested helper.
- A change log of everything edited after generation.

**Configure without code**
- Edit employees, assignments, brands, rules, minimum staffing, pods, holidays, leaves and comp-offs as tables inside the app. Edits are validated before they're applied, with clear messages like "E01 works on B99:CS, but that brand/process is not in the Brands table."

**View and export**
- Company, pod, brand, process and employee views, colour-coded.
- CSV download of the full roster.

---

## How it works

```mermaid
flowchart LR
    A[Setup: people, brands, rules, month] --> B[1. Fix the fixed days<br/>leave, comp-off, holidays, closed days]
    B --> C[2. Weekly offs<br/>preferred day first, only if coverage holds]
    C --> D[3. Fill gaps<br/>teammate, then floater, then pod colleague]
    D --> E[4. Validate every brand, process, day]
    E -->|all covered| F[Roster ready]
    E -->|shortfall| G[Explain the gap and suggest helpers]
    G --> H[Manager books a fix or edits]
    H --> E
```

**Who covers a gap, in order:**

1. A **teammate on the same brand** who is working (already knows the client).
2. A **floater** on standby whose backup list includes that brand.
3. A **working colleague from the same pod** who isn't already covering another brand that day. Among them, whoever has covered the least this month, so extra work is shared fairly.

---

## Sample data, built to test the hard cases

- **32 employees** in **4 pods**, each with a pod lead.
- **24 brands**, of which **20 (83%) have a single dedicated employee** handling all of that brand's processes.
- The other 4 brands cover each multi-person pattern the brief describes:

| Brand | People | Pattern |
|---|---|---|
| Glowly Skincare | 3 | Different processes (CS, ACC, NDR) |
| UrbanKicks | 3 | Same process (CS), minimum 2 every day |
| PureLeaf Tea | 2 | Different processes (CS, Retention) |
| SnackSmart | 2 | Different processes (CS, ACC) |

- **2 floaters** (Sana, Dev) with no fixed brand, each the backup for 8 brands.
- **January 2027:** New Year, Makar Sankranti and Republic Day; planned leaves that hit a single-owner brand (Zoom Shoes), a shared-process brand (UrbanKicks) and a 365-day brand (GreenBowl); and 2 comp-offs.

---

## Run locally

```bash
git clone https://github.com/manasvibhavsar/smart-roster-management.git
cd smart-roster-management
pip install -r requirements.txt
streamlit run app.py
```

No API keys or secrets are needed, so there is no `.env` file.

## Project structure

```
smart-roster-management/
├── app.py           # Web app: settings, generate, views, edits, fixes, CSV export
├── roster.py        # Scheduling engine: generate, fill gaps, validate, suggest helpers
├── settings.py      # Editable tables <-> data, with validation before applying
├── data.py          # Sample team: pods, processes, rules, brands, employees
├── month_data.py    # Sample month: holidays, leaves, comp-offs
└── requirements.txt
```

## Assumptions

- Everyone gets **one weekly off per full Monday to Sunday week**. Partial weeks at the month's edges (under 4 days) take their off in the neighbouring month.
- If a person's brand is closed on a day that week (such as Sunday for a "Sundays off" brand), that closed day **is** their weekly off.
- **Leaves, comp-offs and holidays are fixed.** The app never moves them.
- **Preferred offs are wishes, not rules.** Client coverage always wins.
- A regular employee covers **at most one extra brand per day** on top of their own.
- Settings edited in the app last for the browser session. Default data lives in `data.py` and `month_data.py`.

---

## How I think

### 1. How did you model employees, brands, processes, pods, and their relationships?

**One link does all the work: each employee holds a list of (brand, process) pairs.**

- **Pod:** id, name, pod lead.
- **Brand:** id, name, pod, and its processes. **Each process carries its own rule and minimum headcount**, so CS can run 365 days with 2 people while ACC on the same brand takes Sundays off with 1.
- **Employee:** id, name, pod, preferred off, and their (brand, process) pairs.
- **Floater:** an employee with no fixed pairs and a list of brands they back up.
- **Month:** holidays, leaves and comp-offs, kept apart from the team setup.

That single pair list expresses every staffing pattern in the brief: one person on all of a brand's processes, several people on different processes, several people sharing a process, or one person on several brands. It also keeps a **brand's operating calendar** (its rules) separate from an **employee's schedule** (their roster), which is exactly the distinction the brief asks for.

### 2. How does your system generate a roster and determine whether it satisfies the required constraints?

**It places what can't move first, fits flexible things around it, and then verifies everything from scratch.**

1. **Fixed days:** leave, comp-off, public holidays, and days all of a person's brands are closed.
2. **Weekly offs:** for each person and week, try the preferred day first. A day is only granted if every brand they work on still meets its minimum, or a helper can be booked for it.
3. **Fill gaps:** count people on every brand, process and day, and book helpers wherever a leave or comp-off left a shortfall.
4. **Validate:** re-count every brand, process and day against its minimum. Any shortfall becomes a problem with the date, brand, process, needed vs available, the reason and ranked suggestions.

Validation runs again on **every** page refresh, so manual edits are checked the same way as the generated roster. A roster is only "clean" when the independent check finds zero shortfalls.

### 3. How did you handle the difference between single-resource brands and brands with multiple employees?

**Coverage is counted per brand and process, not per person, so both cases use the same logic. What differs is where help comes from.**

- **Multi-person brands absorb absences internally.** UrbanKicks has 3 people sharing CS with a minimum of 2, so one person can be off and the brand stays covered. When a teammate is needed, the engine looks to the same brand first, because they already know the client.
- **Single-resource brands have no internal slack.** Every weekly off and every leave needs outside cover, so the engine goes straight to that brand's floater, then to a colleague in the same pod. That's why the sample data has backup lists for the floaters.

### 4. What happens when an employee manages all processes for a brand but is unavailable on a required working day?

**The engine treats it as a coverage hole, fills it from the nearest qualified person, and flags it if nobody is free.**

Real example from the sample data: **Karan is Zoom Shoes' only employee and is on leave on 11 and 12 January.**

1. Zoom Shoes CS and NDR would have 0 people, below the minimum of 1.
2. Teammate on the same brand? None.
3. Floater with Zoom Shoes in her backup list? Sana, but she's already covering other brands on those days.
4. Same-pod colleague who is working and not already covering? **Pooja Nair is booked on 11 Jan and Rohan Das on 12 Jan**, chosen because they had covered the least so far.

If step 4 also came up empty, the day would be listed as a problem with the reason and the advice to move someone's weekly off or borrow from another pod, never silently left uncovered.

### 5. How does your system handle conflicting requirements or insufficient staffing?

**Mandatory constraints are never traded away for preferences, and anything that can't be satisfied is shown, not hidden.**

- **Priority order:** client coverage, leave, comp-off and holidays are mandatory. Preferred offs are soft. In January, 5 preferred offs couldn't be honoured, and each is listed with the reason (for example, "A brand needed them on Sun, so another day was given").
- **Insufficient staff:** the roster still generates, but every shortfall is listed with who is away and up to 3 ranked helpers. The manager sees the problem before publishing.
- **No double-booking:** a person already covering a brand that day is skipped, and a regular employee covers at most one extra brand per day.
- **Wellbeing check:** a warning appears if an edit leaves someone working all 7 days of a week.

### 6. Which parts of the process did you automate, and which did you leave under human control? Why?

**The computer does the counting. The manager makes the judgement calls.**

| Automated | Human-controlled |
|---|---|
| Building the whole month | Approving leave and comp-offs |
| Placing weekly offs | Choosing which suggested helper to book |
| Finding cover for leaves and offs | Manual overrides of any day |
| Checking every brand, process, day | Changing rules, minimums and assignments |
| Ranking possible helpers | Publishing the roster |

Counting people against rules across 24 brands and 31 days is repetitive and error-prone by hand, so the machine does it. Who should cover a sensitive client, or whether a person is having a heavy week, depends on context the data doesn't hold, so the app **explains and suggests**, and the manager decides.

### 7. If the company doubled its team and brand count, what would you change about your solution?

**The data model already scales. I'd upgrade storage, the solver and access control.**

- **Storage:** move from Python files to PostgreSQL, so changes persist and several managers share one source of truth.
- **Solver:** the greedy engine is fast and explainable at 30 to 60 people. At larger scale I'd add a constraint solver (such as Google OR-Tools) to optimise fairness and coverage together, keeping the current engine as the explainable fallback.
- **Access:** logins with roles, so pod leads manage and approve their own pod while operations managers see everything.
- **Cross-pod borrowing:** let a short pod borrow from a neighbouring pod, with the manager's approval.

### 8. If you had one additional week to work on this, what would you improve first?

**In order of impact:**

1. **Persistent settings and history:** save the setup in a database, with an audit log of who changed what.
2. **Day-specific minimums:** for example, 2 people on Mondays after a weekend backlog, 1 on other days.
3. **Approval and publishing workflow:** draft, pod lead review, publish, and notify people when a published roster changes.
4. **AI conflict summaries:** a plain-language brief for the manager, like "3 gaps next week, all in Pod Beta; booking Siddharth fixes 2 of them."
5. **Automated tests** for each rule, so future changes can't silently break the scheduling logic.

---

## Tools used

I used Claude as an AI coding assistant to write and test code faster. I designed the approach and data model, ran and tested every part myself, and can walk through how each piece works.
