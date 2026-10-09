"""Generate answers constrained to retrieved document evidence."""

from typing import Any

from app.config import GROQ_MODEL
from app.generation.client import get_groq_client


def generate_answer(question: str, sources: list[dict[str, Any]]) -> str:
    """Answer using only retrieved excerpts and require page citations."""
    evidence = "\n\n".join(
        (
            f"[{source['filename']}, p. {source['page_number']}]\n"
            f"{source['content']}"
        )
        for source in sources
    )
    response = get_groq_client().chat.completions.create(
        model=GROQ_MODEL,
        temperature=0,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a careful financial-document assistant. Answer the "
                    "question using only the supplied document excerpts. Do not "
                    "infer missing facts or provide personalized financial advice. "
                    "If the excerpts do not contain the answer, say so clearly. "
                    "Cite every factual claim with the supplied filename and page "
                    "number, for example [report.pdf, p. 4]. Preserve currencies, "
                    "units, and reporting periods exactly as written."
                ),
            },
            {
                "role": "user",
                "content": f"Document excerpts:\n{evidence}\n\nQuestion: {question}",
            },
        ],
    )
    answer = response.choices[0].message.content
    if not answer:
        raise RuntimeError("The language model returned an empty answer.")
    return answer
