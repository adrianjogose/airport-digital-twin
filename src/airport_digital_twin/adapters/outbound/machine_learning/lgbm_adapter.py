import lightgbm as lgb
import polars as pl
from sklearn.metrics import mean_absolute_error, roc_auc_score
from sklearn.model_selection import train_test_split

from src.airport_digital_twin.application.ports.outbound import MachineLearningPort


class LightGBMAdapter(MachineLearningPort):
    def train_classifier(self, features_path: str, model_path: str) -> dict[str, float]:
        df = pl.read_parquet(features_path).to_pandas()
        X = df[["hour_of_day", "day_of_week", "passengers"]]
        y = df["target_delayed"]

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)
        model = lgb.LGBMClassifier(n_estimators=50, random_state=42)
        model.fit(X_train, y_train)

        preds = model.predict_proba(X_test)[:, 1] # type: ignore
        auc = roc_auc_score(y_test, preds)
        model.booster_.save_model(model_path)
        return {"roc_auc": float(auc)}

    def train_regressor(self, features_path: str, model_path: str) -> dict[str, float]:
        df = pl.read_parquet(features_path).to_pandas()
        X = df[["hour_of_day", "day_of_week", "passengers"]]
        y = df["delay_minutes"]

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)
        model = lgb.LGBMRegressor(n_estimators=50, random_state=42)
        model.fit(X_train, y_train)

        preds = model.predict(X_test)
        mae = mean_absolute_error(y_test, preds)
        return {"mae": float(mae)}
