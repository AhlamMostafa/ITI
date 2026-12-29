
import os
import time
from pathlib import Path

from dotenv import load_dotenv, set_key
from google import genai
from google.genai import types


# Project paths
PROJECT_DIR = Path(__file__).resolve().parent
DOCUMENTS_DIR = PROJECT_DIR / "documents"
ENV_FILE = PROJECT_DIR / ".env"

# Load environment variables
load_dotenv(ENV_FILE)

MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
STORE_NAME = os.getenv("GEMINI_FILE_SEARCH_STORE")

SUPPORTED_EXTENSIONS = {".txt"}


def get_client():
    """Create a Gemini client using the API key."""
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured.")

    return genai.Client(api_key=api_key)


def get_or_create_store(client):
    """Reuse the existing File Search Store or create a new one."""
    store_name = os.getenv("GEMINI_FILE_SEARCH_STORE")

    if store_name:
        print(f"Using existing File Search Store: {store_name}")
        return store_name

    store = client.file_search_stores.create(
        config={
            "display_name": "Dreams University Knowledge Base"
        }
    )

    store_name = store.name

    set_key(
        str(ENV_FILE),
        "GEMINI_FILE_SEARCH_STORE",
        store_name
    )

    os.environ["GEMINI_FILE_SEARCH_STORE"] = store_name

    print(f"Created new File Search Store: {store_name}")
    print("Store name saved in .env")

    return store_name


def get_existing_documents(client, store_name):
    """Return existing documents indexed in the store."""
    documents = client.file_search_stores.documents.list(
        parent=store_name,
        config={"page_size": 20}
    )

    existing = {}

    for document in documents:
        name = (document.display_name or "").strip().casefold()

        if name:
            existing[name] = document

    return existing


def upload_document(client, store_name, file_path):
    """Upload one document and wait for processing to finish."""
    print(f"\nUploading: {file_path.name}")

    operation = client.file_search_stores.upload_to_file_search_store(
        file=str(file_path),
        file_search_store_name=store_name,
        config={
            "display_name": file_path.name
        }
    )

    while not operation.done:
        time.sleep(5)
        operation = client.operations.get(operation)

    if operation.error is not None:
        print(f"Upload failed: {operation.error}")
        return False

    print(f"Uploaded and processed: {file_path.name}")
    return True


def main():
    if not DOCUMENTS_DIR.exists():
        raise FileNotFoundError(
            f"Documents folder not found: {DOCUMENTS_DIR}"
        )

    files = sorted(
        file_path
        for file_path in DOCUMENTS_DIR.iterdir()
        if file_path.is_file()
        and file_path.suffix.lower() in SUPPORTED_EXTENSIONS
    )

    if not files:
        raise RuntimeError("No supported documents found.")

    client = get_client()
    store_name = get_or_create_store(client)

    existing_documents = get_existing_documents(
        client,
        store_name
    )

    counts = {
        "uploaded": 0,
        "skipped": 0,
        "failed": 0
    }

    for file_path in files:
        existing_document = existing_documents.get(
            file_path.name.casefold()
        )

        if existing_document:
            state = existing_document.state

            if state == types.DocumentState.STATE_ACTIVE:
                print(f"Already indexed, skipping: {file_path.name}")
                counts["skipped"] += 1
                continue

            if state == types.DocumentState.STATE_PENDING:
                print(f"Still processing, skipping: {file_path.name}")
                counts["skipped"] += 1
                continue

            print(
                f"Existing document has state {state}: "
                f"{file_path.name}"
            )
            counts["failed"] += 1
            continue

        success = upload_document(
            client,
            store_name,
            file_path
        )

        if success:
            counts["uploaded"] += 1
        else:
            counts["failed"] += 1

    print("\nKnowledge Base Setup Summary")
    print("----------------------------")
    print(f"Uploaded: {counts['uploaded']}")
    print(f"Skipped:  {counts['skipped']}")
    print(f"Failed:   {counts['failed']}")
    print(f"Store:    {store_name}")


if __name__ == "__main__":
    main()
