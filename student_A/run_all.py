import os
import random
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import simpy

from des_model import ServiceCentreDES
import config as cfg

def arrival_iat(channel: str, t: float, arrival_scale: float) -> float:
    base = cfg.MEAN_IAT_MIN[channel] / arrival_scale
    # Add intra-day peak window multiplier
    if cfg.PEAK_WINDOW[0] <= t <= cfg.PEAK_WINDOW[1]:
        base = base / cfg.PEAK_MULTIPLIER_IN_WINDOW
    # Exponential interarrival
    return random.expovariate(1.0 / base)

def generator(env, centre: ServiceCentreDES, channel: str, arrival_scale: float):
    while True:
        yield env.timeout(arrival_iat(channel, env.now, arrival_scale))
        env.process(centre.process_job(channel))

def run_rep(seed: int, scenario_params: dict):
    random.seed(seed)
    np.random.seed(seed)

    env = simpy.Environment()
    centre = ServiceCentreDES(
        env=env,
        agents_phone=scenario_params["agents_phone"],
        agents_digital=scenario_params["agents_digital"],
        agents_omni=scenario_params["agents_omni"],
        service_mean=cfg.SERVICE_MEAN_MIN,
        service_sd=cfg.SERVICE_SD_MIN,
        abandon_max_wait=cfg.ABANDON_MAX_WAIT_MIN,
        warm_up=cfg.WARM_UP_MIN,
    )

    for ch in ["phone", "email", "chat"]:
        env.process(generator(env, centre, ch, scenario_params["arrival_scale"]))

    env.run(until=cfg.SIM_TIME_MIN)

    # KPIs (ignore warm-up records)
    recs = [r for r in centre.records if r.arrived >= cfg.WARM_UP_MIN]
    if not recs:
        return None

    waits = []
    system_times = []
    abandoned = 0
    served = 0

    for r in recs:
        if r.abandoned:
            abandoned += 1
        else:
            served += 1
            waits.append(r.start_service - r.arrived)
            system_times.append(r.end_service - r.arrived)

    total = len(recs)
    kpi = {
        "served": served,
        "total": total,
        "abandon_rate": abandoned / total if total else 0.0,
        "avg_wait": float(np.mean(waits)) if waits else 0.0,
        "p95_wait": float(np.percentile(waits, 95)) if waits else 0.0,
        "avg_system_time": float(np.mean(system_times)) if system_times else 0.0,
    }
    return kpi

def main():
    os.makedirs("outputs", exist_ok=True)

    all_rows = []
    for scen_name, params in cfg.SCENARIOS.items():
        reps = []
        for i in range(cfg.N_REPS):
            kpi = run_rep(seed=1000 + i, scenario_params=params)
            if kpi:
                kpi["scenario"] = scen_name
                reps.append(kpi)
        all_rows.extend(reps)

    df = pd.DataFrame(all_rows)
    df.to_csv("outputs/kpis_all_reps.csv", index=False)

    # Aggregate
    agg = df.groupby("scenario").agg({
        "abandon_rate": "mean",
        "avg_wait": "mean",
        "p95_wait": "mean",
        "avg_system_time": "mean",
        "served": "mean",
        "total": "mean",
    }).reset_index()
    agg.to_csv("outputs/kpis_summary.csv", index=False)

    # Charts
    plt.figure()
    plt.bar(agg["scenario"], agg["avg_wait"])
    plt.title("Average Waiting Time by Scenario (Student A)")
    plt.ylabel("Minutes")
    plt.savefig("outputs/avg_wait_bar.png", dpi=200, bbox_inches="tight")
    plt.close()

    plt.figure()
    plt.bar(agg["scenario"], agg["abandon_rate"])
    plt.title("Abandonment Rate by Scenario (Student A)")
    plt.ylabel("Rate")
    plt.savefig("outputs/abandon_rate_bar.png", dpi=200, bbox_inches="tight")
    plt.close()

    print("Done. See student_A/outputs/")

if __name__ == "__main__":
    main()
