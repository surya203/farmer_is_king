from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
KNOWLEDGE_PATH = DATA_DIR / "crops_knowledge.json"
SUBMISSIONS_PATH = DATA_DIR / "submissions.json"

GROQ_MODEL = "llama-3.3-70b-versatile"

CROP_OPTIONS = [
    "Rice",
    "Tomato",
    "Brinjal",
    "Chilli",
    "Onion",
    "Potato",
    "Okra",
]

SOIL_OPTIONS = [
    "Clay",
    "Clay Loam",
    "Loamy",
    "Sandy",
    "Sandy Loam",
    "Silt Loam",
    "Red Soil",
    "Black Soil",
    "Alluvial",
]

IRRIGATION_OPTIONS = [
    "Flood",
    "Drip",
    "Sprinkler",
    "Furrow",
    "Rain-fed",
    "Manual / Bucket",
]

WATER_FREQUENCY_OPTIONS = [
    "Daily",
    "Alternate days",
    "Twice a week",
    "Weekly",
    "As needed (rain-fed)",
]
