import streamlit as st
import easyocr
from google import genai
from gtts import gTTS
import os

# Page setup for elders (clean and simple)
st.set_page_config(page_title="Sahayak AI - Elder Document Reader", page_icon="📄")
st.title("📄 Sahayak AI: Document Reader for Elders")
st.write("Upload a photo of any certificate, notice, or paper to hear it explained in simple Telugu.")

# Cache the OCR reader so it doesn't reload every time
@st.cache_resource
def load_ocr():
    return easyocr.Reader(['en'])

reader = load_ocr()
client = genai.Client(api_key="GEMINI_API_KEY")

# Upload button
uploaded_file = st.file_uploader("Choose a document photo (JPG, JPEG, PNG)", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    # Save uploaded image temporarily
    with open("temp_doc.jpg", "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    st.image("temp_doc.jpg", caption="Uploaded Document", use_container_width=True)

    if st.button("Read & Explain in Telugu 🔊"):
        with st.spinner("Reading document and preparing Telugu audio..."):
            # 1. Extract English text
            results = reader.readtext("temp_doc.jpg", detail=0)
            extracted_text = " ".join(results)

            # 2. Simplify and translate to Telugu
            prompt = f"""
            You are a respectful, helpful assistant for elderly people. 
            Read the following text extracted from a document, ignore any random watermarks or noise, 
            and explain what this document says in 3 to 4 simple, polite sentences in Telugu.

            Document text:
            {extracted_text}
            """
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
            )
            telugu_summary = response.text

            # 3. Convert Telugu text to Voice (MP3)
            tts = gTTS(text=telugu_summary, lang='te')
            tts.save("output_telugu.mp3")

            # 4. Show Telugu text and Audio player on screen
            st.subheader("తెలుగు వివరణ (Telugu Explanation):")
            st.success(telugu_summary)
            
            st.subheader("వినండి (Listen):")
            st.audio("output_telugu.mp3", format="audio/mp3")