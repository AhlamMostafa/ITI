# Dreams University Smart University Assistant
## Project Documentation

## 1. Introduction

Dreams University Smart University Assistant is a Python/Streamlit
application for a fictional university. It provides role-based portals,
academic dashboards, document-grounded Gemini RAG, authenticated
Function Calling tools, document management, token usage tracking, and
estimated API cost reporting.

The project is an academic implementation. It uses fictional users,
students, instructors, grades, courses, policies, calendar dates, and
university services.

## 2. Project Background and Objectives

The project addresses the following needs:

- Give students a clear view of their academic records.
- Give instructors a secure view of courses assigned to them.
- Give administrators university data/document and usage visibility.
- Answer ordinary university questions from approved documents.
- Prevent general model knowledge from inventing university policies.
- Allow authenticated students to ask about their own average/pass status.
- Allow authenticated instructors to ask about assigned course results.
- Record Gemini token usage and display an estimated API cost.
- Keep student/instructor data access restricted to authorized records.

The system uses a simple CSV-based educational data model. It does not
claim to be a production university information system.

## 3. System Overview

The application starts at `app.py`. It:

1. Loads environment variables.
2. Creates a Streamlit page configuration.
3. Creates/restores a cookie manager.
4. Restores a signed session token when present.
5. Displays the login page when no user is authenticated.
6. Displays role-based navigation when a user is authenticated.
7. Routes the selected page to the appropriate dashboard or AI Assistant.

The three roles are:

- Student.
- Instructor.
- Administrator.

The main application uses one hidden Streamlit navigation page and an
application-level sidebar radio navigation.

## 4. Technologies and Tools

- Python 3.10+.
- Streamlit for the web interface.
- pandas for CSV data loading and analysis.
- Google Gemini Developer API via `google-genai`.
- Gemini File Search / File Search Store for RAG.
- Gemini Function Calling through manual function-call handling.
- `itsdangerous` for signed session tokens.
- `extra-streamlit-components` for cookie management.
- `python-dotenv` for environment variables.
- pytest for tests.
- `pypdf` for PDF text extraction.
- python-docx for DOCX text extraction.
- CSV files for fictional data.

## 5. System Architecture

```text
app.py
  -> login/session restore
  -> role-based sidebar navigation
  -> pages/student_dashboard.py
  -> pages/instructor_dashboard.py
  -> pages/admin_dashboard.py
  -> pages/ai_assistant.py

pages/ai_assistant.py
  -> current authenticated user
  -> conversation session state
  -> src/gemini_service.ask_question()

src/gemini_service.py
  -> Gemini API client
  -> Gemini File Search RAG
  -> role-aware Function Calling registration
  -> manual function-call execution
  -> usage tracking

src/ai_tools.py
  -> authenticated student tool closure
  -> authenticated instructor tool closure
  -> existing student/instructor services

src/student_service.py
  -> authenticated student linked ID
  -> CSV joins/calculations

src/instructor_service.py
  -> authenticated instructor linked ID
  -> assigned-course ownership validation
  -> course result calculations

src/usage_tracker.py
  -> token extraction/logging
  -> pricing/configuration
  -> cost calculation
```

The application uses manual Function Calling instead of automatic
function calling. Gemini returns a function call; the application extracts
it, executes the registered local Python tool, sends the function response
back to Gemini, and requests the final natural-language answer.

## 6. Project Directory Structure

```text
app.py
pages/
  ai_assistant.py
  student_dashboard.py
  instructor_dashboard.py
  admin_dashboard.py
src/
  auth.py
  session_auth.py
  ai_tools.py
  gemini_service.py
  usage_tracker.py
  student_service.py
  instructor_service.py
  admin_service.py
  document_processor.py
data/
  users.csv
  students.csv
  instructors.csv
  admins.csv
  courses.csv
  enrollments.csv
  grades.csv
  instructor_courses.csv
  usage_logs.csv
documents/
  academic_calendar.txt
  academic_policies.txt
  computer_science_department.txt
  student_faq.txt
  student_services.txt
tests/
setup_knowledge_base.py
requirements.txt
.env.example
.gitignore
README.md
docs/
  PROJECT_DOCUMENTATION.md
```

## 7. User Roles and Permissions

### Student

Students can:

- View their own dashboard.
- View their own course results and average.
- Use the AI Assistant.
- Use student tools only for their own linked student ID.
- Ask ordinary university questions through document RAG.

Students cannot:

