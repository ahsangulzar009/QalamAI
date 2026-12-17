from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI
from src.config.config import get_settings

settings = get_settings()

groq_llm = ChatGroq(
    model="openai/gpt-oss-120b", 
    api_key=settings.groq_api_key.get_secret_value(),
    temperature=0.3,
    max_retries=2,
)
google_llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite", 
    api_key=settings.google_api_key.get_secret_value(),
    temperature=0.3,
    max_retries=2,
)

llm = groq_llm.with_fallbacks(
  [google_llm]
)


def structured_llm(schema):
    return groq_llm.with_structured_output(schema).with_fallbacks(
        [google_llm.with_structured_output(schema)]
    )