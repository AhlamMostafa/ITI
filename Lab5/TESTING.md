# Assembly Study Assistant — Testing & Validation

## 1. Testing Objectives

The purpose of testing is to verify that the Assembly Study Assistant:

- Runs without Python syntax errors.
- Provides the expected Streamlit interface and conversation-management features.
- Sends questions and conversation history to the RAG service correctly.
- Handles empty inputs and service errors appropriately.
- Retrieves relevant information from the uploaded Assembly study materials.
- Distinguishes between document-based answers and general knowledge.
- Provides appropriate source attribution.
- Supports English and Arabic questions.
- Handles follow-up questions using conversation context.

Testing includes automated checks using mocked responses, manual tests using the real Gemini File Search service, and static code reviews.

## 2. Testing Environment

- Python 3.10.11
- Streamlit
- Google Gemini API / Gemini File Search
- Google GenAI SDK (`google-genai==2.33.0`)
- Streamlit AppTest
- Python AST parsing
- Mocked Gemini SDK responses for offline testing

**Important:** Automated UI and service tests used mocked responses. They did not verify actual Gemini retrieval accuracy or the correctness of citations against the uploaded PDFs.

## 3. Test Results

### 3.1 RAG and Question Answering Tests

| ID | Test Description | Status | Notes |
|---|---|---|---|
| RAG-01 | Answer questions using information available in the study materials. | PASS | Real questions about AX registers, MUL, arrays, and Assembly instructions were tested against the uploaded materials. |
| RAG-02 | Explain Assembly concepts and instructions accurately. | PASS | Tested explanations included 8-bit vs. 16-bit MUL, CALL vs. RET, and LOOP behavior. |
| RAG-03 | Answer questions outside the study materials with a clear disclaimer. | PASS | RAM vs. ROM was correctly identified as outside the uploaded materials. The answer was provided using general knowledge, and no sources were displayed. |
| RAG-04 | Distinguish between information supported by the materials and external knowledge. | PASS | Signed vs. unsigned numbers was tested as a mixed answer. The assistant clearly separated information supported by the study materials from additional general knowledge. |
| RAG-05 | Provide relevant source attribution for document-supported and mixed answers, and hide internal sources for fully external answers. | PASS | Tested three cases: MUL (document-supported), signed vs. unsigned numbers (mixed), and HTTP vs. HTTPS (general knowledge). Relevant study sources were displayed for the first two cases, and no study sources were displayed for the general-knowledge answer. |
### 3.2 Language Tests

| ID | Test Description | Status | Notes |
|---|---|---|---|
| LANG-01 | Answer questions in English using English responses. | PASS | English questions were tested with the real Gemini service. |
| LANG-02 | Answer questions in Arabic using Arabic responses. | PASS | Arabic questions were tested with the real Gemini service. |

### 3.3 Conversation Management Tests

| ID | Test Description | Status | Notes |
|---|---|---|---|
| CHAT-01 | Understand follow-up questions using previous conversation context. | PASS | Follow-up questions were tested during development using real conversation context. |
| CHAT-02 | Create a new independent conversation. | PASS | A new conversation opened with an empty welcome screen. |
| CHAT-03 | Switch between conversations and restore their messages. | PASS | Separate conversations retained their own messages. |
| CHAT-04 | Rename an existing conversation. | PASS | The updated title appeared in the sidebar. |
| CHAT-05 | Delete a conversation after confirmation. | PASS | The conversation was removed and a fresh chat was opened. |
| CHAT-06 | Ensure a new conversation does not receive previous conversation history. | PASS | The mocked RAG service received an empty history for the new conversation. |

### 3.4 User Interface Tests

| ID | Test Description | Status | Notes |
|---|---|---|---|
| UI-01 | Display the welcome screen correctly. | PASS | Welcome content rendered successfully. |
| UI-02 | Submit a suggested question and display its response. | PASS | Verified using a mocked RAG response. |
| UI-03 | Submit a question through the chat input. | PASS | Verified using a mocked RAG response. |
| UI-04 | Expand the Sources section and display source information. | PASS | Manually verified that the Sources section expands and displays source filenames correctly. |
| UI-05 | Select a saved conversation from the sidebar. | PASS | The selected conversation was displayed. |

### 3.5 Error Handling Tests

