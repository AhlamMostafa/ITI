
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

STORE_NAME = "fileSearchStores/assembly-study-materials-qh5dp807pr6c"

response = client.interactions.create(
    model="gemini-3.5-flash-lite",
input="""
Answer the question using the uploaded study materials.

First, determine whether the retrieved materials contain enough information
to answer the question accurately.

Follow these rules:
1. If the materials directly explain the answer, answer using them.
2. If the materials are related but insufficient, clearly say so,
   then complete the answer using general knowledge.
3. If the materials contain no relevant information, answer using
   general knowledge and clearly state that the answer is outside the study materials.

Never claim that information comes from the materials unless they actually support it.
Do not invent sources or citations.

َQuestion:Explain how HTTP works and describe the difference between HTTP and HTTPS.""",    
tools=[
        {
            "type": "file_search",
            "file_search_store_names": [STORE_NAME]
        }
    ]
)

source_files = set()

for step in response.steps:
    if step.type == "model_output":
        for content in step.content:
            if content.type == "text":
                print("\nAnswer:")
                print(content.text)

                if content.annotations:
                    for annotation in content.annotations:
                        if annotation.type == "file_citation":
                            source_files.add(annotation.file_name)

if source_files:
    print("\n--- Sources ---")
    for file_name in sorted(source_files):
        print("File:", file_name)
else:
    print("\nNo file citations returned.")