- Supply another student's ID to the AI tool.
- Register or invoke instructor tools.
- Access instructor/admin dashboards.

### Instructor

Instructors can:

- View courses assigned to their linked instructor ID.
- View selected course students/results.
- Use the AI Assistant.
- Use `analyze_course_results(course_id)` only for assigned courses.
- Ask ordinary university questions through document RAG.

Instructors cannot:

- Analyze a course assigned to another instructor.
- Use student tools.
- Access admin dashboards.

### Admin

Administrators can:

- View overview metrics.
- View students, instructors, and courses.
- Manage local documents.
- View usage analytics and estimated API cost.
- Use the AI Assistant for ordinary RAG questions.

Admins do not receive student or instructor Function Calling tools.

## 8. Detailed Feature Explanation

### Authentication and session persistence

`app.py` displays a login form and calls `src.auth.authenticate_user()`.
`authenticate_user()`:

- Normalizes email and role.
- Loads `data/users.csv`.
- Verifies the entered password using PBKDF2-HMAC-SHA256.
- Returns a safe user dictionary with:
  - `user_id`
  - `email`
  - `role`
  - `linked_id`

The password hash/salt are not returned.

When “Remember me” is selected, `app.py` creates a signed session token
through `src/session_auth.create_session_token()`. The token is stored in
a cookie through `extra_streamlit_components.CookieManager`.

On a later app run, `restore_login_session()`:

- Checks the existing Streamlit session state.
- Reads the saved cookie.
- Validates the signed token.
- Loads the current account through `src.auth.get_user_by_id()`.
- Restores the authenticated user.

The session token lifetime is seven days. Explicit logout prevents
automatic restore during the logout flow.

### Student dashboard

`pages/student_dashboard.py` calls
`src.student_service.get_student_dashboard(user)`.

`get_student_dashboard()`:

- Calls `get_linked_id(user, STUDENT_ROLE)`.
- Uses the authenticated user's linked student ID.
- Loads student, course, enrollment, and grade CSV files.
- Joins enrollments, courses, and grades.
- Calculates each course total:

```text
coursework + midterm + final examination
```

- Calculates letter grades.
- Calculates overall average.
- Returns only the authenticated student's dashboard data.

The dashboard displays profile information, enrolled course count,
overall average, passed course count, and course result table.

### Instructor dashboard

`pages/instructor_dashboard.py` calls:

- `get_instructor_courses(user)`
- `get_course_students(user, course_id)`

`src/instructor_service.get_instructor_courses()` derives the linked
instructor ID and reads `data/instructor_courses.csv`.

`get_course_students()`:

- Verifies the instructor exists.
- Verifies the requested course exists.
- Verifies the course is assigned to the authenticated instructor.
- Loads enrollments/students/grades.
- Calculates course totals and letter grades.
- Returns course student records.

The dashboard displays assigned course information, course performance,
grade distribution, and a student results table.

### Admin dashboard

`pages/admin_dashboard.py` routes to:

- Overview.
- Students.
- Instructors.
- Courses.
- Documents.
- Usage Analytics.
- AI Assistant.

`src/admin_service.py` requires an authenticated admin role. It reads
fictional student/instructor/course/admin/enrollment CSV data and
provides local document management.

Document management supports TXT/PDF/DOCX upload, replacement, and
deletion. The admin UI explicitly warns that local changes are not
automatically synchronized with the Gemini File Search Store.

### AI Assistant and RAG workflow

`pages/ai_assistant.py` maintains a per-user conversation key:

```text
ai_assistant_messages_<user_id>
```

The UI:

- Displays conversation messages.
- Uses `st.chat_input()`.
- Sends questions to `src.gemini_service.ask_question()`.
- Stores assistant grounding/tool metadata.
- Provides a New Chat button that clears only the current user's key.

Ordinary university questions use Gemini File Search:

1. `setup_knowledge_base.py` creates/reuses a File Search Store.
2. The script uploads `.txt` files from `documents/`.
3. `src/gemini_service.ask_question()` sends:
   - System/document-only prompt.
   - Conversation context.
   - Current question.
   - Gemini File Search tool configured with the store.
4. Gemini retrieves relevant document chunks.
5. The prompt requires one grounding marker:
   - `GROUNDING:DOCUMENT`
   - `GROUNDING:PARTIAL`
   - `GROUNDING:NOT_FOUND`
6. `parse_grounding()` separates the marker from the answer.
7. `extract_sources()` extracts source titles from grounding citations.
8. A `DOCUMENT`/`PARTIAL` answer without sources is converted to
   `NOT_FOUND`.

