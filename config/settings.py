
import os

from dotenv import load_dotenv


load_dotenv()


def get_llm_config():
    provider = os.getenv("LLM_PROVIDER", "gemini").lower()
    model = os.getenv("LLM_MODEL")

    if not model:
        raise ValueError("LLM_MODEL is missing in .env")

    if provider == "gemini":
        api_key = os.getenv("GEMINI_API_KEY")
        base_url = os.getenv("GEMINI_BASE_URL")

        if not api_key:
            raise ValueError("GEMINI_API_KEY is missing in .env")

        if not base_url:
            raise ValueError("GEMINI_BASE_URL is missing in .env")

    elif provider == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
        base_url = None

        if not api_key:
            raise ValueError("OPENAI_API_KEY is missing in .env")

    else:
        raise ValueError("Unsupported LLM provider")

        model_config = {
        "model": model,
        "api_key": api_key
    }

    if base_url:
        model_config["base_url"] = base_url

    return {
        "config_list": [model_config],
        "temperature": 0.2,
        "timeout": 120,
        "cache": None
    }