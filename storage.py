import json
from pathlib import Path


db_file = Path(__file__).parent / "db.json"

def load_db() -> dict:

    if not db_file.exists():
        return {
            "users": [],
            "expenses": [],
            "categories": []
        }
    with open(db_file, "r") as db:
        return json.load(db)

def save_db(data: dict) -> None:
    # Serialize before opening the file: if this fails, db.json is left untouched
    content = json.dumps(data, indent=4)

    with open(db_file, "w") as db:
        db.write(content)
