from django.conf import settings
from google import genai

client = genai.Client(api_key=settings.GOOGLE_API_KEY)


def embed_texts(texts):
    embeddings = []
    for text in texts:
        result = client.models.embed_content(
            model=settings.GEMINI_EMBEDDING_MODEL,
            contents=text,
            config={"task_type": "retrieval_document"},
        )
        embeddings.append(result.embeddings[0].values)
    return embeddings


def embed_query(text):
    result = client.models.embed_content(
        model=settings.GEMINI_EMBEDDING_MODEL,
        contents=text,
        config={"task_type": "retrieval_query"},
    )
    return result.embeddings[0].values
