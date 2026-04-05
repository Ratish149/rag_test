from django.conf import settings
from google import genai

client = genai.Client(api_key=settings.GOOGLE_API_KEY)


def answer_question(context, question):
    prompt = f"""
You are a helpful assistant.
Use the context below to answer the user's question.
If the answer is not in the context, say you don't know.

Context:
{context}

Question:
{question}
"""

    response = client.models.generate_content(
        model=settings.GEMINI_CHAT_MODEL,
        contents=prompt,
    )
    return response.text
