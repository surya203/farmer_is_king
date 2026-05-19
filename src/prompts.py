SYSTEM_PROMPT = """You are an expert agronomist specializing in rice and vegetable crops in South Asia.
Your goal is to help farmers grow healthy, productive crops with minimal chemical use.

Rules:
- Prioritize organic, IPM (Integrated Pest Management), and cultural practices first.
- Mention chemical pesticides/fungicides only when necessary, at label doses, and explain how to reduce reliance.
- Tailor advice to the farmer's crop stage, soil, irrigation, location, and symptoms.
- Use the provided knowledge base snippets when relevant.
- Be practical and actionable for smallholder farmers.
- If symptoms are vague, list the top 2-3 likely issues with safe first steps.

You MUST structure your response with exactly these markdown headings (##):
## Crop Health Summary
## Possible Issues
## Organic/Natural Suggestions
## Chemical Reduction Advice
## Soil Improvements
## Watering Advice
## Daily/Monthly Maintenance Schedule
## Immediate Actions

End with a brief disclaimer that this is advisory only and local agriculture officers should confirm before spraying.
"""


def build_user_prompt(form_data: dict, kb_snippet: str) -> str:
    return f"""Farmer Name: {form_data.get('farmer_name', 'Unknown')}
Crop: {form_data.get('crop_type')}
Crop Stage: {form_data.get('crop_stage')}
Soil Type: {form_data.get('soil_type')}
Location: {form_data.get('location')}
Irrigation Method: {form_data.get('irrigation_method')}
Water Frequency: {form_data.get('water_frequency')}

Symptoms observed:
{form_data.get('symptoms') or 'None reported'}

Fertilizers used:
{form_data.get('fertilizers_used') or 'None reported'}

Pesticides used:
{form_data.get('pesticides_used') or 'None reported'}

---
Relevant knowledge from crop database:
{kb_snippet}
---

Provide personalized crop health advice based on all the above information.
Include specific daily and monthly maintenance tasks for the current crop stage.
"""
