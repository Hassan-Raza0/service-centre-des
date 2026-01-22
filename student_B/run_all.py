import os
import random
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import simpy

from des_model import ServiceCentrePriorityDES
import config as cfg

def arrival_iat(channel: str, arrival_scale: float) -> float:
    base = cfg.MEAN_IAT_MIN[channel] / arrival_scale
    return random.expovariate(1.0 / base)

def generator(env, centre: ServiceCentrePriorityDES, channel: str, arrival_scale: float):
    while True:
        yield env.timeout(arrival_iat(channel, arrival_scale))
        env.process(centre.process_job(channel))

def run_rep(seed: int, scenario_params: dict):
    random.seed(seed)
    np.random.seed(seed)

    env = simpy.Environment()
    centre = ServiceCentrePriorityDES(
        env=env,
        agents_phone=scenario_params["agents_phone"],
        agents_digital=scenario_params["agents_digital"],
        agents_omni=scenario_params["agents_omni"],
        service_mean=cfg.SERVICE_MEAN_MIN,
        service_sd=cfg.SERVICE_SD_MIN,
        priority_map=cfg.PRIORITY,
        warm_up=cfg.WARM_UP_MIN,
    )

    for ch in ["phone", "email", "chat"]:
        env.process(generator(env, centre, ch, scenario_params["arrival_scale"]))

    env.run(until=cfg.SIM_TIME_MIN)

    recs = [r for r in centre.records if r.arrived >= cfg.WARM_UP_MIN]
    waits = [(r.start_service - r.arrived) for r in recs]
    system_times = [(r.end_service - r.arrived) for r in recs]

    kpi = {
        "total": len(recs),
        "avg_wait": float(np.mean(waits)) if waits else 0.0,
        "p95_wait": float(np.percentile(waits, 95)) if waits else 0.0,
        "avg_system_time": float(np.mean(system_times)) if system_times else 0.0,
    }
    return kpi

def main():
    os.makedirs("outputs", exist_ok=True)

    rows = []
    for scen_name, params in cfg.SCENARIOS.items():
        for i in range(cfg.N_REPS):
            kpi = run_rep(seed=2000 + i, scenario_params=params)
            kpi["scenario"] = scen_name
            rows.append(kpi)

    df = pd.DataFrame(rows)
    df.to_csv("outputs/kpis_all_reps.csv", index=False)

    agg = df.groupby("scenario").agg({
        "avg_wait": "mean",
        "p95_wait": "mean",
        "avg_system_time": "mean",
        "total": "mean",
    }).reset_index()
    agg.to_csv("outputs/kpis_summary.csv", index=False)

    plt.figure()
    plt.bar(agg["scenario"], agg["avg_wait"])
    plt.title("Average Waiting Time by Scenario (Student B)")
    plt.ylabel("Minutes")
    plt.savefig("outputs/avg_wait_bar.png", dpi=200, bbox_inches="tight")
    plt.close()

    plt.figure()
    plt.bar(agg["scenario"], agg["avg_system_time"])
    plt.title("Average System Time by Scenario (Student B)")
    plt.ylabel("Minutes")
    plt.savefig("outputs/avg_system_time_bar.png", dpi=200, bbox_inches="tight")
    plt.close()

    print("Done. See student_B/outputs/")

if __name__ == "__main__":
    main()
