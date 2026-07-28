import os
import json
import time
from groq import Groq, BadRequestError
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

DEFAULT_MODEL = "openai/gpt-oss-20b"


def call_groq(system_prompt: str, user_prompt: str, json_mode: bool = True, model: str = DEFAULT_MODEL, max_retries: int = 2) -> dict | str:
    """
    Calls the Groq LLM with a system + user prompt.
    If json_mode=True, asks the model to return strict JSON and parses it.
    Retries on transient JSON-validation failures from the model.
    """
    last_error = None

    for attempt in range(max_retries + 1):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.2,
                response_format={"type": "json_object"} if json_mode else None,
            )

            content = response.choices[0].message.content

            if json_mode:
                try:
                    return json.loads(content)
                except json.JSONDecodeError:
                    cleaned = content.strip().strip("```json").strip("```").strip()
                    return json.loads(cleaned)

            return content

        except BadRequestError as e:
            last_error = e
            if attempt < max_retries:
                time.sleep(0.5)
                continue
            raise
        except json.JSONDecodeError as e:
            last_error = e
            if attempt < max_retries:
                time.sleep(0.5)
                continue
            raise

    raise last_error