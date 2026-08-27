import os
import polars as pl
import lightgbm as lgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, mean_absolute_error

from src.airport_digital_twin.application.ports.outbound import MachineLearningPort

class LightGBMAdapter(MachineLearningPort):
    def __init__(self):
        # Conectamos a la base de datos
        self.db_uri = os.getenv(
            "DATABASE_URL",
            "postgresql://postgres:superpassword@localhost:5432/airport_db"
        )

    def train_classifier(self, features_table: str, model_path: str) -> dict[str, float]:
        # 1. Leemos de PostgreSQL y pasamos a Pandas
        query = f"SELECT * FROM {features_table}"
        df = pl.read_database_uri(query, uri=self.db_uri, engine="adbc").to_pandas()
        # 2. Separamos variables (X) y objetivo (y)
        X = df[["hour_of_day", "day_of_week", "passengers"]]
        y = df["target_delayed"]

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        # 3. Entrenamos
        clf = lgb.LGBMClassifier(random_state=42, verbose=-1)
        clf.fit(X_train, y_train)
        clf.booster_.save_model(model_path)

        # 4. Calculamos métricas (ROC-AUC)
        preds = clf.predict_proba(X_test)[:, 1]
        auc = roc_auc_score(y_test, preds)

        return {"roc_auc": float(auc)}

    def train_regressor(self, features_table: str, model_path: str) -> dict[str, float]:
        # 1. Leemos de PostgreSQL y pasamos a Pandas
        query = f"SELECT * FROM {features_table}"
        df = pl.read_database_uri(query, uri=self.db_uri, engine="adbc").to_pandas()
        # 2. Separamos variables (X) y objetivo (y)
        X = df[["hour_of_day", "day_of_week", "passengers"]]
        y = df["delay_minutes"]

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        # 3. Entrenamos
        reg = lgb.LGBMRegressor(random_state=42, verbose=-1)
        reg.fit(X_train, y_train)
        reg.booster_.save_model(model_path)

        # 4. Calculamos métricas (MAE)
        preds = reg.predict(X_test)
        mae = mean_absolute_error(y_test, preds)

        return {"mae": float(mae)}