from __future__ import annotations

from dataclasses import dataclass

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

from bot.features.indicators import FEATURE_COLUMNS


@dataclass
class TrainingResult:
    accuracy: float
    report: str


class TrendModel:
    def __init__(self, random_state: int = 42) -> None:
        self.model = RandomForestClassifier(
            n_estimators=200,
            max_depth=6,
            random_state=random_state,
        )

    def train(self, df: pd.DataFrame, test_size: float = 0.2, random_state: int = 42) -> TrainingResult:
        x = df[FEATURE_COLUMNS]
        y = df["target"]
        x_train, x_test, y_train, y_test = train_test_split(
            x, y, test_size=test_size, random_state=random_state, shuffle=False
        )
        self.model.fit(x_train, y_train)
        preds = self.model.predict(x_test)
        acc = accuracy_score(y_test, preds)
        rep = classification_report(y_test, preds, zero_division=0)
        return TrainingResult(accuracy=acc, report=rep)

    def predict_up_probability(self, row: pd.Series) -> float:
        features = pd.DataFrame([row[FEATURE_COLUMNS].to_dict()], columns=FEATURE_COLUMNS)
        probs = self.model.predict_proba(features)[0]
        return float(probs[1])

    def save(self, path: str) -> None:
        joblib.dump(self.model, path)

    def load(self, path: str) -> None:
        self.model = joblib.load(path)
