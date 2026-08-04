import json
import os
import streamlit as st
from google import genai

# Securely fetch API key from Streamlit secrets
GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]
client = genai.Client(api_key=GEMINI_API_KEY)

RECIPE_FILE = "recipes.json"

# Helper functions for recipe management
def load_recipes():
    if not os.path.exists(RECIPE_FILE):
        return []
    try:
        with open(RECIPE_FILE, "r") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return []

def save_recipe_to_book(recipe_data):
    recipes = load_recipes()
    recipes.append(recipe_data)
    with open(RECIPE_FILE, "w") as f:
        json.dump(recipes, f, indent=4)

# Streamlit Page Setup
st.set_page_config(page_title="AI Recipe & Macro Book", layout="wide")
st.title("🍳 AI Recipe Generator & Nutrition Tracker")

tab_chat, tab_book = st.tabs(["💬 Chat & Generate", "📖 Recipe Book"])

# System instruction strictly enforcing metric units (grams) and per-serving macros
SYSTEM_PROMPT = (
    "You are an expert sports nutritionist and chef. Help the user design custom recipes "
    "tailored to their nutritional goals. MANDATORY RULES:\n"
    "1. All ingredient quantities must be measured in **grams** (e.g., '200g chicken breast', '50g oats').\n"
    "2. Always specify the **number of servings** the recipe yields.\n"
    "3. Provide macro breakdowns (Calories, Protein, Carbs, Fat) BOTH **per serving** AND as a **total batch**.\n"
    "When you finalize a recipe, you MUST append a valid JSON block at the very bottom of your response inside ```json ``` blocks. "
    "The JSON structure must strictly follow this format:\n"
    "{\n"
    '  "title": "Recipe Name",\n'
    '  "prep_time": "X mins",\n'
    '  "servings": 2,\n'
    '  "ingredients": [\n'
    '    {"name": "Chicken breast", "amount": "200g", "calories": 330, "protein": 62, "carbs": 0, "fat": 7}\n'
    "  ],\n"
    '  "instructions": ["Step 1 description", "Step 2 description"],\n'
    '  "per_serving_macros": {"calories": 165, "protein": 31, "carbs": 0, "fat": 3.5},\n'
    '  "total_macros": {"calories": 330, "protein": 62, "carbs": 0, "fat": 7}\n'
    "}"
)

if "messages" not in st.session_state:
    st.session_state.messages = []

# TAB 1: Chat Interface
with tab_chat:
    st.subheader("Converse with your AI Chef")

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if user_prompt := st.chat_input("What kind of recipe do you want to make? (e.g., high protein, low fat, using grams)..."):
        st.session_state.messages.append({"role": "user", "content": user_prompt})
        with st.chat_message("user"):
            st.markdown(user_prompt)

        with st.chat_message("assistant"):
            with st.spinner("Calculating grams, macros, and servings..."):
                try:
                    full_context = SYSTEM_PROMPT + "\n\nConversation History:\n"
                    for m in st.session_state.messages:
                        full_context += f"{m['role'].capitalize()}: {m['content']}\n"

                    response = client.models.generate_content(
                        model="gemini-3.5-flash",
                        contents=full_context
                    )
                    
                    assistant_reply = response.text
                    st.markdown(assistant_reply)
                    st.session_state.messages.append({"role": "assistant", "content": assistant_reply})
                except Exception as e:
                    st.error(f"Error connecting to Google AI API: {e}")

    st.divider()

    if st.button("📥 Save Final Recipe to Book", type="primary"):
        recent_assistant_msgs = [m["content"] for m in st.session_state.messages if m["role"] == "assistant"]
        if not recent_assistant_msgs:
            st.warning("No recipe generated yet!")
        else:
            last_reply = recent_assistant_msgs[-1]
            try:
                if "```json" in last_reply:
                    json_str = last_reply.split("```json")[1].split("```")[0].strip()
                elif "```" in last_reply:
                    json_str = last_reply.split("```")[1].split("```")[0].strip()
                else:
                    json_str = last_reply

                recipe_json = json.loads(json_str)
                save_recipe_to_book(recipe_json)
                st.success(f"Saved **{recipe_json.get('title', 'Recipe')}** to your Recipe Book!")
            except Exception as e:
                st.error("Could not parse structured recipe data from the last message. Ask the AI to output the final recipe format.")

# TAB 2: Browse Saved Recipes
with tab_book:
    st.subheader("Your Personal Recipe Book")
    recipes = load_recipes()

    if not recipes:
        st.info("No recipes saved yet. Create one in the chat tab!")
    else:
        for idx, recipe in enumerate(recipes):
            per_serving = recipe.get("per_serving_macros", {})
            total_macros = recipe.get("total_macros", {})
            title = recipe.get("title", f"Recipe #{idx+1}")
            servings = recipe.get("servings", 1)
            cal_per_serving = per_serving.get("calories", "N/A")

            with st.expander(f"📖 {title} — {cal_per_serving} kcal per serving ({servings} servings total)"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("### 🛒 Ingredients (Grams)")
                    for ing in recipe.get("ingredients", []):
                        st.write(
                            f"• **{ing.get('amount', '')} {ing.get('name', '')}** "
                            f"({ing.get('calories', 0)} kcal | P: {ing.get('protein', 0)}g | C: {ing.get('carbs', 0)}g | F: {ing.get('fat', 0)}g)"
                        )
                
                with col2:
                    st.markdown("### 📊 Nutrition Breakdown")
                    st.markdown(f"**Yields:** {servings} serving(s)")
                    
                    st.markdown("#### Per Serving:")
                    m_col1, m_col2, m_col3, m_col4 = st.columns(4)
                    m_col1.metric("Calories", f"{per_serving.get('calories', 0)}")
                    m_col2.metric("Protein", f"{per_serving.get('protein', 0)}g")
                    m_col3.metric("Carbs", f"{per_serving.get('carbs', 0)}g")
                    m_col4.metric("Fat", f"{per_serving.get('fat', 0)}g")

                    with st.expander("View Total Batch Macros"):
                        st.write(f"**Total Calories:** {total_macros.get('calories', 0)} kcal")
                        st.write(f"**Total Protein:** {total_macros.get('protein', 0)}g")
                        st.write(f"**Total Carbs:** {total_macros.get('carbs', 0)}g")
                        st.write(f"**Total Fat:** {total_macros.get('fat', 0)}g")

                st.markdown("### 📝 Instructions")
                for step_num, step in enumerate(recipe.get("instructions", []), 1):
                    st.write(f"{step_num}. {step}")