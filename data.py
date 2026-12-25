# data.py - the company setup: pods, processes, rules, brands and employees
# This is sample data. Everything here can also be edited in the app's Settings panel.

# ---------- Pods ----------
# A pod is a small team. Each pod has a lead (an employee id).
pods = [
    {"id": "P1", "name": "Pod Alpha", "lead": "E01"},
    {"id": "P2", "name": "Pod Beta", "lead": "E09"},
    {"id": "P3", "name": "Pod Gamma", "lead": "E17"},
    {"id": "P4", "name": "Pod Delta", "lead": "E25"},
]

# ---------- Processes ----------
# The kinds of work a brand can need.
processes = ["CS", "ACC", "Retention", "NDR"]

# ---------- Rules ----------
# When a process must be covered. Each brand picks one rule per process.
rules = {
    "ALL_DAYS": "Every day, including Sundays and holidays (365 days)",
    "NO_HOLIDAYS": "Every day except public holidays",
    "NO_SUN_NO_HOLIDAYS": "Sundays and public holidays off",
}

# ---------- Brands ----------
# Each brand belongs to one pod.
# "needs" says which processes it needs, which rule each follows,
# and "min" = the fewest people needed on that process each working day.
# B01-B04 are shared by 2-3 people; B05-B24 have one dedicated person each.
brands = [
    # P1
    {
        "id": "B01",
        "name": "Glowly Skincare",
        "pod": "P1",
        "needs": {
            "CS": {"rule": "ALL_DAYS", "min": 1},
            "ACC": {"rule": "NO_HOLIDAYS", "min": 1},
            "NDR": {"rule": "NO_SUN_NO_HOLIDAYS", "min": 1},
        },
    },
    {
        "id": "B05",
        "name": "Zoom Shoes",
        "pod": "P1",
        "needs": {
            "CS": {"rule": "ALL_DAYS", "min": 1},
            "NDR": {"rule": "NO_HOLIDAYS", "min": 1},
        },
    },
    {
        "id": "B06",
        "name": "Chai Tales",
        "pod": "P1",
        "needs": {
            "CS": {"rule": "NO_HOLIDAYS", "min": 1},
            "ACC": {"rule": "NO_SUN_NO_HOLIDAYS", "min": 1},
        },
    },
    {
        "id": "B07",
        "name": "Mintwear",
        "pod": "P1",
        "needs": {
            "CS": {"rule": "NO_SUN_NO_HOLIDAYS", "min": 1},
        },
    },
    {
        "id": "B08",
        "name": "BabyNest",
        "pod": "P1",
        "needs": {
            "CS": {"rule": "ALL_DAYS", "min": 1},
            "Retention": {"rule": "NO_SUN_NO_HOLIDAYS", "min": 1},
        },
    },
    {
        "id": "B09",
        "name": "FitFuel",
        "pod": "P1",
        "needs": {
            "CS": {"rule": "NO_HOLIDAYS", "min": 1},
            "ACC": {"rule": "NO_HOLIDAYS", "min": 1},
        },
    },
    # P2
    {
        "id": "B02",
        "name": "UrbanKicks",
        "pod": "P2",
        "needs": {
            "CS": {"rule": "ALL_DAYS", "min": 2},
        },
    },
    {
        "id": "B10",
        "name": "Desi Crunch",
        "pod": "P2",
        "needs": {
            "CS": {"rule": "ALL_DAYS", "min": 1},
        },
    },
    {
        "id": "B11",
        "name": "Lumi Home",
        "pod": "P2",
        "needs": {
            "CS": {"rule": "NO_HOLIDAYS", "min": 1},
            "NDR": {"rule": "NO_HOLIDAYS", "min": 1},
        },
    },
    {
        "id": "B12",
        "name": "PawPal",
        "pod": "P2",
        "needs": {
            "CS": {"rule": "ALL_DAYS", "min": 1},
            "ACC": {"rule": "NO_SUN_NO_HOLIDAYS", "min": 1},
        },
    },
    {
        "id": "B13",
        "name": "Inkly Stationery",
        "pod": "P2",
        "needs": {
            "CS": {"rule": "NO_SUN_NO_HOLIDAYS", "min": 1},
            "NDR": {"rule": "NO_SUN_NO_HOLIDAYS", "min": 1},
        },
    },
    {
        "id": "B14",
        "name": "Aroma Candles",
        "pod": "P2",
        "needs": {
            "CS": {"rule": "NO_HOLIDAYS", "min": 1},
        },
    },
    # P3
    {
        "id": "B03",
        "name": "PureLeaf Tea",
        "pod": "P3",
        "needs": {
            "CS": {"rule": "ALL_DAYS", "min": 1},
            "Retention": {"rule": "NO_HOLIDAYS", "min": 1},
        },
    },
    {
        "id": "B15",
        "name": "TechTonic",
        "pod": "P3",
        "needs": {
            "CS": {"rule": "ALL_DAYS", "min": 1},
            "NDR": {"rule": "NO_HOLIDAYS", "min": 1},
        },
    },
    {
        "id": "B16",
        "name": "Silk Route",
        "pod": "P3",
        "needs": {
            "CS": {"rule": "NO_HOLIDAYS", "min": 1},
            "Retention": {"rule": "NO_HOLIDAYS", "min": 1},
        },
    },
    {
        "id": "B17",
        "name": "GreenBowl",
        "pod": "P3",
        "needs": {
            "CS": {"rule": "ALL_DAYS", "min": 1},
        },
    },
    {
        "id": "B18",
        "name": "KiddoToys",
        "pod": "P3",
        "needs": {
            "CS": {"rule": "NO_HOLIDAYS", "min": 1},
            "ACC": {"rule": "NO_HOLIDAYS", "min": 1},
        },
    },
    {
        "id": "B19",
        "name": "Velvet Bags",
        "pod": "P3",
        "needs": {
            "CS": {"rule": "NO_SUN_NO_HOLIDAYS", "min": 1},
        },
    },
    # P4
    {
        "id": "B04",
        "name": "SnackSmart",
        "pod": "P4",
        "needs": {
            "CS": {"rule": "ALL_DAYS", "min": 1},
            "ACC": {"rule": "NO_HOLIDAYS", "min": 1},
        },
    },
    {
        "id": "B20",
        "name": "Spice Story",
        "pod": "P4",
        "needs": {
            "CS": {"rule": "ALL_DAYS", "min": 1},
            "ACC": {"rule": "NO_HOLIDAYS", "min": 1},
        },
    },
    {
        "id": "B21",
        "name": "Hydra Bottles",
        "pod": "P4",
        "needs": {
            "CS": {"rule": "NO_HOLIDAYS", "min": 1},
        },
    },
    {
        "id": "B22",
        "name": "Petal Jewels",
        "pod": "P4",
        "needs": {
            "CS": {"rule": "NO_SUN_NO_HOLIDAYS", "min": 1},
            "Retention": {"rule": "NO_SUN_NO_HOLIDAYS", "min": 1},
        },
    },
    {
        "id": "B23",
        "name": "BrewBox Coffee",
        "pod": "P4",
        "needs": {
            "CS": {"rule": "ALL_DAYS", "min": 1},
            "NDR": {"rule": "NO_HOLIDAYS", "min": 1},
        },
    },
    {
        "id": "B24",
        "name": "Nomad Travel Gear",
        "pod": "P4",
        "needs": {
            "CS": {"rule": "NO_HOLIDAYS", "min": 1},
        },
    },
]

