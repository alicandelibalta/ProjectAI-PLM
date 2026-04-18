from dotenv import load_dotenv
from orchestrator import AppOrchestrator

# Çevresel değişkenleri en başta bir kez yükle
load_dotenv()


def main():
    # Motoru başlat
    app = AppOrchestrator()

    # Hazırlık yap (DB vb.)
    app.bootstrap()

    # İşi çalıştır
    app.run()


if __name__ == "__main__":
    main()
