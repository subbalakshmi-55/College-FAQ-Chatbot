"""FAQ loading, NLP preprocessing, and TF-IDF question matching."""

import json
import re
from pathlib import Path
from typing import Any

from nltk.stem import PorterStemmer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


DEFAULT_FAQ_PATH = Path(__file__).with_name("faqs.json")
FALLBACK_RESPONSE = (
    "I'm sorry, I couldn't find a suitable answer in the college FAQs. "
    "Try asking about admissions, courses, fees, timings, exams, attendance, "
    "the library, scholarships, hostel, or contact details."
)
STOP_WORDS = {
    "a", "an", "are", "as", "at", "be", "can", "do", "does", "for", "how",
    "i", "in", "is", "it", "me", "of", "on", "or", "the", "to", "we",
}
TOKEN_PATTERN = re.compile(r"[a-z0-9]+")


class FAQDataError(ValueError):
    """Raised when the FAQ file is missing, malformed, or has no usable entries."""


def preprocess_text(text: str) -> str:
    """Lowercase, tokenize, remove common filler words, and stem each token."""
    tokens = TOKEN_PATTERN.findall(text.lower())
    stemmer = PorterStemmer()
    useful_tokens = [
        stemmer.stem(token) for token in tokens if token not in STOP_WORDS
    ]
    return " ".join(useful_tokens)


def load_faqs(faq_path: Path | str = DEFAULT_FAQ_PATH) -> list[dict[str, Any]]:
    """Read and validate FAQ entries from a JSON file."""
    path = Path(faq_path)
    try:
        with path.open(encoding="utf-8") as faq_file:
            data = json.load(faq_file)
    except FileNotFoundError as error:
        raise FAQDataError(f"File not found: {path}") from error
    except json.JSONDecodeError as error:
        raise FAQDataError(f"Invalid JSON in {path}: {error.msg}") from error
    except OSError as error:
        raise FAQDataError(f"Could not read {path}: {error}") from error

    if not isinstance(data, list):
        raise FAQDataError("The FAQ JSON must contain a list of FAQ objects.")

    valid_faqs = []
    for item in data:
        if not isinstance(item, dict):
            continue
        question = item.get("question")
        answer = item.get("answer")
        variations = item.get("variations", [])
        if (
            not isinstance(question, str)
            or not question.strip()
            or not isinstance(answer, str)
            or not answer.strip()
            or not isinstance(variations, list)
            or not all(isinstance(value, str) for value in variations)
        ):
            continue
        valid_faqs.append(
            {
                **item,
                "question": question.strip(),
                "answer": answer.strip(),
                "variations": [value.strip() for value in variations if value.strip()],
            }
        )

    if not valid_faqs:
        raise FAQDataError(
            "No valid FAQs found. Each FAQ needs a non-empty question and answer."
        )
    return valid_faqs


class FAQChatbot:
    """Find the most similar FAQ question using TF-IDF and cosine similarity."""

    def __init__(
        self,
        faq_path: Path | str = DEFAULT_FAQ_PATH,
        similarity_threshold: float = 0.12,
    ) -> None:
        self.faqs = load_faqs(faq_path)
        self.similarity_threshold = similarity_threshold
        self._question_texts: list[str] = []
        self._faq_indexes: list[int] = []

        # Train on each FAQ's main question and its alternative phrasings.
        for faq_index, faq in enumerate(self.faqs):
            for question in [faq["question"], *faq["variations"]]:
                processed_question = preprocess_text(question)
                if processed_question:
                    self._question_texts.append(processed_question)
                    self._faq_indexes.append(faq_index)

        if not self._question_texts:
            raise FAQDataError("The FAQ questions contain no usable words.")

        self.vectorizer = TfidfVectorizer()
        self.question_matrix = self.vectorizer.fit_transform(self._question_texts)

    def match_question(self, question: str) -> dict[str, Any] | None:
        """Return the closest FAQ if the query is non-empty and relevant enough."""
        if not isinstance(question, str) or not question.strip():
            return None

        processed_question = preprocess_text(question)
        if not processed_question:
            return None
        query_vector = self.vectorizer.transform([processed_question])
        scores = cosine_similarity(query_vector, self.question_matrix).flatten()
        best_index = int(scores.argmax())
        if float(scores[best_index]) < self.similarity_threshold:
            return None
        return self.faqs[self._faq_indexes[best_index]]

    def get_answer(self, question: str) -> str | None:
        """Return an FAQ answer, or None when no suitable FAQ matches."""
        match = self.match_question(question)
        return match["answer"] if match else None
