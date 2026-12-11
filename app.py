import io
import os
import re
from google import genai
from gtts import gTTS
from PIL import Image
import streamlit as st

st.set_page_config(
    page_title="SahayakTel AI - తెలుగు డాక్యుమెంట్ రీడర్",
    page_icon="☀️",
    layout="centered",
)

# Larger, elder-friendly text styling
st.markdown(
    """
    <style>
    .stMarkdown, .stTextArea textarea, .stSelectbox, .stRadio {
        font-size: 18px !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("☀️ SahayakTel AI")
st.subheader("సులభమైన తెలుగు డాక్యుమెంట్ రీడర్ & వాయిస్ అసిస్టెంట్")
st.write(
    "ఏదైనా డాక్యుమెంట్ ఫోటో అప్‌లోడ్ చేయండి లేదా టెక్స్ట్ టైప్ చేయండి — దాని"
    " సారాంశాన్ని సులభమైన తెలుగులో చదవండి మరియు వినండి."
)

# Load API key securely from Streamlit Secrets or environment variable
api_key = None
try:
  api_key = st.secrets.get("GEMINI_API_KEY")
except Exception:
  pass

if not api_key:
  api_key = os.environ.get("GEMINI_API_KEY")

if not api_key:
  st.error(
      "GEMINI_API_KEY కనుగొనబడలేదు. దయచేసి Streamlit Settings -> Secrets లో API"
      " Key జతచేయండి."
  )
  st.stop()

client = genai.Client(api_key=api_key)

# Output language & voice speed options (helpful for elders)
col1, col2 = st.columns(2)
with col1:
  target_lang = st.selectbox(
      "భాష ఎంచుకోండి (Language):", ["Telugu (తెలుగు)", "English"]
  )
with col2:
  voice_speed = st.selectbox(
      "వాయిస్ వేగం (Voice Speed):", ["సాధారణం (Normal)", "నెమ్మదిగా (Slow)"]
  )

lang_code = "te" if "Telugu" in target_lang else "en"
is_slow = "Slow" in voice_speed

input_mode = st.radio(
    "సమాచారం ఎలా ఇవ్వాలనుకుంటున్నారు?",
    ["📷 డాక్యుమెంట్ ఫోటో అప్‌లోడ్ (Upload Image)", "✍️ టెక్స్ట్ టైప్ చేయండి (Enter Text)"],
    horizontal=True,
)

user_image = None
user_text = ""

if "Upload Image" in input_mode:
  uploaded_file = st.file_uploader(
      "డాక్యుమెంట్ లేదా నోటీసు ఫోటో ఎంచుకోండి (JPG, PNG)", type=["jpg", "jpeg", "png"]
  )
  if uploaded_file:
    user_image = Image.open(uploaded_file)
    st.image(user_image, caption="అప్‌లోడ్ చేసిన డాక్యుమెంట్", use_container_width=True)
else:
  user_text = st.text_area("మీ టెక్స్ట్ ఇక్కడ పేస్ట్ చేయండి లేదా టైప్ చేయండి:", height=150)

if st.button("📖 చదవండి & వినండి (Read & Listen)", type="primary"):
  if "Upload Image" in input_mode and not user_image:
    st.warning("దయచేసి ముందుగా ఒక ఫోటో అప్‌లోడ్ చేయండి.")
  elif "Enter Text" in input_mode and not user_text.strip():
    st.warning("దయచేసి కొంత టెక్స్ట్ టైప్ చేయండి.")
  else:
    with st.spinner("సమాచారాన్ని పరిశీలిస్తున్నాము, దయచేసి వేచి ఉండండి..."):
      try:
        if "Upload Image" in input_mode:
          prompt = (
              "You are an elder-friendly assistant. Read all the text in this"
              " document image carefully. Translate and summarize the key"
              " details, dates, amounts, or instructions in very simple,"
              f" respectful, easy-to-understand {target_lang} so an elderly"
              " person can easily understand it. Do not use markdown symbols"
              " like asterisks, bolding, or hashtags."
          )
          contents = list((user_image, prompt))
        else:
          prompt = (
              "You are an elder-friendly assistant. Translate and summarize"
              " the following text into very simple, respectful,"
              f" easy-to-understand {target_lang} so an elderly person can"
              " easily understand it. Do not use markdown symbols like"
              f" asterisks, bolding, or hashtags:\n\n{user_text}"
          )
          contents = list((prompt,))

        response = client.models.generate_content(
            model="gemini-3.5-flash", contents=contents
        )
        result_text = response.text

        st.subheader("📝 సారాంశం (Summary):")
        st.write(result_text)

        # Clean any leftover markdown characters so gTTS reads smoothly
        clean_audio_text = re.sub(r"[*#_`~]", "", result_text)

        tts = gTTS(text=clean_audio_text, lang=lang_code, slow=is_slow)
        audio_buffer = io.BytesIO()
        tts.write_to_fp(audio_buffer)
        audio_buffer.seek(0)

        st.subheader("🔊 వాయిస్ ద్వారా వినండి (Listen):")
        st.audio(audio_buffer, format="audio/mp3")

      except Exception as e:
        st.error(f"లోపం సంభవించింది (Error): {e}")
