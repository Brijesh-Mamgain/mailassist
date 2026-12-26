from pathlib import Path

import yaml
from dotenv import load_dotenv
from src.database.db_connection import init_db

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR.parent / ".env")


def load_config():
    with open(BASE_DIR / "config.yaml", "r") as file:
        return yaml.safe_load(file)


def main():
    config = load_config()

    print(f"Starting {config['app']['name']}...")
    print(f"Environment: {config['app']['environment']}")
    print("Configuration loaded successfully!")

    init_db()
    print("Database initialized successfully!")


if __name__ == "__main__":
    main()