This is the document-only RAG path for ordinary university questions.
The system prompt prohibits general knowledge, assumptions, and external
information.

### Student Function Calling tools

`src/gemini_service.build_function_tool()` registers:

- `calculate_student_average`
- `check_student_pass_status`

The application passes the current authenticated student linked ID to
`ask_question(current_student_id=...)`.

`src/ai_tools.create_authenticated_student_tools()` creates closures:

- The tool accepts a model-generated `student_id`.
- It compares it with the current authenticated student ID.
- A different ID returns `Access denied`.
- The allowed ID calls existing `student_service` calculations.

`calculate_student_average_for_id()`:

- Loads the student's dashboard.
- Returns average mark and course count.
- Returns a safe error for invalid IDs/no records.

`check_student_pass_status_for_id()`:

- Loads the student's courses.
- Counts courses >= 60.
- Counts courses < 60.
- Returns `PASSED` only if every course is >= 60.
- Returns overall average and pass mark.

Student tools retrieve authenticated student CSV data. They are not
document RAG answers.

### Instructor Function Calling tool

`src/gemini_service.build_instructor_function_tool()` registers:

- `analyze_course_results(course_id)`

The application passes:

- `current_role="instructor"`
- `current_instructor_id=user["linked_id"]`

`src/ai_tools.create_authenticated_instructor_tools()` creates a closure
for the current authenticated instructor.

The closure:

- Accepts a model-generated `course_id`.
- Calls `_analyze_course_for_instructor()`.
- Creates a synthetic authenticated instructor user containing the
  current linked instructor ID.
- Calls existing `src/instructor_service.analyze_course_results()`.

`analyze_course_results()` calls `get_course_students()`, which verifies
the course is assigned to the authenticated instructor.

The tool returns aggregate values only:

- Course ID.
- Total students.
- Average mark.
- Highest mark.
- Lowest mark.
- Passing count.
- Failing count.
- Passing percentage.
- Failing percentage.
- Pass mark.

The tool does not return individual student names, IDs, emails, or other
personal fields. The existing service's `low_performing_students` list is
not included in the AI tool output.

### RAG versus Function Calling data

Document RAG answers:

- Use Gemini File Search.
- Retrieve university document chunks.
- Require grounding markers.
- Display source titles.
- Are for ordinary university policies/calendar/services questions.

Function Calling answers:

- Use authenticated CSV-backed Python tools.
- Retrieve the current student's or instructor's authorized data.
- Are factual data results, not document citations.
- The prompt instructs the model to treat tool results as factual tool
  records rather than document sources.

The current prompt format requires every final answer to begin with a
grounding marker. The tool exception text instructs tool answers to start
with `GROUNDING:DOCUMENT`. This is a response-format protocol, not evidence
that the tool result came from a university document.

The implementation distinguishes the actual source in two ways:

- `tool_used=True` indicates a Python function call was executed.
- `tool_type="student"` or `"instructor"` identifies the tool category.

`ask_question()` sets `grounding=None` for tool responses. The final model
answer may still use
`GROUNDING:DOCUMENT` as a response-format marker, but this marker is
removed from service metadata when a Python tool was executed.

The service preserves:

- `tool_used=True`
- `tool_type="student"` or `"instructor"`
- `sources=[]`

The final Gemini call after function execution uses
`GenerateContentConfig()` with no tools. Ordinary RAG requests still
configure the File Search tool.

### Usage tracking and cost estimation

`src/usage_tracker.extract_usage()` reads Gemini usage metadata.

`log_usage()` appends records to `data/usage_logs.csv`:

- timestamp
- model
- input_tokens
- output_tokens
- thoughts_tokens
- total_tokens

Manual Function Calling logs:

- First Gemini API call that requested a function.
- Final Gemini API call that generated the natural-language answer.

`get_usage_summary()` totals recorded usage and calculates estimated cost.

`calculate_estimated_cost_breakdown()` calculates:

- Input cost.
- Output/thinking cost.
- Total cost.

Pricing is configurable through:

- `GEMINI_INPUT_PRICE_PER_MILLION`
- `GEMINI_OUTPUT_PRICE_PER_MILLION`

The default model pricing is stored in `MODEL_PRICING`.

Unknown models/unavailable pricing or missing input/output usage result
in unavailable cost rather than a misleading zero.

Admin Usage Analytics displays the estimated total cost, cost status,
token totals, and usage records.

### Document management

