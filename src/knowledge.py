import json
import re
from functools import lru_cache

from src.config import KNOWLEDGE_PATH


@lru_cache(maxsize=1)
def load_knowledge() -> dict:
    with open(KNOWLEDGE_PATH, encoding="utf-8") as f:
        return json.load(f)


def get_crop_data(crop_name: str) -> dict | None:
    key = crop_name.strip().lower()
    for crop in load_knowledge().get("crops", []):
        if crop.get("crop") == key or crop.get("display_name", "").lower() == key:
            return crop
    return None


def get_stages_for_crop(crop_name: str) -> list[str]:
    crop = get_crop_data(crop_name)
    return crop.get("stages", []) if crop else []


def _tokenize(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def match_diseases(crop_name: str, symptoms: str, top_n: int = 3) -> list[dict]:
    crop = get_crop_data(crop_name)
    if not crop or not symptoms.strip():
        return []

    symptom_tokens = _tokenize(symptoms)
    scored: list[tuple[int, dict]] = []

    for disease in crop.get("common_diseases", []):
        disease_tokens: set[str] = set()
        for s in disease.get("symptoms", []):
            disease_tokens |= _tokenize(s)
        disease_tokens |= _tokenize(disease.get("name", ""))
        overlap = len(symptom_tokens & disease_tokens)
        if overlap > 0:
            scored.append((overlap, disease))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [d for _, d in scored[:top_n]]


def build_kb_snippet(crop_name: str, crop_stage: str, symptoms: str) -> tuple[str, list[str]]:
    crop = get_crop_data(crop_name)
    if not crop:
        return "No structured knowledge found for this crop.", []

    matched = match_diseases(crop_name, symptoms)
    matched_names = [d.get("name", "") for d in matched]

    lines = [
        f"Crop: {crop.get('display_name', crop_name)}",
        f"Ideal soil types: {', '.join(crop.get('ideal_soil', []))}",
        f"Water needs: {crop.get('water_needs', 'N/A')}",
        f"Soil improvements: {'; '.join(crop.get('soil_improvements', []))}",
        f"Daily tips: {'; '.join(crop.get('daily_tips', []))}",
    ]

    stage_activities = crop.get("monthly_activities", {})
    if crop_stage in stage_activities:
        lines.append(f"Activities for stage '{crop_stage}': {'; '.join(stage_activities[crop_stage])}")
    else:
        for stage, acts in stage_activities.items():
            lines.append(f"Stage '{stage}': {'; '.join(acts)}")

    if matched:
        lines.append("Likely matched issues from knowledge base:")
        for d in matched:
            lines.append(f"- {d.get('name')}: symptoms include {', '.join(d.get('symptoms', []))}")
            lines.append(f"  Organic: {'; '.join(d.get('organic_solution', []))}")
            lines.append(f"  Chemical reduction: {d.get('chemical_reduction', 'N/A')}")
    else:
        lines.append("Common diseases in KB:")
        for d in crop.get("common_diseases", [])[:3]:
            lines.append(f"- {d.get('name')}: {', '.join(d.get('symptoms', []))}")

    return "\n".join(lines), matched_names
