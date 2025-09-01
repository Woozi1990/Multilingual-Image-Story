# 📖 Multilingual Image Story Generator

A simple Streamlit app that takes an uploaded image, generates a descriptive story in multiple languages, and converts the story into speech for playback.

## 🚀 Features
- Upload an image and generate a descriptive story
- Expand the description into a short story (~100 words)
- Text-to-speech conversion with playback button
- Multi-language support (English, Chinese, Japanese, Korean, French, Spanish)
- Lightweight Streamlit UI

## ⚙️ Installation
```bash
git clone https://github.com/Woozi1990/multilingual-image-story.git
cd multilingual-image-story
```

Or install manually:
```bash
pip install streamlit openai langchain gtts python-dotenv
```

## 🔑 API Key Setup
The app requires an OpenAI API key.

- **Option 1 (recommended):** Create a `.env` file in the project root and add:
  ```
  OPENAI_API_KEY=your_api_key_here
  ```

- **Option 2:** Enter the API key directly in the Streamlit UI when prompted.

## ▶️ Usage
```bash
streamlit run app.py
```

Then open the local URL shown in the terminal (default: http://localhost:8501).

## 📸 Example Workflow
1. Upload an image (e.g., a cat picture)
2. The app generates a short description of the image
3. The description is expanded into a story in the selected language
4. The story is converted to speech, playable in the browser and downloadable

## 📜 License
MIT License
