import streamlit as st
import fitz  # PyMuPDF
from transformers import pipeline
import tempfile
from io import BytesIO

# --- Page setup ---
st.set_page_config(page_title="Assignment Summarizer", layout="centered")

# --- Custom CSS Styling ---
st.markdown("""
    <style>
        body {
            background-color: #eaf4fc;
        }
        .reportview-container {
            background: #eaf4fc;
        }
        h1 {
            text-align: center;
            color: #1f4e79;
            font-family: 'Segoe UI', sans-serif;
        }
        .summary-box {
            background-color: #ffffff;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
            font-size: 16px;
            line-height: 1.6;
            color: #333333;
        }
        .chunk-title {
            color: #1f4e79;
            font-weight: bold;
            margin-top: 10px;
        }
        .stTextArea textarea {
            background-color: #f0f8ff;
        }
    </style>
""", unsafe_allow_html=True)

# --- Header ---
st.markdown("<h1> Pdf Summarizer</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; font-size:18px;'>Summarize your study material in seconds —</p>", unsafe_allow_html=True)
st.markdown("---")

# --- Upload PDF ---
st.markdown("###  Upload your PDF file")
uploaded_file = st.file_uploader("Choose a PDF file", type="pdf")

if uploaded_file:
    st.success(" PDF uploaded successfully!")

    # --- Extract text from PDF ---
    doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
    full_text = ""
    for page in doc:
        full_text += page.get_text()

    st.markdown("###  Extracted Text Preview")
    st.text_area("Preview of extracted text:", value=full_text[:1000] + "...", height=200)

    # --- Options ---
    st.markdown("###  Choose Options")
    enable_download = st.checkbox(" Download Summary")

    # --- Summarization ---
    st.markdown("### Generate Summary")
    if st.button(" Summarize PDF"):
        with st.spinner("Summarizing... Please wait ⏳"):
            try:
                summarizer = pipeline("summarization", model="google/flan-t5-base")

                def split_text(text, max_words=500):
                    words = text.split()
                    return [' '.join(words[i:i+max_words]) for i in range(0, len(words), max_words)]

                chunks = split_text(full_text, max_words=500)
                summary_parts = []

                for i, chunk in enumerate(chunks):
                    prompt = f"Summarize this text:\n\n{chunk}"
                    result = summarizer(prompt, max_length=180, min_length=50, do_sample=False)
                    summary_parts.append(f"<div class='chunk-title'>🔹 Chunk {i+1}:</div><div class='summary-box'>{result[0]['summary_text']}</div><br>")

                final_summary = "\n".join(summary_parts)

                st.markdown("### 📝 Final Summary")
                st.markdown(final_summary, unsafe_allow_html=True)

                # --- Download Summary ---
                if enable_download:
                    st.markdown("### 📥 Download Summary")
                    st.download_button("Download as .txt", final_summary, file_name="summary.txt")

            except Exception as e:
                st.error(f" Error during summarization: {e}")
else:
    st.info(" Please upload a PDF file to begin.")