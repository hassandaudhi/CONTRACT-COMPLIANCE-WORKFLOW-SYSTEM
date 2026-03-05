from langchain_google_genai import ChatGoogleGenerativeAI

from app.config import GOOGLE_API_KEY, MODEL_NAME


def get_llm(model_name: str | None = None) -> ChatGoogleGenerativeAI:
    """Return a configured Gemini LLM instance.

    This is the single place where the model provider is referenced.
    To swap providers, modify only this file.
    """
    return ChatGoogleGenerativeAI(
        model=model_name or MODEL_NAME,
        temperature=0.2,
        google_api_key=GOOGLE_API_KEY,
    )
