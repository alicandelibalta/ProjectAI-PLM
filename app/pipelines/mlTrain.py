import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import joblib
from database.dbHandler import DatabaseHandler
from database.models import StepData
import os


class MLTrainPipeline:
    def __init__(self):
        self.db = DatabaseHandler()

    def run_training(self):
        # 1. Veriyi Veritabanından Çek
        records = self.db.get_all(StepData)
        if len(records) < 10:  # ML için en azından biraz veri lazım
            return "Yetersiz veri! Önce daha fazla STEP dosyası işlemlisin."

        # 2. DataFrame Hazırla
        df = pd.DataFrame(
            [
                {
                    "volume": r.volume,
                    "surface_area": r.surface_area,
                    "target": 1 if r.tolerance_status == "Pass" else 0,
                }
                for r in records
            ]
        )

        # 3. Veriyi BÖL (Train %80, Test %20)
        X = df[["volume", "surface_area"]]
        y = df["target"]
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )

        # 4. Modeli Eğit (Random Forest)
        model = RandomForestClassifier(n_estimators=100)
        model.fit(X_train, y_train)

        # 5. Modeli Test Et
        predictions = model.predict(X_test)
        score = accuracy_score(y_test, predictions)
        print(f"Model Başarısı: %{score * 100}")

        # 6. Modeli Kaydet (İleride kullanmak üzere)
        os.makedirs("app/storage/models", exist_ok=True)
        joblib.dump(model, "app/storage/models/tolerance_model.pkl")

        return "Model başarıyla eğitildi ve kaydedildi."
