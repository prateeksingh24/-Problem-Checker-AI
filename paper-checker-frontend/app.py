import streamlit as st
import requests
import json

st.set_page_config(page_title="Paper Checker Bot", layout="wide")

st.title("Esaral Paper Checker Bot 🤖")
st.markdown("### Powered by Multi-Model AI - Audit System for JEE/NEET")

# Backend URL
BACKEND_URL = "http://127.0.0.1:8000"

st.sidebar.header("Configuration")
api_status = st.sidebar.empty()

model_selection = st.sidebar.selectbox(
    "Select AI Model",
    ("Qubrid", "OpenAI", "Gemini", "Groq")
)

def check_server():
    try:
        r = requests.get(f"{BACKEND_URL}/docs")
        if r.status_code == 200:
            api_status.success("Backend Connected ✅")
            return True
    except:
        api_status.error("Backend Disconnected ❌")
        return False

if check_server():
    # Input Section
    st.subheader("📝 Input Question Paper")
    
    tab1, tab2 = st.tabs(["Upload PDF", "Paste Text"])
    
    with tab1:
        uploaded_file = st.file_uploader("Upload a PDF file", type="pdf")
        
    with tab2:
        raw_text = st.text_area("Paste your questions here", height=300,
                                placeholder="1. Question: ...\n(A) ...\n(B) ...\nAnswer: (A)\nSolution: ...")

    if st.button("Start Audit 🔍", type="primary"):
        with st.spinner("Auditing paper... This may take a moment."):
            try:
                response = None
                
                if uploaded_file is not None:
                    # Handle PDF Upload
                    files = {"file": (uploaded_file.name, uploaded_file, "application/pdf")}
                    response = requests.post(f"{BACKEND_URL}/check-pdf", files=files, params={"model": model_selection.lower()})
                elif raw_text.strip():
                    # Handle Text Paste
                    response = requests.post(
                        f"{BACKEND_URL}/check-paper", 
                        data=raw_text.encode('utf-8'), 
                        headers={"Content-Type": "text/plain"},
                        params={"model": model_selection.lower()}
                    )
                else:
                    st.warning("Please upload a file or paste text!")
                    
                if response:
                    if response.status_code == 200:
                        data = response.json()
                        st.success(f"Audit Complete! Overall Status: {data['overall_status']}")
                        
                        # Display Results
                        for res in data['results']:
                            with st.expander(f"Q{res['qid']} - {res['status']}", expanded=True):
                                if res['status'] == "APPROVED":
                                    st.markdown(f"**Status:** :green[{res['status']}]")
                                elif res['status'] == "NEEDS_CORRECTION":
                                    st.markdown(f"**Status:** :orange[{res['status']}]")
                                else:
                                    st.markdown(f"**Status:** :red[{res['status']}]")
                                
                                st.markdown("### AI Analysis")
                                st.markdown(res['redlined_output'])
                                
                    else:
                        st.error(f"Error: {response.text}")
            except Exception as e:
                st.error(f"Failed to connect: {str(e)}")

else:
    st.info("Please start the backend server using `uvicorn main:app --reload`")
