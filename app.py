import streamlit as st
import os
from main import orchestrate_architecture_review
import json

st.set_page_config(layout="wide")

st.title("Architecture Review Multi-Agent System")

st.info("**Welcome!** This application uses a team of AI agents to analyze your software architecture document or diagram, compare it against established standards, and provide recommendations.")

# --- UI Sections ---
col1, col2 = st.columns(2)

with col1:
    st.header("1. Upload Your Architecture Document")
    uploaded_file = st.file_uploader("Choose a document or diagram file (PDF, PNG, JPG)", type=["pdf", "png", "jpg", "jpeg"])

    if uploaded_file is not None:
        # Save the uploaded file to a temporary location to pass its path to the backend
        if not os.path.exists("uploads"):
            os.makedirs("uploads")
        file_path = os.path.join("uploads", uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        st.success(f"Successfully uploaded `{uploaded_file.name}`.")

        # Display a preview based on file type
        if uploaded_file.type == "application/pdf":
            st.info("PDF document uploaded. Processing will extract text and images.")
        else:
            st.image(uploaded_file, caption="Uploaded Diagram", use_column_width=True)

with col2:
    st.header("2. Loaded Architectural Standards")
    st.warning("The analysis will be performed against the following standards found in the `/standards` directory.")

    standards_dir = "standards"
    if os.path.exists(standards_dir):
        for filename in os.listdir(standards_dir):
            if filename.endswith(".txt"):
                with open(os.path.join(standards_dir, filename), 'r') as f:
                    with st.expander(f"**{filename}**"):
                        st.text(f.read())
    else:
        st.error("The 'standards' directory was not found.")

st.divider()

# --- Analysis Execution ---
st.header("3. Run Analysis")

if st.button("Start Architecture Review", type="primary", disabled=(uploaded_file is None)):
    if uploaded_file is not None:
        with st.spinner("The AI agents are analyzing your document... This may take a moment."):
            try:
                # Pass the path and MIME type of the saved file to the orchestration logic
                final_report = orchestrate_architecture_review(file_path, uploaded_file.type)

                st.success("Analysis Complete!")
                st.balloons()

                # Display the final report
                st.subheader("Final Analysis Report")
                st.json(final_report)

            except Exception as e:
                st.error(f"An error occurred during the analysis: {e}")
    else:
        st.error("Please upload a document or diagram before running the analysis.")
