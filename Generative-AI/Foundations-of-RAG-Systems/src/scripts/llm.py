import os
from getpass import getpass
import time
from groq import Groq, RateLimitError, APIConnectionError, APIStatusError

if "GROQ_API_KEY" not in os.environ:
    os.environ["GROQ_API_KEY"] = getpass("Enter your Groq API Key: ")

DEFAULT_MODEL = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b")
groq_client = Groq()
SYSTEM_PROMPT = "You are a helpful assistant that answers questions based strictly on the provided context."

def get_llm_response(
    prompt: str,
    model: str = DEFAULT_MODEL,
    temperature: float = 0.2,
    max_tokens: int = 2048,          # reasoning tokens count toward this limit
    reasoning_effort: str = "low",   # "low" | "medium" | "high"
    max_retries: int = 3,
) -> str:
    """
    Send a RAG prompt to Groq and return the model's answer.

    Args:
        prompt: Final prompt containing the query and retrieved context.
        model: Groq model ID (default: openai/gpt-oss-120b).
        temperature: Sampling temperature; low values keep answers grounded.
        max_tokens: Max output tokens, including reasoning tokens.
        reasoning_effort: Reasoning depth: "low", "medium" or "high".
        max_retries: Retry attempts on rate-limit or connection errors.

    Returns:
        The answer text.

    Raises:
        RuntimeError: On non-retryable API errors, an empty response, or
            when all retries fail.
    """
    for attempt in range(1, max_retries + 1):
        try:
            response = groq_client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                temperature=temperature,
                max_completion_tokens=max_tokens,
                reasoning_effort=reasoning_effort,
            )
            content = response.choices[0].message.content
            if not content:
                raise RuntimeError(
                    "Empty response. The model may have used all tokens on reasoning; "
                    "try increasing max_tokens."
                )
            return content.strip()

        except RateLimitError:
            wait = 2 ** attempt
            print(f"Rate limit hit. Retrying in {wait}s (attempt {attempt}/{max_retries})...")
            time.sleep(wait)

        except APIConnectionError as e:
            print(f"Connection error: {e}. Retrying...")
            time.sleep(2 ** attempt)

        except APIStatusError as e:
            # 401 = bad key, 404 = model not found, 400 = bad request. Retrying won't help.
            raise RuntimeError(f"Groq API error {e.status_code}: {e.message}") from e

    raise RuntimeError("Failed to get a response from Groq after several retries.")