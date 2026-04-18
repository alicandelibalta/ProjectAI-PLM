import os
import glob
from database.dbHandler import DatabaseHandler
from database.models import Base, StepData
from services.volumeCalculate import VolumeService
from pipelines.tolerance import TolerancePipeline


class AppOrchestrator:
    def __init__(self):
        self.db = DatabaseHandler()
        self.step_dir = os.getenv("STEP_DATA_PATH")
        self.pipelines = [TolerancePipeline()]

    def bootstrap(self):
        print("Sistem başlatılıyor...")
        Base.metadata.create_all(bind=self.db.engine)
        self.db.migrate_schema()

    def run(self):
        if not self.step_dir or not os.path.exists(self.step_dir):
            print(f"Hata: {self.step_dir} yolu bulunamadı!")
            return

        files = glob.glob(os.path.join(self.step_dir, "*.step")) + glob.glob(
            os.path.join(self.step_dir, "*.stp")
        )

        for file_path in files:
            file_name = os.path.basename(file_path)
            try:
                results = VolumeService.process_step_file(file_path)
                if results["status"] == "Success":
                    step_entry = StepData(
                        file_name=results["file_name"],
                        volume=results["volume"],
                        surface_area=results["surface_area"],
                    )
                    self.db.create(step_entry)
                    for pipe in self.pipelines:
                        pipe.run(step_entry, self.db)
            except Exception as e:
                print(f"!! Hata: {file_name} -> {e}")
