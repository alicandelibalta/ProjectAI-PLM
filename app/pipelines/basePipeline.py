class BasePipeline:
    def execute(self, step_entry, db):
        print(f"--- {self.__class__.__name__} Başlatıldı ---")
        try:
            result = self.run(step_entry, db) # Gerçek işi yapan alt sınıftaki metot
            return result
        except Exception as e:
            print(f"Hata oluştu: {e}")

    def run(self, step_entry, db):
        raise NotImplementedError("Bunu alt sınıfta yazmalısın!")