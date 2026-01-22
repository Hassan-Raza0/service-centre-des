# Student A configuration (includes abandonment + peak period)
SIM_TIME_MIN = 8 * 60          # 8 hours
WARM_UP_MIN = 30              # warm-up period (ignored in KPI aggregation)
N_REPS = 20                   # replications per scenario

# Scenario definitions: Baseline, Peak, Improvement
SCENARIOS = {
    "baseline": {
        "agents_phone": 3,
        "agents_digital": 3,      # email+chat
        "agents_omni": 1,         # can serve any channel
        "arrival_scale": 1.0,
    },
    "peak": {
        "agents_phone": 3,
        "agents_digital": 3,
        "agents_omni": 1,
        "arrival_scale": 1.5,     # +50% demand
    },
    "improvement": {
        "agents_phone": 3,
        "agents_digital": 4,      # improvement: add 1 digital agent
        "agents_omni": 1,
        "arrival_scale": 1.5,
    },
}

# Base arrival rates (mean interarrival minutes) per channel at normal load
MEAN_IAT_MIN = {
    "phone": 4.0,
    "email": 6.0,
    "chat": 5.0,
}

# Service time distributions (minutes)
# We'll use lognormal-ish via normal clipped (simple + stable)
SERVICE_MEAN_MIN = {"phone": 8.0, "email": 10.0, "chat": 7.0}
SERVICE_SD_MIN =   {"phone": 3.0, "email": 4.0,  "chat": 3.0}

# Abandonment: max waiting time before leaving (minutes)
ABANDON_MAX_WAIT_MIN = {"phone": 10.0, "email": 30.0, "chat": 8.0}

# Peak window inside a day: arrivals amplified during these minutes
PEAK_WINDOW = (120, 300)       # 2h to 5h into simulation
PEAK_MULTIPLIER_IN_WINDOW = 1.25
