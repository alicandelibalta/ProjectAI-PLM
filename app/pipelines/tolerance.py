import joblib
import os
from database.dbHandler import DatabaseHandler
from database.models import StepData
from services.volumeCalculate import VolumeService


class TolerancePipeline:
    def __init__(self):
        self.db = DatabaseHandler()
        self.model_path = "app/storage/models/tolerance_model.pkl"
        self.model = None

        # Eğer eğitilmiş bir model varsa yükle
        if os.path.exists(self.model_path):
            self.model = joblib.load(self.model_path)

    def run(self, file_path):
        # 1. Servisi kullan: Hacim ve Yüzey Alanı hesapla
        results = VolumeService.process_step_file(file_path)

        if results["status"] == "Failure":
            return f"Hata: {results['error']}"

        # 2. ML Tahmini (Model varsa)
        status = "Pending"  # Varsayılan
        score = 0.0

        if self.model:
            # Modelin beklediği formatta veriyi hazırla
            prediction_data = [[results["volume"], results["surface_area"]]]
            prediction = self.model.predict(prediction_data)
            score = self.model.predict_proba(prediction_data).max()  # Tahmin güveni
            status = "Pass" if prediction[0] == 1 else "Fail"
        else:
            # Model yoksa kural tabanlı basit bir kontrol yap (Geçici)
            if results["volume"] > 0:
                status = "Processed"

        # 3. DB'ye Kaydet (Generic Handler ile)
        new_record = StepData(
            file_name=results["file_name"],
            volume=results["volume"],
            surface_area=results["surface_area"],
            tolerance_status=status,
            prediction_score=score,
        )
        self.db.create(new_record)

        return f"✔ {results['file_name']} işlendi. Karar: {status} (%{score*100:.1f})"
