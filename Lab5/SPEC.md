# Assembly Study Assistant

## 1. Project Overview

Assembly Study Assistant is a Generative AI-powered web application that helps Computer Science students understand Assembly Language concepts.

The application uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from a fixed collection of Assembly study materials and generate context-aware answers.

It can also answer questions outside the uploaded materials using the LLM's general knowledge, provided that such answers are clearly identified as external to the study documents.

The application provides a conversational learning experience, allowing students to ask follow-up questions and maintain multiple separate conversations during their active application session.

## 2. Project Objectives

- Help students understand Assembly Language concepts.
- Provide detailed and easy-to-understand explanations.
- Allow students to identify the sources supporting the answers.
- Answer questions beyond the uploaded materials when appropriate.
- Clearly distinguish between document-based answers and general knowledge answers.
- Support contextual follow-up questions within conversations.
- Provide a simple and intuitive conversational interface.
- Organize conversations so students can create, revisit, rename, and delete them during their active session.

## 3. Target Users

**Primary Users:** Computer Science students studying Assembly Language.

**Administrator:** Manages and provides the study documents.

The administrator manages the study materials, which are uploaded and indexed before students use the application.

Students can interact with the available documents through questions but cannot upload or modify them.

## 4. Functional Requirements

### FR-01: Document Management

- The administrator provides the study documents.
- Documents are uploaded and indexed using Gemini File Search.
- Documents are uploaded and indexed once.
- Students use the same shared document collection.
- Students cannot upload or modify documents.
- The application reuses the existing indexed document collection when answering questions.

### FR-02: Question Answering

- Students can submit questions in Arabic or English.
- The system searches the available study materials for relevant information.
- The LLM generates detailed and easy-to-understand answers.
- The response language follows the language of the student's question.
- Relevant examples and code explanations should be included when available.
- The assistant should acknowledge when it cannot provide a reliable answer.

### FR-03: Source Attribution

- Document-based answers should identify their supporting sources.
- Source information should include the document or section name and slide number whenever available.
- Students can explicitly ask where a particular piece of information came from.
- The application displays available source references below the corresponding answer.
- The application must not invent source references.

### FR-04: General Knowledge Fallback

- If relevant information is found in the study materials, the assistant answers using the retrieved context.
- If the retrieved information is insufficient or unavailable, the assistant may answer using its general knowledge.
- General knowledge answers must clearly state that the information is outside the uploaded study materials.
- General knowledge must never be presented as information retrieved from the documents.
- If the model cannot provide a reliable answer, it should acknowledge its limitations.

### FR-05: User Interface

- Provide a web interface using Streamlit.
- Provide a simple, clean, and intuitive Light Theme.
- Display a welcome screen when a new conversation is opened.
- Provide suggested questions to help students start interacting with the assistant.
- Display student and assistant messages in a conversational layout.
- Provide a chat input area for submitting questions.
- Display relevant source references below assistant responses.
- Allow students to start a new conversation.
- Provide a sidebar containing the conversation history.
- Allow students to switch between existing conversations.
- Allow students to rename conversations.
- Allow students to delete conversations.

### FR-06: Conversation Management and Context

- The application supports multiple separate conversations.
- Each conversation maintains its own message history.
- The assistant uses previous messages within the active conversation to understand follow-up questions and contextual references.
- Conversation history is maintained using Streamlit session state.
- Switching between conversations must preserve their separate message histories during the active session.
- Starting a new conversation creates an independent conversation without previous conversational context.
- Students can rename and delete individual conversations.

## 5. Answer Requirements

Answers should:

- Be detailed but easy to understand.
- Explain technical concepts clearly and step by step.
- Include relevant examples from the documents when available.
- Explain code snippets step by step when relevant.
- Preserve technical terminology where appropriate.
- Follow the language of the user's question.
- Clearly identify the information source.
- Use previous conversation context to understand follow-up questions.
- Avoid presenting unsupported information as document-based knowledge.

## 6. Technical Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.10 |
| Web Interface | Streamlit |
| LLM | Google Gemini |
| RAG Service | Gemini File Search |
| API Integration | Google GenAI SDK |
| Environment Configuration | python-dotenv |
| Conversation Management | Streamlit Session State |
| UI Styling | CSS |
| Version Control | Git and GitHub |
| Development Environment | Visual Studio Code |

## 7. High-Level Architecture

The application follows a modular architecture that separates the user interface, RAG functionality, and styling.

### 7.1 Document Preparation

