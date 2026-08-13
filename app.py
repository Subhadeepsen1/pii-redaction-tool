import streamlit as st
import os
import io
from docx import Document
from redact import get_analyzer, redact_text
from faker import Faker

st.set_page_config(page_title="PII Redaction Tool", layout="centered")

st.title("🛡️ PII Redaction Tool")
st.markdown("Upload a Word Document (`.docx`) to automatically redact Personally Identifiable Information (PII).")

@st.cache_resource
def load_analyzer():
    return get_analyzer()

analyzer = load_analyzer()
fake = Faker()

uploaded_file = st.file_uploader("Upload a .docx file", type=["docx"])

if uploaded_file is not None:
    st.info("File uploaded successfully. Processing...")
    
    # Process the document
    doc = Document(uploaded_file)
    mapping = {}
    
    # Redact paragraphs
    for para in doc.paragraphs:
        para.text = redact_text(para.text, analyzer, mapping, fake)
        
    # Redact tables
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    para.text = redact_text(para.text, analyzer, mapping, fake)
                    
    # Save to memory buffer
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    
    st.success("✅ Redaction complete!")
    
    st.download_button(
        label="Download Redacted Document",
        data=buffer,
        file_name="redacted_output.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
    
    with st.expander("View Replaced Entities Mapping"):
        st.json(mapping)
