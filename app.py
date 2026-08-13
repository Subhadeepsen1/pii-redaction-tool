import streamlit as st
import os
import io
import time
from docx import Document
from redact import get_analyzer, redact_text
from faker import Faker

st.set_page_config(page_title="PII Redaction Studio", page_icon="🛡️", layout="wide")

# Custom CSS for Premium Design
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
        color: white;
    }
    h1, h2, h3 {
        color: #00E676 !important;
        font-family: 'Inter', sans-serif;
    }
    .metric-box {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 10px;
        padding: 20px;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.1);
        text-align: center;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        transition: transform 0.3s ease;
    }
    .metric-box:hover {
        transform: translateY(-5px);
    }
    .stButton>button {
        background-color: #00E676;
        color: #0f2027;
        font-weight: bold;
        border-radius: 8px;
        border: none;
        transition: all 0.3s;
    }
    .stButton>button:hover {
        background-color: #00c853;
        transform: scale(1.02);
    }
</style>
""", unsafe_allow_html=True)

st.title("🛡️ Enterprise PII Redaction Studio")
st.markdown("Automated AI-driven data anonymization using Microsoft Presidio and spaCy.")

@st.cache_resource
def load_analyzer():
    return get_analyzer()

analyzer = load_analyzer()
fake = Faker()

with st.sidebar:
    st.header("⚙️ Configuration")
    st.info("Upload your document to safely redact 9 types of PII including Names, Emails, SSNs, Credit Cards, DOBs, IP Addresses and more.")
    st.markdown("---")
    st.markdown("Built with ❤️ using Streamlit")

col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.subheader("1. Upload Document")
    uploaded_file = st.file_uploader("Drop your .docx file here", type=["docx"])

if uploaded_file is not None:
    with col1:
        st.success("File loaded successfully! Ready for AI analysis.")
        process_btn = st.button("🚀 Run AI Redaction", use_container_width=True)
        
    if process_btn:
        with st.spinner("Analyzing document with NLP models..."):
            start_time = time.time()
            
            doc = Document(uploaded_file)
            mapping = {}
            
            progress_bar = st.progress(0, text="Scanning paragraphs...")
            
            # Redact paragraphs
            total_paras = len(doc.paragraphs)
            for i, para in enumerate(doc.paragraphs):
                para.text = redact_text(para.text, analyzer, mapping, fake)
                if total_paras > 0:
                    progress_bar.progress(int((i / total_paras) * 50), text="Scrubbing paragraphs...")
                
            progress_bar.progress(50, text="Scanning tables...")
            
            # Redact tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        for para in cell.paragraphs:
                            para.text = redact_text(para.text, analyzer, mapping, fake)
            
            progress_bar.progress(100, text="Finalizing document...")
            time.sleep(0.5) # purely for visual completion effect
            progress_bar.empty()
            
            buffer = io.BytesIO()
            doc.save(buffer)
            buffer.seek(0)
            
            end_time = time.time()
            
            st.balloons()
            
        with col2:
            st.subheader("2. Results & Download")
            
            m1, m2 = st.columns(2)
            with m1:
                st.markdown(f'<div class="metric-box"><h3>{len(mapping)}</h3><p>Unique Entities Redacted</p></div>', unsafe_allow_html=True)
            with m2:
                st.markdown(f'<div class="metric-box"><h3>{round(end_time - start_time, 2)}s</h3><p>Processing Time</p></div>', unsafe_allow_html=True)
                
            st.markdown("<br>", unsafe_allow_html=True)
            st.download_button(
                label="📥 Download Secure Document",
                data=buffer,
                file_name="redacted_output.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True,
            )
            
            with st.expander("🔍 View AI Translation Map (Original ➡️ Fake)"):
                st.json(mapping)
