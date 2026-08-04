# ai-recipe_book

🍳 AI Recipe Generator & Nutrition Tracker
A lightweight, interactive desktop and local network web application built with Streamlit and powered by the Google Gemini API.

This app allows you to converse naturally with an AI chef to design custom, metric-based (grams) recipes tailored to your precise dietary preferences. Once satisfied, you can instantly parse and save the recipe to a persistent local recipe book complete with ingredient lists, cooking instructions, and macro breakdowns per serving as well as for the total batch.

✨ Features
💬 Conversational AI Chef: Chat iteratively with Google's high-speed Flash model to refine ingredients, swap items, and hit specific macro targets.
⚖️ Metric & Macro-First: Enforces strict metric measurements (grams) for all ingredients.
📊 Dual-View Nutrition Breakdown: Automatically computes and displays calories, protein, carbs, and fat per serving, with an expandable option to check total batch aggregates.
📥 User-Triggered Persistence: Nothing saves automatically. You control exactly when a recipe is committed to your book via a dedicated action button.
📖 Built-in Recipe Book Explorer: Browse your saved recipes anytime through an organized, expandable dashboard interface.
🔒 Secure Configuration: Utilizes Streamlit's native secrets management to keep your API keys hidden and out of source control.
🛠️ Tech Stack
Frontend & UI: Streamlit
AI Engine: Google GenAI SDK (google-genai) using gemini-3.6-flash
Database / Storage: Local JSON file (recipes.json)
📁 Project Structure
Plaintext
ai_recipe_book/
│
├── .streamlit/
│   └── secrets.toml     # Holds your private Google AI API key (ignored by Git)
├── app.py               # Main Streamlit application and layout logic
├── recipes.json         # Local database storing your saved recipe book
└── README.md            # Project documentation
🚀 Getting Started
1. Prerequisites
Make sure you have Python 3.10+ installed on your computer.

2. Clone or Setup the Project Directory
Create a local folder for your project and navigate into it via your terminal:

Bash
mkdir ai_recipe_book
cd ai_recipe_book
3. Install Dependencies
Install the required Python packages:

Bash
pip install streamlit google-genai
4. Configure Your API Key
Get a free API key from Google AI Studio.
Create a hidden directory named .streamlit in your project root:
Bash
mkdir .streamlit
Inside the .streamlit folder, create a file named secrets.toml and add your API key:
Ini, TOML
GEMINI_API_KEY = "your_actual_google_api_key_here"
5. Initialize the Recipe Book
Create an empty JSON data file named recipes.json in your root folder with an empty array inside:

JSON
[]
🏃‍♂️ Running the Application
Start the Streamlit app from your terminal:
Bash
streamlit run app.py
Streamlit will automatically launch a local web app in your default browser (typically at http://localhost:8501).
Accessing from your phone: If you want to use it on your phone over local Wi-Fi, run:

Bash
streamlit run app.py 