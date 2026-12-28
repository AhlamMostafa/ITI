
import os
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

# Initialize Gemini client
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

STORE_NAME = "fileSearchStores/assembly-study-materials-qh5dp807pr6c"
MODEL = "gemini-3.5-flash-lite"

PROMPT = """
Answer the question using the uploaded study materials.

First, determine whether the retrieved materials contain enough information
to answer the question accurately.

Classify the grounding of your answer based on the retrieved study materials,
not on whether a citation annotation was returned.

Your response must start with exactly one of these markers on the first line:

GROUNDING:DOCUMENT
GROUNDING:MIXED
GROUNDING:GENERAL

Choose the marker according to these rules:

1. GROUNDING:DOCUMENT:
If the materials directly explain the answer and support all substantive
claims, answer using those materials.

2. GROUNDING:MIXED:
If the materials support only part of the answer, use the materials for
the supported information and complete the answer using general knowledge.

You must clearly distinguish between the two parts:
- Label information supported by the study materials as
  "According to the study materials".
- Label additional information not found in the materials as
  "Additional general knowledge".

Do not present general-knowledge information as document-supported.
Do not imply that the entire answer comes from the study materials.

3. GROUNDING:GENERAL:
If the materials contain no relevant information, answer using general
knowledge and clearly state that the answer is outside the study materials.

Important:
- If the materials are related but insufficient, choose GROUNDING:MIXED,
  not GROUNDING:GENERAL.
- Never choose GROUNDING:DOCUMENT merely because a file citation was returned.
- A citation annotation alone does not prove that the cited material supports
  the answer.
- Never claim that information comes from the materials unless they actually
  support it.
- Do not invent sources or citations.

Output format:
- The first line must contain exactly one valid grounding marker.
- Do not put any other text before or on the same line as the marker.
- Start the student-facing answer on the second line.
- Do not repeat, translate, or explain the marker in the answer.

Answer in the same language as the student's question.
Explain technical concepts clearly and step by step.

Use the previous conversation only to understand the context
of the student's current question and references such as "it" or "this".
Do not treat previous assistant answers as study material sources.
"""


def ask_question(question, conversation_history):
    conversation = ""

    for message in conversation_history:
        role = "Student" if message["role"] == "user" else "Assistant"
        conversation += f"\n{role}: {message['content']}\n"

    current_input = f"""
{PROMPT}

Previous conversation:
{conversation}

New question:
{question}
"""

    response = client.interactions.create(
        model=MODEL,
        input=current_input,
        tools=[
            {
                "type": "file_search",
                "file_search_store_names": [STORE_NAME]
            }
        ]
    )

    answer = ""
    source_files = set()

    for step in response.steps:
        if step.type == "model_output":
            for content in step.content:
                if content.type == "text":
                    answer += content.text

                    if content.annotations:
                        for annotation in content.annotations:
                            if annotation.type == "file_citation":
                                source_files.add(annotation.file_name)

        # Extract the grounding marker from the first line
    first_line, separator, remaining_answer = answer.partition("\n")

    marker = first_line.rstrip("\r")

    valid_markers = {
        "GROUNDING:DOCUMENT",
        "GROUNDING:MIXED",
        "GROUNDING:GENERAL"
    }

    if marker in valid_markers:
        # Remove the marker from the displayed answer
        answer = remaining_answer

        # Hide sources only for fully general-knowledge answers
        if marker == "GROUNDING:GENERAL":
            source_files.clear()

    return answer, sorted(source_files)