`src/admin_service.add_document()`:

- Requires admin role.
- Accepts non-empty bytes.
- Validates a simple file name.
- Supports `.txt`, `.pdf`, `.docx`.
- Rejects duplicate names.
- Writes to `documents/`.
- Extracts text to verify readable content.
- Removes the file if processing fails.

`update_document()`:

- Requires admin role.
- Writes a temporary file.
- Extracts text.
- Replaces the selected document.
- Removes the temporary file on failure.

`delete_document()`:

- Requires admin role.
- Validates the file name/extension.
- Deletes the selected local file.

The admin UI warns that these operations affect local documents only.
The Gemini File Search Store is not automatically synchronized.

## 9. Data Sources and CSV Files

The project uses fictional CSV data:

- `data/users.csv`: login email, PBKDF2 salt/hash, role, linked ID.
- `data/students.csv`: fictional student IDs/names/levels/departments.
- `data/instructors.csv`: fictional instructor IDs/names/departments.
- `data/admins.csv`: fictional admin records.
- `data/courses.csv`: course IDs/names/levels/credit hours.
- `data/enrollments.csv`: student-course enrollment records.
- `data/grades.csv`: coursework/midterm/final marks.
- `data/instructor_courses.csv`: instructor-course assignments.
- `data/usage_logs.csv`: Gemini token usage records.

The CSV files are educational sample data. They are not live university
records.

## 10. Knowledge Base and Document Processing

`documents/` contains fictional Dreams University text files:

- `academic_calendar.txt`
- `academic_policies.txt`
- `computer_science_department.txt`
- `student_faq.txt`
- `student_services.txt`

`setup_knowledge_base.py`:

- Loads `.env`.
- Creates a Gemini client.
- Reuses `GEMINI_FILE_SEARCH_STORE` if present.
- Otherwise creates a File Search Store.
- Lists existing store documents.
- Uploads `.txt` files from `documents/`.
- Skips active/pending existing documents.
- Writes a new store name to `.env`.

`src/document_processor.py` supports:

- `.txt`: UTF-8 text.
- `.pdf`: text extraction through `pypdf`.
- `.docx`: paragraph extraction through python-docx.

The admin document page accepts these formats. The knowledge-base setup
script currently uploads only `.txt` files.

## 11. Security and Access Control

Implemented controls:

- Password verification uses PBKDF2-HMAC-SHA256.
- Password hashes/salts are stored in CSV; plaintext passwords are not
  returned by authentication.
- Session tokens are signed and expire.
- Role checks are performed by `src/auth.require_role()`/
  `require_authenticated_role()`.
- `get_linked_id()` derives student/instructor IDs from authenticated
  linked IDs.
- Student dashboard uses the authenticated linked student ID.
- Student AI tools compare model-generated student IDs with the current
  authenticated student ID.
- Instructor course access checks `instructor_courses.csv`.
- Instructor AI tools use the current authenticated instructor linked ID.
- Instructor AI output excludes individual student personal fields.
- Admin service operations require admin role.
- `.env` is excluded by `.gitignore`.
- `.env.example` contains placeholders only.

Not claimed:

- This is not a production identity system.
- No database-level row security is implemented.
- No formal penetration test is documented.
- No production secrets manager is implemented.
- Production HTTPS and secure cookie configuration remain deployment
  responsibilities.

## 12. Installation and Configuration

