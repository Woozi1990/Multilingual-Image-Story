import os
import base64
import streamlit as st
import openai
from dotenv import load_dotenv
from gtts import gTTS

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate, ChatPromptTemplate
from langchain_openai import ChatOpenAI

# --- Load environment variables from .env (if present) ---
load_dotenv()

# Supported languages for story (LLM) and TTS
LANGUAGES = {
    "English": {"llm_lang": "English", "tts_lang": "en"},
    "Chinese (中文)": {"llm_lang": "Chinese", "tts_lang": "zh-cn"},
    "Japanese (日本語)": {"llm_lang": "Japanese", "tts_lang": "ja"},
    "Korean (한국어)": {"llm_lang": "Korean", "tts_lang": "ko"},
    "French (français)": {"llm_lang": "French", "tts_lang": "fr"},
    "Spanish (español)": {"llm_lang": "Spanish", "tts_lang": "es"},
}


def encode_image(image_path: str) -> str:
    """Read an image file and return its base64-encoded string."""
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

# 使用blip对图像进行信息提取  (提取的信息不准确, 弃用)
# def get_image_description(image_path):
#     captioner = pipeline(
#         "image-to-text",
#         model="Salesforce/blip2-flan-t5-xxl",
#         device="cuda" if torch.cuda.is_available() else "cpu",
#         use_fast=True
#     )
#     captions = captioner(image_path)
#     return captions[0]["generated_text"]


def get_image_description(llm: ChatOpenAI, image_path: str) -> str:
    """
    Generate a concise description of the uploaded image using a multimodal model.
    The prompt targets ~50 words.
    """
    base64_image = encode_image(image_path)

    chat_template = ChatPromptTemplate.from_messages([
        ("system", "You are a professional image description assistant. "
                   "Generate a clear, accurate description of the image in about 50 words."),
        ("user", [
            {"text": "Describe the main content of this image:"},
            {"image_url": f"data:image/jpeg;base64,{base64_image}"}
        ]),
    ])
    chain = chat_template | llm | StrOutputParser()
    return chain.invoke({})


def generate_story(llm: ChatOpenAI, description: str, llm_language: str) -> str:
    """
    Expand the image description into a short story (~100 words) in the selected language.
    Uses a variable-driven PromptTemplate (no f-strings inside the template).
    """
    template = (
        "You are a creative storyteller. Write a vivid, engaging story in {llm_language} "
        "of about 100 words.\n\n"
        "Image description: {description}\n\n"
        "Story:"
    )
    prompt = PromptTemplate(
        template=template,
        input_variables=["llm_language", "description"]
    )
    chain = prompt | llm | StrOutputParser()
    return chain.invoke({"llm_language": llm_language, "description": description})


def text_to_speech(text: str, tts_language: str, output_path: str):
    """Convert text to speech and save as an MP3 file using gTTS."""
    tts = gTTS(text=text, lang=tts_language)
    tts.save(output_path)


def get_valid_llm() -> ChatOpenAI | None:
    """
    Single-step API-key flow:
      1) Prefer OPENAI_API_KEY from environment/.env
      2) Otherwise prompt the user to input it
      3) Create and validate an LLM client once; return the instance if valid
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        api_key = st.text_input("Enter your OpenAI API Key:", type="password")

    if not api_key:
        return None

    try:
        # Create a low-temperature client for a cheap/fast validation call
        llm = ChatOpenAI(model="gpt-4o-mini", api_key=api_key, temperature=0)
        _ = llm.invoke("ping")  # minimal call to verify the key works
        return llm
    except openai.OpenAIError as e:
        st.error(f"⚠️ OpenAI client error: {e}")
        return None
    except Exception as e:
        st.error(f"⚠️ Unexpected error: {e}")
        return None


def main():
    st.set_page_config(page_title="Multilingual Image Story Generator", page_icon="📸")
    st.title("🌍 Multilingual Image Story Generator 🎙️")

    # Get a validated LLM client (env var first, then user input)
    llm = get_valid_llm()
    if not llm:
        st.info("Please enter a valid API key or set OPENAI_API_KEY in your environment or .env file.")
        st.stop()

    st.success("✅ API key validated. You're good to go!")

    # Language selection
    language_choice = st.selectbox("Select the story language:", list(LANGUAGES.keys()))
    llm_language = LANGUAGES[language_choice]["llm_lang"]
    tts_language = LANGUAGES[language_choice]["tts_lang"]

    # Image upload
    uploaded_file = st.file_uploader("Upload an image (jpg/png)", type=["jpg", "jpeg", "png"])

    if uploaded_file is not None:
        st.image(uploaded_file, caption="Uploaded Image", use_container_width=True)

        if st.button("Generate Story"):
            with st.spinner("Analyzing image and generating story..."):
                # Save uploaded image to a temporary file
                image_path = "uploaded_image.jpg"
                with open(image_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())

                # 1) Describe image
                description = get_image_description(llm, image_path)
                st.success(f"📸 Image Description: {description}")

                # 2) Generate story
                story = generate_story(llm, description, llm_language)
                st.subheader("📖 Generated Story")
                st.write(story)

                # 3) Text-to-Speech
                audio_path = "story.mp3"
                text_to_speech(story, tts_language, audio_path)

                # 4) Play & Download
                with open(audio_path, "rb") as audio_file:
                    audio_bytes = audio_file.read()

                st.audio(audio_bytes, format="audio/mp3")
                st.download_button(
                    label="Download Story Audio 🎧",
                    data=audio_bytes,
                    file_name=f"story_{tts_language}.mp3",
                    mime="audio/mp3"
                )


if __name__ == "__main__":
    main()


