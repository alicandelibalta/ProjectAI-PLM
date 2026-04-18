from dotenv import load_dotenv
from orchestrator import AppOrchestrator

load_dotenv()


def main():
    app = AppOrchestrator()
    app.bootstrap()
    app.run()


if __name__ == "__main__":
    main()  # main dosyasını sadece buradan başlatmak için güvenlik amaçlı
