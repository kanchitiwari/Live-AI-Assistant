import streamlit as st
import ollama
from duckduckgo_search import DDGS
from pypdf import PdfReader
import pyttsx3
import threading
from deep_translator import GoogleTranslator

# =====================================
# PAGE CONFIG
# =====================================

st.set_page_config(
    page_title="Live AI Assistant",
    page_icon="🤖",
    layout="wide"
)

# =====================================
# TEXT TO SPEECH ENGINE
# =====================================

try:

    engine = pyttsx3.init()
    engine.setProperty("rate", 170)

    voice_available = True

except:

    voice_available = False

# =====================================
# SPEAK FUNCTION
# =====================================

def speak_text(text):

    if not voice_available:
        return

    def run_speech():

        try:

            engine.say(text)
            engine.runAndWait()

        except:

            pass

    threading.Thread(target=run_speech).start()

# =====================================
# SIDEBAR
# =====================================

with st.sidebar:

    st.title("🤖 AI Assistant")

    st.write("Real-Time Local AI Project")

    st.markdown("---")

    st.write("### Features")

    st.write("✅ Local AI")
    st.write("✅ Internet Access")
    st.write("✅ PDF Chatbot")
    st.write("✅ Chat Memory")
    st.write("✅ Voice Output")
    st.write("✅ Multilingual Support")
    st.write("✅ Real-Time Answers")

    st.markdown("---")

    # PDF Upload

    uploaded_file = st.file_uploader(
        "Upload PDF",
        type="pdf"
    )

    st.markdown("---")

    # AI Model Selection

    model_name = st.selectbox(
        "Choose AI Model",
        [
            "llama3",
            "mistral",
            "phi3",
            "tinyllama"
        ]
    )

    st.markdown("---")

    # =====================================
    # LANGUAGE SELECTION
    # =====================================

    language = st.selectbox(
        "🌍 Choose Language",
        [

            # Global Languages
            "English",
            "Spanish",
            "French",
            "German",
            "Russian",
            "Chinese",
            "Japanese",
            "Korean",
            "Arabic",
            "Portuguese",
            "Italian",

            # Indian Languages
            "Hindi",
            "Marathi",
            "Gujarati",
            "Tamil",
            "Kannada",
            "Telugu",
            "Malayalam",
            "Punjabi",
            "Bengali",
            "Urdu"

        ]
    )

    # Language Codes

    lang_code = {

        # Global
        "English": "en",
        "Spanish": "es",
        "French": "fr",
        "German": "de",
        "Russian": "ru",
        "Chinese": "zh-CN",
        "Japanese": "ja",
        "Korean": "ko",
        "Arabic": "ar",
        "Portuguese": "pt",
        "Italian": "it",

        # Indian
        "Hindi": "hi",
        "Marathi": "mr",
        "Gujarati": "gu",
        "Tamil": "ta",
        "Kannada": "kn",
        "Telugu": "te",
        "Malayalam": "ml",
        "Punjabi": "pa",
        "Bengali": "bn",
        "Urdu": "ur"
    }

    st.markdown("---")

    # Voice Toggle

    voice_mode = st.toggle(
        "Enable Voice Output",
        value=True
    )

    if voice_available:

        st.success("🔊 Voice System Ready")

    else:

        st.warning("⚠️ Voice system unavailable")

    st.markdown("---")

    # Clear Chat

    if st.button("Clear Chat"):

        st.session_state.messages = []

        st.rerun()

# =====================================
# MAIN TITLE
# =====================================

st.title("🤖 Live AI Assistant")

# =====================================
# CHAT MEMORY
# =====================================

if "messages" not in st.session_state:

    st.session_state.messages = []

# =====================================
# SHOW OLD CHATS
# =====================================

for msg in st.session_state.messages:

    with st.chat_message(msg["role"]):

        st.write(msg["content"])

# =====================================
# PDF TEXT EXTRACTION
# =====================================

pdf_text = ""

if uploaded_file is not None:

    try:

        pdf_reader = PdfReader(uploaded_file)

        for page in pdf_reader.pages:

            text = page.extract_text()

            if text:

                pdf_text += text

        st.sidebar.success("✅ PDF Loaded Successfully")

    except Exception as e:

        st.sidebar.error(f"❌ PDF Error: {str(e)}")

# =====================================
# WEB SEARCH FUNCTION
# =====================================

def search_web(query):

    results = []

    try:

        with DDGS() as ddgs:

            search_results = ddgs.text(
                query,
                max_results=5
            )

            for r in search_results:

                results.append(
                    f"""
Title: {r.get('title', '')}

Snippet: {r.get('body', '')}

Source: {r.get('href', '')}
"""
                )

        return "\n".join(results)

    except:

        return "No internet data found."

# =====================================
# USER INPUT
# =====================================

prompt = st.chat_input("Ask anything...")

# =====================================
# MAIN AI LOGIC
# =====================================

if prompt:

    # Save User Message

    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt
        }
    )

    # Show User Message

    with st.chat_message("user"):

        st.write(prompt)

    # =====================================
    # INTERNET SEARCH
    # =====================================

    with st.spinner("🌐 Searching Internet..."):

        web_data = search_web(prompt)

    # =====================================
    # PDF CONTENT
    # =====================================

    if uploaded_file is not None:

        pdf_content = pdf_text[:5000]

    else:

        pdf_content = "No PDF uploaded."

    # =====================================
    # FINAL PROMPT
    # =====================================

    final_prompt = f"""
You are an advanced AI assistant.

IMPORTANT:
- Reply ONLY in {language} language.
- Do not reply in English unless selected.
- Give clean and professional answers.
- Use internet results if available.
- Use PDF content if available.

User Question:
{prompt}

PDF Content:
{pdf_content}

Internet Search Results:
{web_data}

Now answer properly in {language}.
"""

    # =====================================
    # AI RESPONSE
    # =====================================

    with st.spinner("🤖 AI is thinking..."):

        try:

            response = ollama.chat(
                model=model_name,
                messages=[
                    {
                        "role": "user",
                        "content": final_prompt
                    }
                ]
            )

            ai_reply = response["message"]["content"]

        except Exception as e:

            ai_reply = f"❌ Error: {str(e)}"

    # =====================================
    # EXTRA TRANSLATION SAFETY
    # =====================================

    try:

        if language != "English":

            translated_text = GoogleTranslator(
                source='auto',
                target=lang_code[language]
            ).translate(ai_reply)

            ai_reply = translated_text

    except:

        pass

    # =====================================
    # SAVE AI RESPONSE
    # =====================================

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": ai_reply
        }
    )

    # =====================================
    # SHOW AI RESPONSE
    # =====================================

    with st.chat_message("assistant"):

        st.write(ai_reply)

    # =====================================
    # SPEAK AI RESPONSE
    # =====================================

    if voice_mode and voice_available:

        speak_text(ai_reply)