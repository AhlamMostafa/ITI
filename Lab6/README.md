# Dreams University Smart University Assistant

Dreams University is a fictional university platform built as a Python
assignment project. It combines role-based authentication, student and
instructor academic dashboards, an admin portal, Gemini document RAG,
authenticated Function Calling tools, usage tracking, and estimated API
cost reporting.

All users, records, policies, calendar dates, courses, and university
services are fictional and intended only for educational/testing purposes.

## Objectives

The system addresses these practical problems:

- Students need a single place to view academic records and ask document
  questions.
- Instructors need a secure view of assigned course results.
- Administrators need data/document management and AI usage visibility.
- University questions should be answered from approved documents rather
  than general model knowledge.
- Student and instructor AI analysis must remain restricted to authorized
  records.
- API token usage and estimated cost should be visible for monitoring.

## Implemented features

### Authentication and roles

- Email/password login through `src/auth.py`.
- PBKDF2 password verification with stored salts/hashes.
- Student, instructor, and admin roles.
- Signed persistent login cookie through `src/session_auth.py`.
- Role-based sidebar navigation in `app.py`.
- Logout and session restoration.

### Student dashboard

- Authenticated student's profile.
- Enrolled courses and course totals.
- Letter grades.
- Overall average.
- Passed course count.
- Course result table.

The student dashboard derives the student ID from the authenticated
user's `linked_id`; it does not accept a student ID from the student.

### Instructor dashboard

- Courses assigned to the authenticated instructor.
- Selected course information.
- Enrolled student results.
- Course average, highest/lowest marks, pass rate, and failed count.
- Grade distribution chart.
- Student results table.

Course access is restricted by `data/instructor_courses.csv`.

### Admin dashboard

- University overview metrics.
- Student, instructor, and course management views.
- Local document management:
  - Upload TXT/PDF/DOCX.
  - Replace an existing document with the same file name.
  - Delete a document.
- Usage Analytics:
  - Recorded requests.
  - Input/output/thinking/total token metrics.
  - Estimated API cost.
  - Cost availability status.
  - Usage log table.

The admin document page warns that local document changes are not
automatically synchronized with the Gemini File Search Store.

### AI Assistant

The AI Assistant is available to students, instructors, and admins.

General university questions use Gemini File Search RAG:

- Relevant content is retrieved from the configured File Search Store.
- The system prompt requires document grounding markers.
- Source document titles are displayed when citations are available.
- Answers without source citations are rejected as document-supported
  answers.
- Ordinary university questions remain document-only.

Authenticated student tools:

- `calculate_student_average(student_id)`
- `check_student_pass_status(student_id)`

The student tools use existing fictional CSV data and only accept the
current authenticated student's linked ID.

Authenticated instructor tool:

- `analyze_course_results(course_id)`

This tool uses the existing `src/instructor_service.py` course ownership
checks and returns aggregate course statistics:

- Average mark.
- Highest and lowest marks.
- Passing student count.
- Failing student count.
- Passing percentage.
- Failing percentage.
- Total students.
- Pass mark.

The instructor tool does not return individual student names/IDs or
personal fields.

### Usage tracking and estimated cost

`src/usage_tracker.py` logs:

- Timestamp.
- Gemini model.
- Input tokens.
- Output tokens.
- Thinking tokens.
- Total tokens.

Manual Function Calling logs each Gemini API call separately. The cost
calculator uses configurable model pricing. The default
`gemini-3.5-flash-lite` paid-tier prices are:

- Input: $0.30 per 1M tokens.
- Output including thinking tokens: $2.50 per 1M tokens.

