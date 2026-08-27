import os
import polars as pl
from src.airport_digital_twin.application.ports.outbound import DataProcessingPort


class PolarsDataProcessor(DataProcessingPort):
    def __init__(self):
        # Conexión a la base de datos (Docker o local)
        self.db_uri = os.getenv(
            "DATABASE_URL",
            "postgresql://postgres:superpassword@localhost:5432/airport_db"
        )

    def clean_raw_data(self, input_table: str, output_table: str) -> dict[str, int]:
        # 1. Leemos de PostgreSQL en lugar de Parquet
        query = f"SELECT * FROM {input_table}"
        df = pl.read_database_uri(query, uri=self.db_uri, engine="adbc")
        initial_count = df.height

        # 2. Aplicamos tus mismas transformaciones (usamos .lazy() para mantener la eficiencia)
        cleaned = (
            df.lazy()
                .unique(subset=["flight_id"])
                .drop_nulls(subset=["scheduled_departure", "flight_id"])
                .with_columns(pl.col("passengers").fill_null(0))
                .collect()
        )

        # 3. Guardamos el resultado en una nueva tabla
        cleaned.write_database(
            table_name=output_table,
            connection=self.db_uri,
            if_table_exists="replace",
            engine="adbc"
        )

        final_count = cleaned.height
        return {"read": initial_count, "accepted": final_count, "rejected": initial_count - final_count}

    def engineer_features(self, curated_table: str, output_table: str, horizon_minutes: int) -> None:
        # 1. Leemos los datos limpios de la BD
        query = f"SELECT * FROM {curated_table}"
        df = pl.read_database_uri(query, uri=self.db_uri, engine="adbc")

        # 2. Tu misma lógica de 'feature engineering' intacta
        features = (
            df.lazy()
                .with_columns([
                pl.col("scheduled_departure").dt.hour().alias("hour_of_day"),
                pl.col("scheduled_departure").dt.weekday().alias("day_of_week"),
                (pl.col("delay_minutes") > 15).cast(pl.Int32).alias("target_delayed")
            ]).select(["flight_id", "hour_of_day", "day_of_week", "passengers", "target_delayed", "delay_minutes"])
                .collect()
        )

        # 3. Guardamos las características finales en la BD
        features.write_database(
            table_name=output_table,
            connection=self.db_uri,
            if_table_exists="replace",
            engine="adbc"
        )