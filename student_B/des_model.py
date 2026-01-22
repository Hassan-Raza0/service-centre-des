import simpy
import random
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

@dataclass
class JobRecord:
    channel: str
    arrived: float
    start_service: Optional[float]
    end_service: Optional[float]
    served_by: Optional[str]

def clipped_normal(mean: float, sd: float, lower: float = 0.1) -> float:
    x = random.gauss(mean, sd)
    return max(lower, x)

class ServiceCentrePriorityDES:
    """
    Student B variant:
      - NO abandonment
      - Priority-based queueing using PriorityResource
      - Different staffing strategy in scenarios
    """
    def __init__(
        self,
        env: simpy.Environment,
        agents_phone: int,
        agents_digital: int,
        agents_omni: int,
        service_mean: Dict[str, float],
        service_sd: Dict[str, float],
        priority_map: Dict[str, int],
        warm_up: float,
    ):
        self.env = env
        self.phone_pool = simpy.PriorityResource(env, capacity=agents_phone)
        self.digital_pool = simpy.PriorityResource(env, capacity=agents_digital)
        self.omni_pool = simpy.PriorityResource(env, capacity=agents_omni)

        self.service_mean = service_mean
        self.service_sd = service_sd
        self.priority_map = priority_map
        self.warm_up = warm_up
        self.records: List[JobRecord] = []

    def _select_pools(self, channel: str):
        if channel == "phone":
            return [("phone", self.phone_pool), ("omni", self.omni_pool)]
        if channel in ("email", "chat"):
            return [("digital", self.digital_pool), ("omni", self.omni_pool)]
        raise ValueError("Unknown channel")

    def process_job(self, channel: str):
        arrived = self.env.now
        rec = JobRecord(channel=channel, arrived=arrived, start_service=None, end_service=None, served_by=None)
        pr = self.priority_map[channel]

        pools = self._select_pools(channel)

        # Request primary; if it is congested, fallback to omni (still priority-aware)
        for pool_name, pool in pools:
            req = pool.request(priority=pr)
            yield req
            rec.start_service = self.env.now
            rec.served_by = pool_name
            svc = clipped_normal(self.service_mean[channel], self.service_sd[channel], lower=0.2)
            yield self.env.timeout(svc)
            rec.end_service = self.env.now
            pool.release(req)
            break

        self.records.append(rec)