Windows PowerShell:

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` using `.env.example` as the reference.

Initial knowledge-base setup:

- `GEMINI_API_KEY` is required.
- `GEMINI_FILE_SEARCH_STORE` may be blank or absent.
- `setup_knowledge_base.py` creates a store when it is absent and writes
  the store name to `.env`.
- `GEMINI_MODEL` is optional; the setup default is
  `gemini-3.5-flash-lite`.

Running the application:

- `GEMINI_API_KEY` is required for Gemini calls.
- `GEMINI_FILE_SEARCH_STORE` is required by the current
  `ask_question()` implementation for all AI Assistant questions,
  including authenticated student/instructor tool questions.
- `AUTH_SECRET_KEY` is required for persistent login and session restore.
- `COOKIE_SECURE` is optional.
- Cost override variables are optional.

Optional configuration:

- `GEMINI_MODEL`
- `COOKIE_SECURE`
- `GEMINI_INPUT_PRICE_PER_MILLION`
- `GEMINI_OUTPUT_PRICE_PER_MILLION`

Generate your own strong `AUTH_SECRET_KEY`. Never place real keys/secrets
in source code, README, tests, or GitHub.

Create/reuse the knowledge base:

```powershell
python setup_knowledge_base.py
```

If the setup script creates a new store, it writes the store name to
`.env`. If `GEMINI_FILE_SEARCH_STORE` already names an existing store,
the script reuses it without writing a new value.

## 13. How to Run the Application

From the project root:

```powershell
streamlit run app.py
```

Open the URL shown by Streamlit.

The login page accepts:

- Email.
- Password.
- Role selection.
- Remember-me option.

The application routes the authenticated user to the role-specific
sidebar navigation.

## 14. Testing and Test Results

Run:

```powershell
python -m pytest -q
```

Latest full-suite result:

```text
149 passed
```

The suite covers:

- Authentication.
- Role checks.
- Student service.
- Instructor service.
- Admin service.
- Document processing.
- Gemini service behavior.
- Student/instructor AI tools.
- Usage tracking/cost.
- Security integration.
- Data validation.

Current focused instructor/tool verification:

```text
74 passed
```

The mocked Gemini instructor function-call test verifies:

- `analyze_course_results` is registered for instructors.
- A model function call is extracted.
- The local tool is executed.
- A function response is sent back to Gemini.
- Final natural-language response is returned.
- `tool_type="instructor"`.

The student-role test verifies that a student role with a forged
instructor ID does not register the instructor function declaration.

Actual external Gemini API verification was performed:

- Simple Gemini connection response succeeded.
- Student average tool call succeeded.
- Student pass-status tool call succeeded.
- Instructor CS101 course-analysis tool call succeeded.

The real instructor API test returned:

```text
tool_used=True
tool_type=instructor
average=77.25
passing=3
pass_percentage=75
failing=1
fail_percentage=25
```

External API checks used the configured API key/model. Mocked tests are
not presented as external API verification.

Targeted implementation fixes:

- Tool responses now set `grounding=None`; the final model's
  `GROUNDING:DOCUMENT` marker is treated only as response-format output.
- Tool responses preserve `tool_used` and `tool_type`.
- Tool responses force `sources=[]` so they cannot be displayed as
  document citations.
- The final Gemini call after a function execution is configured with
  `GenerateContentConfig()` and no tools.
- Ordinary RAG questions still configure the File Search tool.

## 15. Limitations and Future Improvements

Current limitations:

- Gemini API availability/billing depend on the configured account/key.
- File Search Store setup requires network access.
- RAG source citations depend on Gemini grounding metadata.
- Gemini behavior/model availability may change.
- Estimated cost is based on recorded tokens/configured prices, not a
  billing invoice.
- Usage logs are a local CSV.
- Local document management does not automatically synchronize the
  Gemini File Search Store.
- The project uses fictional CSV data.
- No production database or identity provider is implemented.
- No formal penetration test is documented.
- Production HTTPS, secure cookie settings, secrets management, and
  authorization review remain deployment responsibilities.

Possible future improvements:

- A production database with row-level security.
- A production identity provider.
- Automatic File Search Store synchronization after document changes.
- Configurable model pricing per model.
- More detailed cost/billing ledger.
- Additional authorized AI tools.
- More comprehensive document ingestion formats.
- Production logging/monitoring.
- Formal security testing.

## 16. Conclusion

Dreams University Smart University Assistant demonstrates:

- Role-based authentication.
- Student/instructor/admin dashboards.
- Strict document-only RAG for ordinary university questions.
- Authenticated student Function Calling tools.
- Authenticated instructor course-analysis Function Calling.
- Course ownership validation.
- Aggregate instructor analysis without personal student fields.
- Token usage logging and estimated API cost.
- Local document management.
- Security-focused tests.

The system is suitable as an academic demonstration of a Streamlit,
CSV-backed, Gemini RAG/Function Calling application. It should not be
treated as a production university system.

## Application Screenshots

![Login Page](images/login.png)

![Student Dashboard](images/student-dashboard-1.png)
![Student Dashboard](images/student-dashboard-2.png)


![Instructor Dashboard](images/instructor-dashboard-1.png)
![Instructor Dashboard](images/instructor-dashboard-2.png)
![Instructor Dashboard](images/instructor-dashboard-3.png)


![Admin Dashboard](images/admin-dashboard.png)


![AI Assistant - Student Query](images/ai-assistant-student-query.png)


![AI Assistant - Instructor Course Analysis](images/ai-assistant-instructor-course-analysis.png)


![Admin Usage Analytics](images/admin-usage-analytics.png)
