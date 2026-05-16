import json
import os
import re

from groq import Groq

# ── Client setup ───────────────────────────────────────────────────────────────
def _get_client():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "GROQ_API_KEY not found. Set it in your .env or Hugging Face Space secrets."
        )
    return Groq(api_key=api_key)


MODEL = "llama3-70b-8192"


# ── Interpret query → chart spec ───────────────────────────────────────────────
def interpret_query(user_query: str, col_info: dict, chart_preference: str) -> dict | None:
    """
    Given a natural language query, return a chart spec dict:
    { chart_type, x, y, title }
    Returns None if no chart is appropriate.
    """
    cols = col_info["all_cols"]
    numeric = col_info["numeric_names"]
    categorical = col_info["categorical_names"]
    datetime_cols = col_info["datetime_names"]

    pref = "" if chart_preference == "Auto (AI decides)" else f"Preferred chart type: {chart_preference}."

    system_prompt = """You are a data visualization expert. Given a user query and dataset column info, 
    return a JSON chart specification with keys: chart_type, x, y (optional), title.
    chart_type must be one of: bar, line, scatter, histogram, box, heatmap.
    x and y must be valid column names from the dataset.
    Respond ONLY with valid JSON. No markdown, no explanation."""

    user_prompt = f"""User query: "{user_query}"
Dataset columns: {cols}
Numeric columns: {numeric}
Categorical columns: {categorical}
Datetime columns: {datetime_cols}
{pref}

Return a JSON chart spec. If no chart makes sense, return {{"chart_type": null}}."""

    try:
        client = _get_client()
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.1,
            max_tokens=200,
        )
        raw = response.choices[0].message.content.strip()
        # Strip markdown code fences if present
        raw = re.sub(r"```json|```", "", raw).strip()
        spec = json.loads(raw)
        if spec.get("chart_type") is None:
            return None
        return spec
    except Exception as e:
        print(f"[interpret_query error] {e}")
        return None


# ── Generate AI insight ────────────────────────────────────────────────────────
def get_ai_insight(user_query: str, df, col_info: dict, stats: dict) -> str:
    """
    Ask LLaMA 3 to answer the user's question based on dataset statistics.
    Returns a markdown-formatted insight string.
    """
    # Build compact context (avoid token blowout)
    stat_snippet = json.dumps(stats["numeric"], indent=None)[:2000]
    cat_snippet = json.dumps(stats["categorical"], indent=None)[:1000]

    system_prompt = """You are an expert data analyst. Given dataset statistics and a user question, 
    provide a concise, insightful analysis in 3-5 sentences. 
    Use numbers from the stats when relevant. Be specific, not generic.
    Do NOT use markdown headers. Bullet points are fine."""

    user_prompt = f"""Dataset shape: {stats['shape'][0]} rows × {stats['shape'][1]} columns
Columns: {col_info['all_cols']}

Numeric stats: {stat_snippet}
Categorical stats: {cat_snippet}

User question: "{user_query}"

Provide a clear, data-driven insight."""

    try:
        client = _get_client()
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.4,
            max_tokens=400,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"⚠️ Could not generate insight: {e}"
