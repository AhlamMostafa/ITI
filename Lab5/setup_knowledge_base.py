
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

STORE_NAME = "fileSearchStores/assembly-study-materials-qh5dp807pr6c"

PROJECT_DIR = Path(__file__).resolve().parent
DOCUMENTS_FOLDER = PROJECT_DIR / "documents"

pdf_files = sorted(DOCUMENTS_FOLDER.glob("*.pdf"))

# Track the result of each document
counts = {
    "uploaded": 0,
    "active": 0,
    "pending": 0,
    "previously_failed": 0,
    "unknown": 0,
    "upload_errors": 0
}

# Retrieve existing documents from the File Search Store
existing_documents = client.file_search_stores.documents.list(
    parent=STORE_NAME,
    config={"page_size": 100}
)

existing_documents_by_name = {}

for document in existing_documents:
    name = (document.display_name or "").strip().casefold()

    if name:
        existing_documents_by_name[name] = document

# Process local PDF files
for pdf_path in pdf_files:

    document_name = pdf_path.stem.strip().casefold()
    existing_document = existing_documents_by_name.get(document_name)

    if existing_document:
        state = existing_document.state

        if state == types.DocumentState.STATE_ACTIVE:
            print(f"Skipping {pdf_path.name}: already uploaded and active.")
            counts["active"] += 1
            continue

        elif state == types.DocumentState.STATE_PENDING:
            print(f"Skipping {pdf_path.name}: document is still processing.")
            counts["pending"] += 1
            continue

        elif state == types.DocumentState.STATE_FAILED:
            print(f"Skipping {pdf_path.name}: previous processing failed.")
            counts["previously_failed"] += 1
            continue

        else:
            print(f"Skipping {pdf_path.name}: unknown document state ({state}).")
            counts["unknown"] += 1
            continue

    print(f"\nUploading {pdf_path.name}...")

    operation = client.file_search_stores.upload_to_file_search_store(
        file=str(pdf_path),
        file_search_store_name=STORE_NAME,
        config={"display_name": pdf_path.stem}
    )

    while not operation.done:
        time.sleep(5)
        operation = client.operations.get(operation)

    if operation.error is not None:
        print(f"Upload failed for {pdf_path.name}: {operation.error}")
        counts["upload_errors"] += 1
        continue

    print(f"{pdf_path.name} uploaded successfully.")
    counts["uploaded"] += 1

# Final summary
print("\n========== Upload Summary ==========")
print(f"Newly uploaded: {counts['uploaded']}")
print(f"Already active: {counts['active']}")
print(f"Still processing: {counts['pending']}")
print(f"Previously failed: {counts['previously_failed']}")
print(f"Unknown state: {counts['unknown']}")
print(f"Upload errors: {counts['upload_errors']}")
print("====================================")
