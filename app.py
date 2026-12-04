import base64
import json
import os
import re

import requests
from io import BytesIO

import streamlit as st
from PIL import Image

st.set_page_config(
    page_title="FoodCal AI | Calorie Estimator",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .main {background: #fbfcfa;}
    .hero {
        padding: 1.5rem 1.7rem;
        border-radius: 18px;
        background: linear-gradient(120deg, #e8f5e9, #f1f8e9);
        border: 1px solid #d7ead8;
        margin-bottom: 1.2rem;
    }
    .hero h1 {margin: 0; color: #1b5e20; font-size: 2.1rem;}
    .hero p {margin: .45rem 0 0 0; color: #385b3b;}
    .metric-card {
        background: white; border: 1px solid #e5e9e5; border-radius: 14px;
        padding: 1rem; text-align: center; min-height: 110px;
    }
    .metric-label {color: #5f6b61; font-size: .9rem;}
    .metric-value {font-size: 1.7rem; font-weight: 700; color: #1b5e20;}
    .small-note {color: #68736a; font-size: .85rem;}
    div.stButton > button {border-radius: 10px; font-weight: 600;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1>🥗 FoodCal AI</h1>
  <p>Upload a meal photo and get an AI-powered estimate of calories and nutrition.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("About FoodCal AI")
    st.write("An image-based food and nutrition estimation project.")
    st.markdown("---")
    st.subheader("How it works")
    st.write("1. Upload a food image")
    st.write("2. AI identifies visible food items")
    st.write("3. Review estimated portions and nutrition")
    st.markdown("---")
    st.caption("Estimates are for learning and general information, not medical advice.")

def get_api_key():
    key = None
    try:
        key = st.secrets.get("GEMINI_API_KEY", None)
    except Exception:
        pass
    return key or os.environ.get("GEMINI_API_KEY")

def extract_json(text):
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text)
    return json.loads(text)

def analyze_food(image_bytes, mime_type, api_key):
    endpoint = (
        "https://generativelanguage.googleapis.com/v1beta/"
        "models/gemini-3.5-flash-lite:generateContent"
    )
    prompt = """
You are a careful food nutrition estimation assistant. Inspect the uploaded food photo.
Identify only food that is reasonably visible. Estimate portions using visual clues.
Do not claim exact measurement. If the food or portion is unclear, say so and use a broad estimate.
Return ONLY valid JSON with this exact structure:
{
  "meal_name": "short overall meal description",
  "items": [
    {
      "food": "food name",
      "portion": "estimated portion in common units or grams",
      "calories_kcal": 0,
      "protein_g": 0,
      "carbs_g": 0,
      "fat_g": 0,
      "fiber_g": 0,
      "confidence": "Low, Medium, or High",
      "notes": "brief assumptions about preparation or portion"
    }
  ],
  "total": {
    "calories_kcal": 0,
    "protein_g": 0,
    "carbs_g": 0,
    "fat_g": 0,
    "fiber_g": 0
  },
  "assumptions": ["important visual or portion assumptions"],
  "limitations": "one sentence explaining uncertainty"
}
All nutrition values must be non-negative numbers. Use realistic approximate values. Sum the item values into total.
Do not provide a medical diagnosis or dietary prescription.
"""
    image_data = base64.b64encode(image_bytes).decode("utf-8")
    payload = {
        "contents": [{
            "parts": [
                {"text": prompt},
                {"inline_data": {"mime_type": mime_type, "data": image_data}},
            ]
        }],
        "generationConfig": {
            "responseMimeType": "application/json",
            "temperature": 0.2,
        },
    }
    response = requests.post(
        endpoint,
        params={"key": api_key},
        json=payload,
        timeout=120,
    )
    if not response.ok:
        try:
            detail = response.json().get("error", {}).get("message", response.text)
        except Exception:
            detail = response.text
        raise RuntimeError(f"Gemini API error ({response.status_code}): {detail}")

    body = response.json()
    candidates = body.get("candidates", [])
    if not candidates:
        raise RuntimeError("Gemini returned no analysis. Please try another image.")
    parts = candidates[0].get("content", {}).get("parts", [])
    response_text = "".join(part.get("text", "") for part in parts)
    if not response_text.strip():
        raise RuntimeError("Gemini returned an empty response. Please try again.")
    return extract_json(response_text)

uploaded = st.file_uploader(
    "Upload a photo of your food",
    type=["jpg", "jpeg", "png", "webp"],
    help="For better estimates, use a clear, well-lit photo showing the full serving.",
)

if uploaded:
    try:
        raw_bytes = uploaded.getvalue()
        image = Image.open(BytesIO(raw_bytes)).convert("RGB")
        col1, col2 = st.columns([1, 1.15], gap="large")
        with col1:
            st.subheader("Your food image")
            st.image(image, use_container_width=True)
            st.caption(f"Image: {uploaded.name} · {image.width} × {image.height} pixels")
        with col2:
            st.subheader("Nutrition analysis")
            st.write("Select **Estimate nutrition** to analyse this image.")
            if st.button("✨ Estimate nutrition", type="primary", use_container_width=True):
                api_key = get_api_key()
                if not api_key:
                    st.error(
                        "Gemini API key not found. Add GEMINI_API_KEY to "
                        ".streamlit/secrets.toml (local) or Streamlit Cloud Secrets (deployment)."
                    )
                else:
                    mime = uploaded.type or "image/jpeg"
                    with st.spinner("Identifying food and estimating nutrition..."):
                        try:
                            result = analyze_food(raw_bytes, mime, api_key)
                            st.session_state["foodcal_result"] = result
                        except json.JSONDecodeError:
                            st.error("The AI response could not be read. Please try another image.")
                        except Exception as exc:
                            st.error(f"Analysis failed: {exc}")
                            st.info("Check your internet connection, API key, API quota and model access.")
        result = st.session_state.get("foodcal_result")
        if result:
            st.markdown("---")
            st.subheader(f"Results: {result.get('meal_name', 'Your meal')}")
            total = result.get("total", {})
            metrics = [
                ("Calories", total.get("calories_kcal", 0), "kcal"),
                ("Protein", total.get("protein_g", 0), "g"),
                ("Carbohydrates", total.get("carbs_g", 0), "g"),
                ("Fat", total.get("fat_g", 0), "g"),
                ("Fibre", total.get("fiber_g", 0), "g"),
            ]
            cols = st.columns(5)
            for col, (label, value, unit) in zip(cols, metrics):
                with col:
                    st.markdown(
                        f'<div class="metric-card"><div class="metric-label">{label}</div>'
                        f'<div class="metric-value">{value} <span style="font-size:.9rem">{unit}</span></div></div>',
                        unsafe_allow_html=True,
                    )
            st.markdown("### Food items")
            items = result.get("items", [])
            if items:
                for item in items:
                    with st.expander(f"{item.get('food', 'Food')} — {item.get('calories_kcal', 0)} kcal", expanded=True):
                        c1, c2, c3 = st.columns(3)
                        c1.metric("Estimated portion", item.get("portion", "Not clear"))
                        c2.metric("Confidence", item.get("confidence", "Low"))
                        c3.metric("Calories", f"{item.get('calories_kcal', 0)} kcal")
                        st.write(
                            f"**Protein:** {item.get('protein_g', 0)} g · "
                            f"**Carbs:** {item.get('carbs_g', 0)} g · "
                            f"**Fat:** {item.get('fat_g', 0)} g · "
                            f"**Fibre:** {item.get('fiber_g', 0)} g"
                        )
                        if item.get("notes"):
                            st.caption(item["notes"])
            if result.get("assumptions"):
                st.markdown("### Assumptions")
                for assumption in result["assumptions"]:
                    st.write(f"- {assumption}")
            if result.get("limitations"):
                st.info(result["limitations"])
            st.warning(
                "These are approximate visual estimates, not laboratory measurements. "
                "Actual nutrition can vary with recipe, ingredients, cooking oil, serving size and hidden ingredients."
            )
            st.download_button(
                "⬇️ Download nutrition report (JSON)",
                data=json.dumps(result, indent=2),
                file_name="food_nutrition_estimate.json",
                mime="application/json",
            )
    except Exception as exc:
        st.error(f"Could not open this image: {exc}")
else:
    st.info("👆 Upload a food image to begin.")
    st.markdown("### Tips for a better estimate")
    st.write("- Capture the entire plate from above or at a slight angle.")
    st.write("- Use good lighting and avoid blurry images.")
    st.write("- Keep the serving visible; avoid covering food with utensils.")
    st.write("- Include a size reference when possible.")

st.markdown("---")
st.markdown(
    '<p class="small-note">FoodCal AI · Educational project · '
    'Nutrition values are estimates and should not be used for clinical decisions.</p>',
    unsafe_allow_html=True,
)
