import os
import sys
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

load_dotenv(ROOT / ".env")

from src.config import (  # noqa: E402
    CROP_OPTIONS,
    IRRIGATION_OPTIONS,
    SOIL_OPTIONS,
    WATER_FREQUENCY_OPTIONS,
)
from src.groq_client import get_advice, get_api_key  # noqa: E402
from src.knowledge import build_kb_snippet, get_stages_for_crop  # noqa: E402
from src.prompts import SYSTEM_PROMPT, build_user_prompt  # noqa: E402
from src.storage import append_record, get_history  # noqa: E402

st.set_page_config(
    page_title="Farmer is King – Crop Health Advisor",
    page_icon="🌾",
    layout="wide",
)

st.title("🌾 Farmer is King – AI Crop Health Advisor")
st.caption("Organic-first crop advice for rice and vegetables | Powered by Groq LLM")


def _resolve_api_key() -> str | None:
    key = get_api_key()
    if key:
        return key
    try:
        return st.secrets.get("groq_api_key")
    except Exception:
        return None


def _set_api_key_from_secrets() -> None:
    secret = _resolve_api_key()
    if secret and not os.environ.get("GROQ_API_KEY"):
        os.environ["GROQ_API_KEY"] = secret


def render_form() -> dict | None:
    with st.form("farmer_form", clear_on_submit=False):
        col1, col2 = st.columns(2)

        with col1:
            farmer_name = st.text_input("Farmer Name *", placeholder="e.g. Ramesh Kumar")
            crop_type = st.selectbox("Crop Type *", CROP_OPTIONS)
            stages = get_stages_for_crop(crop_type)
            crop_stage = st.selectbox(
                "Crop Stage *",
                stages if stages else ["Not specified"],
            )
            soil_type = st.selectbox("Soil Type *", SOIL_OPTIONS)
            location = st.text_input("Location *", placeholder="e.g. Andhra Pradesh, Guntur")

        with col2:
            irrigation_method = st.selectbox("Irrigation Method *", IRRIGATION_OPTIONS)
            water_frequency = st.selectbox("Water Frequency *", WATER_FREQUENCY_OPTIONS)
            symptoms = st.text_area(
                "Symptoms (if any)",
                placeholder="e.g. brown spots on leaves, wilting, holes in fruits",
                height=100,
            )
            fertilizers_used = st.text_area(
                "Fertilizers Used",
                placeholder="e.g. Urea, DAP, compost",
                height=70,
            )
            pesticides_used = st.text_area(
                "Pesticides Used",
                placeholder="e.g. none, neem oil, specific product names",
                height=70,
            )

        submitted = st.form_submit_button("Get Crop Health Advice", type="primary", use_container_width=True)

    if not submitted:
        return None

    required = {
        "Farmer Name": farmer_name,
        "Location": location,
    }
    missing = [k for k, v in required.items() if not (v and str(v).strip())]
    if missing:
        st.error(f"Please fill required fields: {', '.join(missing)}")
        return None

    return {
        "farmer_name": farmer_name.strip(),
        "crop_type": crop_type,
        "crop_stage": crop_stage,
        "soil_type": soil_type,
        "location": location.strip(),
        "irrigation_method": irrigation_method,
        "water_frequency": water_frequency,
        "symptoms": symptoms.strip(),
        "fertilizers_used": fertilizers_used.strip(),
        "pesticides_used": pesticides_used.strip(),
    }


def render_kb_fallback(form_data: dict, kb_snippet: str, kb_matches: list[str]) -> str:
    return f"""## Crop Health Summary
Based on local knowledge base for **{form_data['crop_type']}** at stage **{form_data['crop_stage']}**.
LLM is unavailable — showing knowledge-base guidance only.

## Possible Issues
{', '.join(kb_matches) if kb_matches else 'Review symptoms and match against common diseases in KB.'}

## Organic/Natural Suggestions
See knowledge base excerpt below.

## Chemical Reduction Advice
Use chemicals only when organic/IPM methods fail; always follow label doses.

## Soil Improvements
Refer to KB snippet.

## Watering Advice
Refer to KB snippet.

## Daily/Monthly Maintenance Schedule
See stage-specific activities in KB snippet.

## Immediate Actions
1. Scout the field today and note symptom spread.
2. Remove visibly infected plant parts where safe.
3. Contact local agriculture officer for confirmation before spraying.

---
**Knowledge base excerpt:**
{kb_snippet}
"""


def render_history_tab() -> None:
    st.subheader("Past Reports")
    filter_name = st.text_input("Filter by farmer name (optional)", key="history_filter")
    records = get_history(filter_name if filter_name else None)

    if not records:
        st.info("No saved reports yet. Submit the form to get your first advice.")
        return

    for rec in records:
        inp = rec.get("input", {})
        label = (
            f"{rec.get('date')} {rec.get('time', '')} | "
            f"{inp.get('crop_type', '?')} | {rec.get('farmer_name', '?')}"
        )
        with st.expander(label):
            st.markdown("**Input**")
            st.json(inp)
            if rec.get("kb_matches"):
                st.markdown(f"**KB matches:** {', '.join(rec['kb_matches'])}")
            st.markdown("**Recommendations**")
            st.markdown(rec.get("recommendations", ""))
            st.download_button(
                "Download report",
                data=rec.get("recommendations", ""),
                file_name=f"crop_report_{rec.get('id', 'report')}.md",
                mime="text/markdown",
                key=f"dl_{rec.get('id')}",
            )


def main() -> None:
    _set_api_key_from_secrets()

    if not _resolve_api_key():
        st.warning(
            "Set **GROQ_API_KEY** in `.env` or `groq_api_key` in `.streamlit/secrets.toml` "
            "to enable AI advice. KB-only fallback will be used otherwise."
        )

    tab_advice, tab_history = st.tabs(["New Advice", "History"])

    with tab_advice:
        form_data = render_form()

        if form_data:
            kb_snippet, kb_matches = build_kb_snippet(
                form_data["crop_type"],
                form_data["crop_stage"],
                form_data["symptoms"],
            )

            with st.spinner("Analyzing crop health with AI..."):
                try:
                    user_prompt = build_user_prompt(form_data, kb_snippet)
                    recommendations = get_advice(SYSTEM_PROMPT, user_prompt)
                except Exception as e:
                    st.warning(f"AI unavailable ({e}). Showing knowledge-base fallback.")
                    recommendations = render_kb_fallback(form_data, kb_snippet, kb_matches)

            record = append_record(
                form_data["farmer_name"],
                form_data,
                recommendations,
                kb_matches,
            )

            st.success(f"Report saved (ID: {record['id']})")

            if kb_matches:
                st.info(f"Knowledge base matched: {', '.join(kb_matches)}")

            st.markdown("---")
            st.markdown(recommendations)

            st.download_button(
                "Download this report",
                data=recommendations,
                file_name=f"crop_report_{record['id']}.md",
                mime="text/markdown",
            )

    with tab_history:
        render_history_tab()


if __name__ == "__main__":
    main()