| ID | Test Description | Status | Notes |
|---|---|---|---|
| ERR-01 | Prevent empty or whitespace-only questions from reaching the RAG service. | PASS | Empty and whitespace-only inputs are rejected using whitespace validation with `strip()`. |
| ERR-02 | Handle service/API errors without crashing the application. | PASS | A simulated service exception was caught and displayed in the conversation. This was not a real API failure. |

## 4. Additional Automated Checks and Code Reviews

| Check | Status | Notes |
|---|---|---|
| Python syntax validation | PASS | All six authored Python files were parsed successfully without syntax errors. |
| RAG request construction | PASS | A mocked SDK verified model/store configuration, conversation history, current question, and citation deduplication. |
| Empty RAG response handling | PASS | The service returned an empty answer and no sources when the mocked response contained no output steps. |
| Empty model output in the UI | PASS | The application displayed its fallback message: "Sorry, no answer was returned." |
| Whitespace-only input validation | PASS | The updated validation was manually verified. |
| Knowledge-base document listing | PASS | Static review confirmed that the SDK document listing method is used correctly. |
| Duplicate upload prevention | PASS | Static review confirmed that existing document names are normalized and checked before uploading. |
| Document state handling | PASS | ACTIVE, PENDING, FAILED, and unknown states are handled without automatically re-uploading existing documents. |
| Upload operation polling | PASS | The polling approach and error handling were checked against the locally installed SDK version 2.33.0. |
| Knowledge-base final summary | PASS | Counters and the final summary report upload and skip outcomes. |
| DOCUMENT marker parsing | PASS | Mock-based unittest verifies that the marker is removed and source filenames are preserved. |
| MIXED marker parsing | PASS | Mock-based unittest verifies that the marker is removed and source filenames are preserved. |
| GENERAL marker parsing | PASS | Mock-based unittest verifies that the marker is removed and source filenames are hidden. |
| Missing marker fallback | PASS | Mock-based unittest verifies that the original answer and source filenames are preserved. |
| Invalid marker fallback | PASS | Mock-based unittest verifies that the original answer and source filenames are preserved. |

**Important:** The knowledge-base setup script was reviewed statically only. It was not executed, and no API requests or document uploads were performed during this review.

## 5. Known Issues and Potential Improvements


### Confirmed Observations

1. **Grounding classification**

   The application uses explicit grounding markers (DOCUMENT, MIXED, GENERAL) to determine whether study sources should be displayed. The classification depends on the Gemini model and may occasionally be incorrect.

2. **Citation relevance**

   Citation annotations do not independently guarantee that the cited documents support the answer. Relevant source attribution was manually verified in the tested document-supported and mixed questions.

### Potential Improvements

1. **Grounding classification:** Consider adding automated regression tests for grounding marker extraction and source visibility.

2. **Error messages:** Avoid displaying raw exception details directly to students. Use a user-friendly message and keep technical details for debugging.

3. **Gemini client initialization:** Improve configuration validation and startup error handling.


## 6. Remaining Manual Testing

The following scenarios still require verification:

- Verify behavior during an actual Gemini API failure, if available.
- Continue testing new questions to monitor grounding classification accuracy.
- Verify that source attribution remains relevant across different document-supported and mixed questions.

**Important:** Do not run `setup_knowledge_base.py` during these tests. The existing File Search store should be reused.

## 7. Testing Limitations

- Automated UI tests used mocked RAG responses and did not test real retrieval.
- Mocked service tests verified request construction, not the quality of Gemini-generated answers.
- Passing UI tests do not guarantee that generated answers are factually correct.
- Citation presence alone does not guarantee that every statement is supported by the cited document.
- Conversation history is maintained in Streamlit session state and is not persistent after the session ends.
- The knowledge-base setup script has not been executed as part of the latest static review.

## 8. Overall Testing Summary

The main application interface, conversation-management features, mocked RAG integration, basic error handling, and knowledge-base setup logic have been tested or reviewed successfully.

Real Gemini tests during development confirmed that the application can answer questions about the uploaded Assembly materials, handle questions outside the materials, and respond in Arabic and English.

However, citation relevance and the distinction between document-supported information and external knowledge require further attention.

A small number of manual verification tasks remain before the testing process can be considered complete.