1. The administrator provides Assembly study documents.
2. The documents are uploaded and indexed using Gemini File Search.
3. The indexed document collection is reused for subsequent student queries.

### 7.2 Question Answering Workflow

1. A student submits a question through the Streamlit interface.
2. The application retrieves the active conversation history.
3. The current question and relevant previous messages are passed to the RAG service.
4. Gemini File Search retrieves relevant information from the indexed study materials.
5. Gemini generates an answer based on the available study context and the application's instructions.
6. If the study materials are insufficient, the assistant may use general knowledge with a clear disclaimer.
7. The application extracts the available source citations.
8. The answer and source references are displayed in the conversation.

### 7.3 Conversation Management

1. The application stores conversations in Streamlit session state.
2. Each conversation has a unique identifier, title, and message history.
3. Students can create, switch between, rename, and delete conversations.
4. The active conversation history is used as context for subsequent questions.

### 7.4 Project Structure

```text
Lab5/
│
├── app.py
├── Assembly_Study_Assistant.py
├── Assembly_Study_Assistant_backup.py
│
├── services/
│   └── rag_service.py
│
├── ui/
│   └── styles.css
│
├── documents/
│   ├── Sec1.pdf
│   ├── Sec2.pdf
│   ├── Sec3.pdf
│   └── Sec4.pdf
│
├── setup_knowledge_base.py
├── test_file_search.py
├── SPEC.md
├── .env
└── .gitignore
```

**Main application components:**

- `app.py`: Main application entry point, user interface, and conversation management.
- `services/rag_service.py`: Gemini integration, File Search requests, answer generation, and source extraction.
- `ui/styles.css`: Application styling and visual appearance.
- `setup_knowledge_base.py`: Document upload and indexing.
- `test_file_search.py`: Independent testing of the File Search functionality.

## 8. Non-Functional Requirements

- Simple and intuitive user interface.
- Consistent and readable visual design.
- Secure API key management through environment variables.
- Clear error handling.
- Avoid unnecessary API requests.
- Reuse indexed documents instead of uploading them repeatedly.
- Keep the implementation modular and maintainable.
- Maintain separation between individual conversation histories.
- Distinguish clearly between retrieved information and general knowledge.
- Keep the application responsive during normal usage.

## 9. Testing and Validation

The application is tested using questions and scenarios covering:

### 9.1 RAG and Retrieval Testing

- Questions whose answers are explicitly available in the documents.
- Questions requiring explanations of code examples.
- Questions involving information from different sections.
- Questions whose answers are not available in the documents.
- Questions that partially overlap with the available materials.
- Questions asking for the exact source of information.

### 9.2 Language Testing

- Arabic questions.
- English questions.
- Verification that the response language follows the question language.

### 9.3 General Knowledge Fallback Testing

- Questions unrelated to the uploaded study materials.
- Verification that external knowledge is clearly identified.
- Verification that unsupported document citations are not intentionally invented.

### 9.4 Conversation Testing

- Follow-up questions that depend on previous messages.
- Verification that the assistant understands contextual references.
- Creating multiple conversations.
- Switching between conversations.
- Verifying that each conversation maintains its own history.
- Renaming conversations.
- Deleting conversations.
- Starting a new conversation without previous context.

### 9.5 User Interface Testing

- Welcome screen display.
- Suggested question functionality.
- Chat input and message display.
- Source reference display.
- Sidebar navigation.
- Conversation management controls.

Testing evaluates answer accuracy, retrieval behavior, source attribution, fallback behavior, language consistency, conversation context, and user interface functionality.

## 10. Current Limitations

- The application currently supports Assembly study materials only.
- Answer accuracy depends on document quality and retrieval performance.
- Exact slide-level attribution is not guaranteed; currently, the application displays available file citation information.
- Image-based information in study materials requires additional validation.
- General knowledge answers may contain inaccuracies.
- Conversation history is temporary and maintained within the active Streamlit session.
- Conversations are not permanently stored in a database.
- No user authentication or individual student account management is currently implemented.
- The application does not currently provide administrator authentication or an in-app document management interface.
- API usage is subject to provider rate limits and pricing policies.

## 11. Project Deliverables

- Functional Streamlit web application.
- Modular Python source code.
- Gemini File Search integration.
- Conversation management functionality.
- User interface with Light Theme styling.
- Configuration and setup instructions.
- Technical documentation.
- Testing examples and observations.
- Updated project specification.
- Completed Bridge Checklist.
