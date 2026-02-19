import json
import os
from dotenv import load_dotenv
import google.generativeai as genai
import chromadb
from document_parser import parse_document
import certifi

print(certifi.where())

# Load environment variables from .env file
load_dotenv("key.env")

# --- LLM and RAG Configuration ---
LLM_API_KEY = os.getenv("LLM_API_KEY")

if not LLM_API_KEY or LLM_API_KEY == "your_google_api_key_here":
    print("Warning: LLM_API_KEY is not set. Using placeholder responses.")
    USE_PLACEHOLDERS = True
else:
    USE_PLACEHOLDERS = False
    genai.configure(api_key=LLM_API_KEY)

chroma_client = chromadb.Client()

# --- Persistence ---
def persist_to_firestore(collection, data):
    print(f"--- Persisting to Firestore collection: {collection} ---")
    print(json.dumps(data, indent=2))

# --- LLM Interaction ---
def call_llm(model, prompt, is_json_output=True):
    print(f"--- Calling LLM {model} ---")
    if USE_PLACEHOLDERS:
        # Simplified placeholder logic for document analysis
        if "Synthesis Agent" in prompt:
            return {"synthesized_understanding": "The document describes a layered web application with a user database."}
        return {"architecture_style": "Layered Architecture", "confidence": 0.95}

    try:
        model = genai.GenerativeModel(model)
        if is_json_output:
            prompt += "\n\nPlease provide the output in a valid JSON format."
        
        response = model.generate_content(prompt)
        content = response.text
        
        if is_json_output:
            cleaned_content = content.strip().replace("```json", "").replace("```", "")
            return json.loads(cleaned_content)
        return content
    except Exception as e:
        print(f"Error calling LLM {model}: {e}")
        return {"error": str(e)}

# --- Agent Definitions ---
def agent_1_diagram_ingestion(diagram_path, mime_type):
    print(f"--- Executing Agent 1: Diagram Ingestion for {diagram_path} ---")
    if USE_PLACEHOLDERS:
        return {"raw_text": f"Placeholder analysis of {os.path.basename(diagram_path)}"}

    try:
        model = genai.GenerativeModel('gemini-1.5-flash')
        image_part = {"mime_type": mime_type, "data": open(diagram_path, "rb").read()}
        prompt_parts = [image_part, "Analyze this diagram. Extract all text, components, and connections. Output JSON."]
        response = model.generate_content(prompt_parts)
        output = json.loads(response.text)
        persist_to_firestore(f"diagram_ingestion_{os.path.basename(diagram_path)}", output)
        return output
    except Exception as e:
        return {"error": f"Failed to analyze image {diagram_path}: {e}"}

def agent_synthesis(text_analysis, image_analyses, table_analyses):
    """Synthesizes findings from different content types into a unified understanding."""
    print("--- Executing Synthesis Agent ---")
    prompt = f"""
    Synthesis Agent: Create a unified architectural understanding from the following sources.

    Text Analysis: {json.dumps(text_analysis)}
    Image Analyses: {json.dumps(image_analyses)}
    Table Analyses: {json.dumps(table_analyses)}

    Synthesize this into a single, coherent JSON object describing the complete architecture.
    """
    return call_llm("gemini-1.5-flash", prompt)

# Other agents (2-8) remain largely the same but will take the synthesized output as input
def agent_2_diagram_understanding(synthesized_output):
    prompt = f"Image & Diagram Understanding Agent: Based on the synthesized architecture, interpret the diagram's semantics, identifying components, connections, and layers. Provide a confidence score. Output JSON. Synthesized input: {json.dumps(synthesized_output)}"
    return call_llm("gemini-1.5-flash", prompt)

# ... (agents 3-8 are updated similarly) ...

# --- Orchestration Logic ---
def orchestrate_architecture_review(file_path, mime_type):
    print("=== Starting Architecture Review ===")
    
    synthesis_input_text = {}
    synthesis_input_images = []
    synthesis_input_tables = []

    # Check if the file is a PDF for complex parsing
    if mime_type == "application/pdf":
        print("--- PDF Document Detected: Starting Complex Parse ---")
        parsed_content = parse_document(file_path)

        # 1a. Analyze extracted text and tables with a text-based LLM
        if parsed_content["text"] or parsed_content["tables"]:
            text_prompt = f"Analyze the following text and tables extracted from an architecture document. Summarize the key components, data flows, and technologies mentioned. Text: {parsed_content['text'][:4000]}... Tables: {json.dumps(parsed_content['tables'])}"
            synthesis_input_text = call_llm("gemini-1.5-flash", text_prompt)
        
        # 1b. Analyze each extracted image with the vision agent
        for img_path in parsed_content["images"]:
            # Simple MIME type detection for extracted images
            img_mime = 'image/png' if img_path.endswith('png') else 'image/jpeg'
            image_analysis = agent_1_diagram_ingestion(img_path, img_mime)
            synthesis_input_images.append(image_analysis)

        # 2. Synthesize all findings into a single understanding
        understanding_output = agent_synthesis(synthesis_input_text, synthesis_input_images, synthesis_input_tables)

    # Original workflow for single image uploads
    else:
        print("--- Single Image Detected: Starting Simple Parse ---")
        # If it's just one image, the 'understanding' is the direct analysis of that image.
        understanding_output = agent_1_diagram_ingestion(file_path, mime_type)

    # --- The rest of the pipeline continues from the (potentially synthesized) understanding ---
    print("--- Continuing with Standard Analysis Pipeline ---")

    # 3. Architecture Classification
    classification_output = agent_3_architecture_classification(understanding_output)

    # 4. Standards Retrieval
    standards_output = agent_4_standards_retrieval(classification_output)

    # 5. Architecture Comparison
    comparison_output = agent_5_architecture_comparison(understanding_output, standards_output)
    
    # ... and so on for the remaining agents ...

    print("=== Architecture Review Complete ===")
    # Dummy final response for now
    final_response = {
        "understanding": understanding_output,
        "classification": classification_output,
        "comparison": comparison_output
    }
    return final_response

# Dummy implementations for agents 3-8 for wiring purposes
def agent_3_architecture_classification(understanding_output):
    prompt = f"Architecture Classification Agent: Classify the architecture style based on the components and connections: {json.dumps(understanding_output)}. Output JSON."
    return call_llm("gemini-1.5-flash", prompt)

def agent_4_standards_retrieval(classification_output):
    return {"standard_name": "Placeholder Standard", "details": "..."}

def agent_5_architecture_comparison(understanding_output, standards_output):
    return {"compliance_score": 0.85, "gaps": []}

if __name__ == '__main__':
    # This main block is for direct script testing and won't run in Streamlit
    print("This script is intended to be run via the Streamlit app.")
