# Farmer is King – AI Crop Health Advisor

Streamlit app that gives farmers organic-first crop health advice for rice and vegetables, powered by **Groq LLM** and a local **JSON knowledge base**.

## Features

- Farmer input form (crop, stage, soil, irrigation, symptoms, inputs used)
- AI recommendations with structured sections (summary, issues, organic tips, soil, watering, schedule)
- JSON knowledge base for 8 crops (diseases, organic solutions, stage activities)
- Local history stored in `data/submissions.json`

## Supported crops

Rice, Tomato, Brinjal, Chilli, Onion, Potato, Okra

## Setup

1. **Clone and enter the project**

2. **Create a virtual environment (recommended)**

   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Add your Groq API key**

   Copy `.env.example` to `.env`:

   ```bash
   copy .env.example .env
   ```

   Edit `.env` and set:

   ```
   GROQ_API_KEY=your_key_here
   ```

   Or use Streamlit secrets (`.streamlit/secrets.toml`):

   ```toml
   groq_api_key = "your_key_here"
   ```

   Get a key at [https://console.groq.com](https://console.groq.com)

5. **Run the app**

   ```bash
   streamlit run app.py
   ```

## Project structure

```
farmer_is_king/
├── app.py                      # Streamlit UI
├── requirements.txt
├── data/
│   ├── crops_knowledge.json    # Domain knowledge
│   └── submissions.json        # Saved reports
└── src/
    ├── config.py
    ├── knowledge.py            # KB load & symptom matching
    ├── prompts.py
    ├── groq_client.py
    └── storage.py
```

## Disclaimer

This tool provides general agricultural guidance only. Always confirm diagnoses and chemical use with your local agriculture officer before applying treatments.
