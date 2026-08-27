from typing import Any
from src.airport_digital_twin.application.ports.outbound import (
    DataProcessingPort,
    MachineLearningPort,
    SimulationPort,
)


class RunDemoUseCase:
    def __init__(self, sim: SimulationPort, proc: DataProcessingPort, ml: MachineLearningPort):
        self.sim = sim
        self.proc = proc
        self.ml = ml

    def execute(self) -> dict[str, Any]:
        # Usamos nombres de tablas en PostgreSQL en lugar de archivos
        self.sim.generate_ground_truth(1000, "truth_flights")
        self.sim.corrupt_data("truth_flights", "raw_flights", rate=0.15)

        stats = self.proc.clean_raw_data("raw_flights", "curated_flights")
        self.proc.engineer_features("curated_flights", "features_flights", 60)


        cls_metrics = self.ml.train_classifier("features_flights", "clf.txt")
        reg_metrics = self.ml.train_regressor("features_flights", "reg.txt")

        return {"cleaning": stats, "classification": cls_metrics, "regression": reg_metrics}