# ---------- Employees ----------
# "pref_off" is the day they would like off each week (a wish, not a rule).
# "works" lists (brand, process) pairs they handle.
# Floaters have no fixed brand: "works" is empty and "backup" lists
# the brands they can step in for.
employees = [
    # P1
    {
        "id": "E01",
        "name": "Riya Sharma",
        "pod": "P1",
        "pref_off": "Sun",
        "works": [("B01", "CS")],
    },
    {
        "id": "E02",
        "name": "Aman Gupta",
        "pod": "P1",
        "pref_off": "Mon",
        "works": [("B01", "ACC")],
    },
    {
        "id": "E03",
        "name": "Neha Iyer",
        "pod": "P1",
        "pref_off": "Sun",
        "works": [("B01", "NDR")],
    },
    {
        "id": "E04",
        "name": "Karan Mehta",
        "pod": "P1",
        "pref_off": "Tue",
        "works": [("B05", "CS"), ("B05", "NDR")],
    },
    {
        "id": "E05",
        "name": "Pooja Nair",
        "pod": "P1",
        "pref_off": "Sun",
        "works": [("B06", "CS"), ("B06", "ACC")],
    },
    {
        "id": "E06",
        "name": "Rohan Das",
        "pod": "P1",
        "pref_off": "Sun",
        "works": [("B07", "CS")],
    },
    {
        "id": "E07",
        "name": "Sneha Patil",
        "pod": "P1",
        "pref_off": "Wed",
        "works": [("B08", "CS"), ("B08", "Retention")],
    },
    {
        "id": "E08",
        "name": "Vikram Rao",
        "pod": "P1",
        "pref_off": "Thu",
        "works": [("B09", "CS"), ("B09", "ACC")],
    },
    # P2
    {
        "id": "E09",
        "name": "Ananya Joshi",
        "pod": "P2",
        "pref_off": "Sun",
        "works": [("B02", "CS")],
    },
    {
        "id": "E10",
        "name": "Farhan Khan",
        "pod": "P2",
        "pref_off": "Fri",
        "works": [("B02", "CS")],
    },
    {
        "id": "E11",
        "name": "Meera Pillai",
        "pod": "P2",
        "pref_off": "Sat",
        "works": [("B02", "CS")],
    },
    {
        "id": "E12",
        "name": "Arjun Reddy",
        "pod": "P2",
        "pref_off": "Mon",
        "works": [("B10", "CS")],
    },
    {
        "id": "E13",
        "name": "Divya Menon",
        "pod": "P2",
        "pref_off": "Sun",
        "works": [("B11", "CS"), ("B11", "NDR")],
    },
    {
        "id": "E14",
        "name": "Siddharth Jain",
        "pod": "P2",
        "pref_off": "Tue",
        "works": [("B12", "CS"), ("B12", "ACC")],
    },
    {
        "id": "E15",
        "name": "Kavya Shetty",
        "pod": "P2",
        "pref_off": "Sun",
        "works": [("B13", "CS"), ("B13", "NDR")],
    },
    {
        "id": "E16",
        "name": "Nikhil Verma",
        "pod": "P2",
        "pref_off": "Sat",
        "works": [("B14", "CS")],
    },
    # P3
    {
        "id": "E17",
        "name": "Ishita Bose",
        "pod": "P3",
        "pref_off": "Sun",
        "works": [("B03", "CS")],
    },
    {
        "id": "E18",
        "name": "Rahul Kulkarni",
        "pod": "P3",
        "pref_off": "Wed",
        "works": [("B03", "Retention")],
    },
    {
        "id": "E19",
        "name": "Tanvi Desai",
        "pod": "P3",
        "pref_off": "Thu",
        "works": [("B15", "CS"), ("B15", "NDR")],
    },
    {
        "id": "E20",
        "name": "Aditya Singh",
        "pod": "P3",
        "pref_off": "Sun",
        "works": [("B16", "CS"), ("B16", "Retention")],
    },
    {
        "id": "E21",
        "name": "Simran Kaur",
        "pod": "P3",
        "pref_off": "Mon",
        "works": [("B17", "CS")],
    },
    {
        "id": "E22",
        "name": "Manav Shah",
        "pod": "P3",
        "pref_off": "Sun",
        "works": [("B18", "CS"), ("B18", "ACC")],
    },
    {
        "id": "E23",
        "name": "Priya Chawla",
        "pod": "P3",
        "pref_off": "Sun",
        "works": [("B19", "CS")],
    },
    # P4
    {
        "id": "E24",
        "name": "Yash Thakur",
        "pod": "P4",
        "pref_off": "Fri",
        "works": [("B04", "CS")],
    },
    {
        "id": "E25",
        "name": "Nandini Rao",
        "pod": "P4",
        "pref_off": "Sun",
        "works": [("B04", "ACC")],
    },
    {
        "id": "E26",
        "name": "Harsh Pandey",
        "pod": "P4",
        "pref_off": "Tue",
        "works": [("B20", "CS"), ("B20", "ACC")],
    },
    {
        "id": "E27",
        "name": "Ritika Saxena",
        "pod": "P4",
        "pref_off": "Sun",
        "works": [("B21", "CS")],
    },
    {
        "id": "E28",
        "name": "Omkar Jadhav",
        "pod": "P4",
        "pref_off": "Sun",
        "works": [("B22", "CS"), ("B22", "Retention")],
    },
    {
        "id": "E29",
        "name": "Zoya Ali",
        "pod": "P4",
        "pref_off": "Wed",
        "works": [("B23", "CS"), ("B23", "NDR")],
    },
    {
        "id": "E30",
        "name": "Kunal Bhatt",
        "pod": "P4",
        "pref_off": "Sun",
        "works": [("B24", "CS")],
    },
    # Floaters (backup people)
    {
        "id": "E31",
        "name": "Sana Qureshi",
        "pod": "P1",
        "pref_off": "Sat",
        "works": [],
        "backup": ["B05", "B06", "B07", "B08", "B09", "B10", "B11", "B12"],
    },
    {
        "id": "E32",
        "name": "Dev Malhotra",
        "pod": "P3",
        "pref_off": "Fri",
        "works": [],
        "backup": ["B15", "B16", "B17", "B18", "B20", "B21", "B23", "B24"],
    },
]
