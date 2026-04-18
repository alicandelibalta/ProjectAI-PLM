from sqlalchemy import create_engine, update, delete, text 
from sqlalchemy.orm import sessionmaker
import os

class DatabaseHandler:
    def __init__(self):
        db_url = f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
        self.engine = create_engine(db_url)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        
        
    def migrate_schema(self):
        """Mevcut tabloyu silmeden eksik kolonları ekler."""
        print("Veritabanı şeması kontrol ediliyor...")
        commands = [
            "ALTER TABLE step_data ADD COLUMN IF NOT EXISTS surface_area FLOAT;",
            "ALTER TABLE step_data ADD COLUMN IF NOT EXISTS tolerance_status VARCHAR(100);",
            "ALTER TABLE step_data ADD COLUMN IF NOT EXISTS prediction_score FLOAT;"
        ]
        
        with self.engine.connect() as conn:
            with conn.begin(): # Transaction başlatır, hata olursa geri alır
                for cmd in commands:
                    conn.execute(text(cmd))
        print("Şema güncel: Eksik kolonlar (varsa) eklendi.")
        
        
    # --- CREATE (Oluşturma) ---
    def create(self, data_object):
        """Herhangi bir model nesnesini DB'ye kaydeder."""
        with self.SessionLocal() as session:
            try:
                session.add(data_object)
                session.commit()
                session.refresh(data_object)
                return data_object
            except Exception as e:
                session.rollback()
                print(f"Ekleme Hatası: {e}")
                raise

    # --- READ (Okuma) ---
    def get_all(self, model):
        """Bir tablodaki tüm kayıtları liste olarak döner."""
        with self.SessionLocal() as session:
            return session.query(model).all()

    def get_by_filter(self, model, **kwargs):
        """
        Örn: get_by_filter(StepData, file_name="parca.step")
        Belirli kriterlere göre ilk eşleşen kaydı döner.
        """
        with self.SessionLocal() as session:
            return session.query(model).filter_by(**kwargs).first()

    # --- UPDATE (Güncelleme) ---
    def update(self, model, id, **updates):
        """
        Örn: update(StepData, 5, volume=120.5, tolerance_status="Error")
        ID'si verilen kaydı gönderilen sözlükteki verilerle günceller.
        """
        with self.SessionLocal() as session:
            try:
                query = session.query(model).filter(model.id == id)
                if query.first():
                    query.update(updates)
                    session.commit()
                    return True
                return False
            except Exception as e:
                session.rollback()
                print(f"Güncelleme Hatası: {e}")
                return False

    # --- DELETE (Silme) ---
    def delete(self, model, id):
        """ID'si verilen kaydı veritabanından siler."""
        with self.SessionLocal() as session:
            try:
                obj = session.query(model).get(id)
                if obj:
                    session.delete(obj)
                    session.commit()
                    return True
                return False
            except Exception as e:
                session.rollback()
                print(f"Silme Hatası: {e}")
                return False