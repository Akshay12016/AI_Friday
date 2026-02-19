import chromadb
import os

def setup_chromadb():
    """Initializes ChromaDB and populates it with architectural standards from the /standards directory."""
    client = chromadb.Client()

    # Create or get the collection
    try:
        collection = client.get_collection(name="architecture_standards")
        print("Collection 'architecture_standards' already exists.")
    except Exception:
        print("Creating collection 'architecture_standards'.")
        collection = client.create_collection(name="architecture_standards")

    # Get existing document IDs
    existing_ids = collection.get()["ids"]

    # Iterate through the standards directory
    standards_dir = "standards"
    docs_to_add = []
    for filename in os.listdir(standards_dir):
        if filename.endswith(".txt"):
            doc_id = os.path.splitext(filename)[0]
            if doc_id not in existing_ids:
                filepath = os.path.join(standards_dir, filename)
                with open(filepath, 'r') as f:
                    content = f.read()
                
                # Extract architecture style from filename or content if needed
                # For now, we'll use the filename as a hint.
                style = doc_id.replace("std-", "").replace("-1", "").replace("-", " ").title()

                docs_to_add.append({
                    "id": doc_id,
                    "document": content,
                    "metadata": {"architecture_style": style}
                })

    # Add new documents to the collection
    if docs_to_add:
        print(f"Adding {len(docs_to_add)} new documents to the collection.")
        collection.add(
            documents=[doc["document"] for doc in docs_to_add],
            metadatas=[doc["metadata"] for doc in docs_to_add],
            ids=[doc["id"] for doc in docs_to_add]
        )
    else:
        print("No new documents to add. The collection is up-to-date.")

if __name__ == "__main__":
    setup_chromadb()
    print("ChromaDB setup complete.")
