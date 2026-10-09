"""Create a configured Groq client only when an API operation needs it."""

from groq import Groq

from app.config import GROQ_API_KEY


def get_groq_client() -> Groq:
    """Return an API client or fail clearly when credentials are not configured."""
    if not GROQ_API_KEY:
        raise RuntimeError(
            "GROQ_API_KEY is not configured. Add it to the project .env file."
        )
    return Groq(api_key=GROQ_API_KEY)
