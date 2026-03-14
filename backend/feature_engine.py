import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


def load_json(filename):

    path = DATA_DIR / filename

    if not path.exists():
        return []

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# Load ultrasound feature dataset
features_dataset = load_json("ultrasound_features.json")


def detect_feature_diseases(text):

    text = text.lower()

    detected_diseases = []

    for item in features_dataset:

        feature = item.get("feature", "").lower()

        if feature in text:

            diseases = item.get("possible_diseases", [])

            for disease in diseases:

                if disease not in detected_diseases:
                    detected_diseases.append(disease)

    return detected_diseases