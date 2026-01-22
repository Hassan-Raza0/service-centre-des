import simpy
import random
import math
from dataclasses import dataclass
from typing import Dict, List, Optional

@dataclass
class JobRecord:
    channel: str
    arrived: float
    start_service: Optional[float]
    end_service: Optional[float]
    abandoned: bool
    served_by: Optional[str]  # "phone", "digital", "omni"

def clipped_normal(mean: float, sd: float, lower: float = 0.1) -> float:
    x = random.gauss(mean, sd)
    return max(lower, x)

class ServiceCentreDES:
    """
    Multi-channel DES:
      - phone agents serve phone
      - digital agents serve email+chat
      - omni agents can serve any
    Includes abandonment (reneging) for realism.
    """
    def __init__(
        self,
        env: simpy.Environment,
        agents_phone: int,
        agents_digital: int,
        agents_omni: int,
        service_mean: Dict[str, float],
        service_sd: Dict[str, float],
        abandon_max_wait: Dict[str, float],
        warm_up: float,
    ):
        self.env = env
        self.phone_pool = simpy.Resource(env, capacity=agents_phone)
        self.digital_pool = simpy.Resource(env, capacity=agents_digital)
        self.omni_pool = simpy.Resource(env, capacity=agents_omni)

        self.service_mean = service_mean
        self.service_sd = service_sd
        self.abandon_max_wait = abandon_max_wait
        self.warm_up = warm_up

        self.records: List[JobRecord] = []

    def _select_pools(self, channel: str):
        # Primary pool + fallback to omni
        if channel == "phone":
            return [("phone", self.phone_pool), ("omni", self.omni_pool)]
        if channel in ("email", "chat"):
            return [("digital", self.digital_pool), ("omni", self.omni_pool)]
        raise ValueError("Unknown channel")

    def process_job(self, channel: str):
        arrived = self.env.now
        rec = JobRecord(channel=channel, arrived=arrived, start_service=None, end_service=None,
                        abandoned=False, served_by=None)

        pools = self._select_pools(channel)
        max_wait = self.abandon_max_wait[channel]

        # Try primary first, then omni if primary busy too long.
        # We model this by requesting both with a priority order via retry.
        for pool_name, pool in pools:
            req = pool.request()
            # Wait either for resource or abandonment timeout
            res = yield req | self.env.timeout(max_wait)
            if req in res:
                # got resource
                start = self.env.now
                rec.start_service = start
                rec.served_by = pool_name
                svc = clipped_normal(self.service_mean[channel], self.service_sd[channel], lower=0.2)
                yield self.env.timeout(svc)
                rec.end_service = self.env.now
                pool.release(req)
                break
            else:
                # timed out waiting
                pool.release(req)  # safe even if not acquired
                continue

        if rec.start_service is None:
            rec.abandoned = True

        self.records.append(rec)
