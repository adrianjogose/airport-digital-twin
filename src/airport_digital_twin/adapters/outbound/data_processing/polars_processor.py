import polars as pl

from src.airport_digital_twin.application.ports.outbound import DataProcessingPort


class PolarsDataProcessor(DataProcessingPort):
    def clean_raw_data(self, input_path: str, output_path: str) -> dict[str, int]:
        q = pl.scan_parquet(input_path)
        initial_count = q.select(pl.len()).collect().item()

        cleaned = (
            q.unique(subset=["flight_id"])
             .drop_nulls(subset=["scheduled_departure", "flight_id"])
             .with_columns(pl.col("passengers").fill_null(0))
        )
        cleaned.sink_parquet(output_path)

        final_count = pl.scan_parquet(output_path).select(pl.len()).collect().item()
        return {"read": initial_count, "accepted": final_count, "rejected": initial_count - final_count}

    def engineer_features(self, curated_path: str, output_path: str, horizon_minutes: int) -> None:
        q = pl.scan_parquet(curated_path)
        features = q.with_columns([
            pl.col("scheduled_departure").dt.hour().alias("hour_of_day"),
            pl.col("scheduled_departure").dt.weekday().alias("day_of_week"),
            (pl.col("delay_minutes") > 15).cast(pl.Int32).alias("target_delayed")
        ]).select(["flight_id", "hour_of_day", "day_of_week", "passengers", "target_delayed", "delay_minutes"])

        features.sink_parquet(output_path)
