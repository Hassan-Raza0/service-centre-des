# Student B configuration (NO abandonment; introduces priority + different parameters)
SIM_TIME_MIN = 8 * 60
WARM_UP_MIN = 30
N_REPS = 25

SCENARIOS = {
    "baseline": {
        "agents_phone": 2,
        "agents_digital": 4,
        "agents_omni": 1,
        "arrival_scale": 1.0,
    },
    "peak": {
        "agents_phone": 2,
        "agents_digital": 4,
        "agents_omni": 1,
        "arrival_scale": 1.7,     # heavier peak than A
    },
    "improvement": {
        "agents_phone": 3,        # improvement: add phone agent (different from A)
        "agents_digital": 4,
        "agents_omni": 1,
        "arrival_scale": 1.7,
    },
}

MEAN_IAT_MIN = {
    "phone": 4.5,
    "email": 5.5,
    "chat": 4.8,
}

SERVICE_MEAN_MIN = {"phone": 7.0, "email": 11.0, "chat": 6.5}
SERVICE_SD_MIN =   {"phone": 2.5, "email": 4.5,  "chat": 2.5}

# Priority (lower number = higher priority)
PRIORITY = {"phone": 0, "chat": 1, "email": 2}
