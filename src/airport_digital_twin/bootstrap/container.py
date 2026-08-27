from src.airport_digital_twin.adapters.outbound.data_processing.polars_processor import (
    PolarsDataProcessor,
)
from src.airport_digital_twin.adapters.outbound.machine_learning.lgbm_adapter import LightGBMAdapter
from src.airport_digital_twin.adapters.outbound.simulation.simulator import CausalSimulator
from src.airport_digital_twin.application.use_cases.run_demo import RunDemoUseCase


def get_demo_use_case() -> RunDemoUseCase:
    return RunDemoUseCase(CausalSimulator(), PolarsDataProcessor(), LightGBMAdapter())
