import os
from datetime import UTC, datetime, timedelta

import numpy as np
import polars as pl

from src.airport_digital_twin.application.ports.outbound import SimulationPort


class CausalSimulator(SimulationPort):
    def __init__(self):
        self.db_uri = os.getenv(
            "DATABASE_URL",
            "postgresql://postgres:superpassword@localhost:5432/airport_db"
        )

    def generate_ground_truth(self, n_flights: int, output_table: str) -> None:
        np.random.seed(42)
        base_time = datetime(2026, 1, 1, tzinfo=UTC)
        data = []
        aircraft_states: dict[str, datetime] = {}

        for i in range(n_flights):
            ac_id = f"AC_{i % 10}"
            sched_dep = base_time + timedelta(minutes=i * 30)
            avail_time = aircraft_states.get(ac_id, sched_dep)
            actual_dep = max(sched_dep, avail_time)

            if np.random.rand() < 0.1: actual_dep += timedelta(minutes=np.random.randint(15, 120))

            delay = (actual_dep - sched_dep).total_seconds() / 60.0
            actual_arr = actual_dep + timedelta(minutes=90)
            aircraft_states[ac_id] = actual_arr + timedelta(minutes=45)

            data.append({
                "flight_id": f"FL{i}", "aircraft_id": ac_id,
                "scheduled_departure": sched_dep, "actual_departure": actual_dep,
                "delay_minutes": delay, "passengers": np.random.randint(50, 200)
            })

        # Guardamos en PostgreSQL
        pl.DataFrame(data).write_database(
            table_name=output_table,
            connection=self.db_uri,
            if_table_exists="replace",
            engine="adbc"
        )

    def corrupt_data(self, truth_table: str, raw_table: str, rate: float) -> None:
        # Leemos de PostgreSQL
        query = f"SELECT * FROM {truth_table}"
        df = pl.read_database_uri(query, uri=self.db_uri, engine="adbc")
        corrupted = df.sample(fraction=1.0 + rate, with_replacement=True, seed=42)
        corrupted = corrupted.with_columns(
            pl.when(pl.Series(np.random.rand(len(corrupted))) < rate)
                .then(None).otherwise(pl.col("passengers")).alias("passengers")
        )

        corrupted.write_database(
            table_name=raw_table,
            connection=self.db_uri,
            if_table_exists="replace",
            engine="adbc"
        )