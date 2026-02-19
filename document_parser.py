import fitz  # PyMuPDF
import os
import json

def parse_document(file_path):
    """
    Parses a PDF document to extract text, images, and tables.

    Args:
        file_path (str): The path to the PDF file.

    Returns:
        dict: A dictionary containing extracted text, image paths, and tables.
    """
    if not os.path.exists("extracted_content"):
        os.makedirs("extracted_content")

    doc = fitz.open(file_path)
    
    text_content = ""
    image_paths = []
    tables_as_json = []

    # 1. Extract Text
    for page in doc:
        text_content += page.get_text()

    # 2. Extract Images
    img_counter = 0
    for page_num, page in enumerate(doc):
        image_list = page.get_images(full=True)
        for img_index, img in enumerate(image_list):
            xref = img[0]
            base_image = doc.extract_image(xref)
            image_bytes = base_image["image"]
            image_ext = base_image["ext"]
            
            image_filename = f"extracted_content/image_{page_num}_{img_index}.{image_ext}"
            with open(image_filename, "wb") as img_file:
                img_file.write(image_bytes)
            image_paths.append(image_filename)
            img_counter += 1

    # 3. Extract Tables (basic implementation)
    for page in doc:
        tabs = page.find_tables()
        for i, tab in enumerate(tabs):
            if tab.header.external: # Skip tables without a clear header
                continue
            # Convert table to JSON serializable format (list of lists)
            table_data = tab.extract()
            if table_data:
                tables_as_json.append({
                    "page": page.number,
                    "table_index": i,
                    "data": table_data
                })

    doc.close()
    
    return {
        "text": text_content,
        "images": image_paths,
        "tables": tables_as_json
    }

if __name__ == '__main__':
    # Example usage for a local test
    # Create a dummy PDF for testing if needed
    if not os.path.exists("dummy.pdf"):
        print("Please provide a PDF file named dummy.pdf for testing.")
    else:
        extracted_data = parse_document("dummy.pdf")
        print("--- Extracted Text ---")
        print(extracted_data["text"][:500] + "...")
        print("\n--- Extracted Images ---")
        print(extracted_data["images"])
        print("\n--- Extracted Tables ---")
        print(json.dumps(extracted_data["tables"], indent=2))
