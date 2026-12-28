# Assembly Study Assistant

Assembly Study Assistant is a Streamlit chat application that helps students
study Assembly Language and the 8086 microprocessor using a shared, pre-indexed
collection of study documents. It uses Gemini File Search to retrieve study
material and Gemini to generate answers.

## Project Overview

Students often need more than a short definition to understand Assembly
instructions, examples, and related concepts. This assistant lets them ask
questions in a conversational interface, receive explanations informed by the
uploaded course materials, and ask follow-up questions within the same chat.

When the study materials do not fully answer a question, the prompt instructs
Gemini to distinguish material-supported information from additional general
knowledge. The application uses grounding markers to decide whether to display
file citations. These classifications are model-generated and are not an
independent verification of answer accuracy.

## Features

- **Study-material question answering:** Uses Gemini File Search with the
  configured Assembly study collection.
- **General-knowledge fallback:** The prompt allows general knowledge when
  retrieved material is insufficient or unavailable and asks Gemini to identify
  information outside the materials.
- **Grounding classification:** The prompt requests `GROUNDING:DOCUMENT`,
  `GROUNDING:MIXED`, or `GROUNDING:GENERAL` on the first line. The service
  removes a recognized marker before displaying the answer. It keeps sources
  for DOCUMENT and MIXED answers and hides them for GENERAL answers. If the
  marker is missing or invalid, the service preserves the answer and sources.
- **Source filenames:** The service collects filenames from Gemini
  `file_citation` annotations. These are model-returned attributions; the
  application does not independently verify that every claim is supported.
  Exact slide-level citations are not guaranteed.
- **English and Arabic questions:** The prompt asks Gemini to answer in the
  language of the student's question. The fixed labels used to separate
  supported and additional information in mixed answers are currently English.
- **Conversation management:** Students can create chats, switch between them,
  rename or delete them, and ask follow-up questions using the active chat's
  history.
- **Suggested questions:** The welcome screen provides example questions.
- **Light interface:** Streamlit UI styling is provided by custom CSS.

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.10 |
| Web application | Streamlit |
| Model and retrieval | Google Gemini API and Gemini File Search |
| Python SDK | `google-genai` |
| Environment configuration | `python-dotenv` |
| Styling | CSS |
| Automated marker tests | Python `unittest` |

The inspected local environment uses Python 3.10.11, Streamlit 1.65.0,
`google-genai` 2.33.0, and `python-dotenv` 1.2.5. 
The versions listed above reflect the development environment used
for this project. They are provided for reproducibility.

## Project Structure

```text
Lab5/
├── app.py
├── services/
│   └── rag_service.py
├── ui/
│   └── styles.css
├── documents/
│   ├── Sec1.pdf
│   ├── Sec2.pdf
│   ├── Sec3.pdf
│   └── Sec4.pdf
├── tests/
│   ├── __init__.py
│   └── test_grounding_markers.py
├── Task_Requirements/
│   ├── Assembly_Study_Assistant_Documentation.pdf
│   └── ITI Bridge.pdf
├── setup_knowledge_base.py
├── test_file_search.py
├── SPEC.md
├── requirements.txt
├── TESTING.md
└── .gitignore
```

`app.py` is the current Streamlit entry point. The two
`Assembly_Study_Assistant*.py` files are older standalone implementations.

## Requirements and Configuration

Use Python 3.10 or a compatible environment. To create a virtual environment
and install the versions present in the inspected local environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create a `.env` file in the project directory and provide a Gemini API key:

```dotenv
GEMINI_API_KEY=your_api_key_here
```

Keep the real key private. `.env` is listed in `.gitignore`.

The Gemini model and File Search Store name are configured as constants in
`services/rag_service.py`; the knowledge-base setup script also has a Store
constant. If using a different existing Store, keep those values consistent.
The application expects the Store to exist and be accessible. It does not
provide an in-app document upload or administration interface.

## Run the Application

From the project directory:

```powershell
streamlit run app.py
```

The app loads the CSS from `ui/styles.css`. Conversations are stored in
Streamlit session state and are not persisted to a database.

## Knowledge-Base Setup

`setup_knowledge_base.py` is an administrative script for listing documents in
the configured Store and uploading local PDFs that do not match an existing
document display name. It targets an existing Store; it does not create one.
It may make Gemini API requests and upload documents. Run it only when you
intend to perform knowledge-base setup, not as part of normal application
startup.

The script skips matching documents with active, pending, failed, or unknown
states and prints a summary. Review that summary; failed or unknown documents
are not automatically retried.

## Testing

Run the offline grounding-marker tests with the standard-library test runner:

```powershell
python -m unittest tests.test_grounding_markers -v
```

These tests mock the Gemini client and interaction response. They cover
DOCUMENT, MIXED, and GENERAL markers, plus missing and invalid marker fallback.
They do not make Gemini API requests.

`test_file_search.py` is a standalone live-API smoke script, not an offline
unit-test suite. Running it sends a question to Gemini using the configured
File Search Store. See `TESTING.md` for the broader manual test scenarios and
testing notes. Do not run `setup_knowledge_base.py` merely to test the chat
application.

## Limitations

- The available knowledge collection is focused on Assembly Language and the
  8086 materials in `documents/`.
- Retrieval and generated-answer accuracy depend on the documents and the
  model. General-knowledge answers may be inaccurate.
- Grounding markers are generated by the model. A marker or citation does not
  prove that the answer is correct or that a citation supports every claim.
- The application displays available citation filenames; slide-level
  attribution is not guaranteed.
- Conversation history is temporary and limited to the active Streamlit
  session.
- There is no student authentication, persistent conversation database, or
  in-app administrator/document-management interface.
- Gemini usage is subject to provider pricing, quotas, and rate limits.

## Future Improvements

Potential improvements for future versions include:

- Adding automated regression tests for RAG behavior and source visibility.
- Improving citation relevance and traceability.
- Adding persistent conversation storage.
- Introducing secure student authentication and administrative access controls.
- Improving error handling and user-facing error messages.
- Supporting additional study materials and subjects.