These prices are defaults from Google's official
[Gemini API pricing page](https://ai.google.dev/gemini-api/docs/pricing).
Environment overrides can update them later. The displayed value is
explicitly labeled as an estimate, not a billing invoice.

## Technologies

- Python 3.10+
- Streamlit
- pandas
- Google Gemini Developer API via `google-genai`
- Gemini File Search / File Search Store
- Gemini Function Calling
- `itsdangerous`
- `extra-streamlit-components`
- `python-dotenv`
- pytest
- PyPDF (`pypdf`)
- python-docx
- CSV fictional data

## Project structure

```text
app.py                         Entry point, login, session, role navigation
pages/
  ai_assistant.py              AI chat UI and authenticated tool context
  student_dashboard.py         Student dashboard
  instructor_dashboard.py      Instructor dashboard
  admin_dashboard.py           Admin views, documents, usage analytics
src/
  auth.py                      Password authentication and role checks
  session_auth.py              Signed persistent session cookies
  ai_tools.py                  Authenticated student/instructor tools
  gemini_service.py            Gemini RAG and manual Function Calling
  usage_tracker.py             Token logging and estimated cost
  student_service.py           Student CSV calculations
  instructor_service.py        Assigned-course ownership and analysis
  admin_service.py             Admin CSV/document operations
  document_processor.py        TXT/PDF/DOCX text extraction
data/                          Fictional CSV records and usage log
documents/                     Fictional Dreams University knowledge files
tests/                         Unit/integration-style/security tests
setup_knowledge_base.py        Create/reuse Gemini File Search Store
docs/PROJECT_DOCUMENTATION.md Detailed technical/user documentation
.gitignore                     Excludes .env and local environments
.env.example                   Environment variable template
requirements.txt               Python dependencies
```

## Installation

Windows PowerShell commands:

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and provide your own values. Never commit real API keys or
secrets.

## Environment variables

Use `.env.example` as the reference:

| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | Gemini API key |
| `GEMINI_MODEL` | Gemini model; default `gemini-3.5-flash-lite` |
| `GEMINI_FILE_SEARCH_STORE` | File Search Store name; setup can create it |
| `AUTH_SECRET_KEY` | Strong random secret for signed session tokens |
| `COOKIE_SECURE` | `true` for HTTPS secure cookies; default `false` |
| `GEMINI_INPUT_PRICE_PER_MILLION` | Optional input price override |
| `GEMINI_OUTPUT_PRICE_PER_MILLION` | Optional output/thinking price override |

`GEMINI_FILE_SEARCH_STORE` can be created automatically by:

```powershell
python setup_knowledge_base.py
```

The setup script uploads `.txt` files from `documents/` and writes the
store name to `.env`.

Initial setup:

- `GEMINI_API_KEY` is required.
- `GEMINI_FILE_SEARCH_STORE` can be left blank; `setup_knowledge_base.py`
  creates the store and writes the name to `.env`.
- `GEMINI_MODEL` is optional; the default is
  `gemini-3.5-flash-lite`.

Running the application:

- `GEMINI_API_KEY` is required for Gemini calls.
- `GEMINI_FILE_SEARCH_STORE` is required by the current
  `ask_question()` implementation for all AI Assistant questions,
  including authenticated student/instructor tool questions.
- `AUTH_SECRET_KEY` is required for persistent login and session restore.
- `COOKIE_SECURE` is optional.
- Cost override variables are optional.

## Run the application

From the project root:

```powershell
streamlit run app.py
```

Open the URL shown by Streamlit.

## Run tests

```powershell
python -m pytest -q
```

The latest full suite result is:

```text
149 passed
```

The suite covers authentication, role security, CSV services, document
processing, Gemini service behavior, AI tools, usage tracking, admin
service, and security integration.

## Security and access control

- Passwords are stored as PBKDF2 hashes and salts, not plaintext.
- Session tokens are signed and expire after seven days.
- Student dashboard/tool access derives the student ID from the
  authenticated user's `linked_id`.
- Student tools reject a model-generated different student ID.
- Instructor course access requires the course to be assigned to the
  authenticated instructor's linked ID.
- Instructor AI analysis returns aggregate statistics only.
- Students cannot register or invoke instructor tools.
- Admin operations require an authenticated admin role.
- `.env` is excluded by `.gitignore`.
- `.env.example` contains placeholders only.

These controls are application-level controls for this educational project.
Production deployment would require HTTPS, secure secrets management,
production authorization review, and a production database/identity
provider.

## Current limitations

- Gemini API availability and billing depend on the configured API key.
- File Search Store setup requires network access.
- Ordinary RAG answers depend on Gemini citations/grounding metadata.
- Gemini behavior and model availability may change.
- Estimated cost is based on recorded tokens and configured prices; it is
  not a billing invoice.
- Usage logs are a local CSV, not a production billing ledger.
- Local document changes are not automatically synchronized to the
  Gemini File Search Store.
- The project uses fictional CSV data and is not a real university system.
- Production HTTPS and secure cookie settings are deployment concerns.

## Detailed documentation

See [docs/PROJECT_DOCUMENTATION.md](docs/PROJECT_DOCUMENTATION.md) for
the complete technical and user-oriented system explanation.
