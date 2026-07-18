import os
from typing import Any, Dict

from dotenv import load_dotenv
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider

load_dotenv()

CLI_CONTEXT_SETTINGS: Dict[str, Any] = {
    "help_option_names": ["-h", "--help"],
}

OPENCODE_ZEN_BASE_URL = os.getenv("OPENCODE_API_URL", "https://opencode.ai/zen/v1")
OPENCODE_API_KEY = os.getenv("OPENCODE_API_KEY", "")
DEFAULT_MODEL = os.getenv("OPENCODE_MODEL", "deepseek-v4-flash-free")


class ConfigError(ValueError):
    pass


def validate_environment() -> None:
    if not OPENCODE_API_KEY:
        raise ConfigError(
            (
                "Missing environment parameter: OPENCODE_API_KEY.\n"
                "Please ensure this key is exported in your terminal "
                "or specified in a .env file."
            )
        )


def get_configured_model() -> OpenAIChatModel:
    provider = OpenAIProvider(
        base_url=OPENCODE_ZEN_BASE_URL,
        api_key=OPENCODE_API_KEY,
    )
    return OpenAIChatModel(DEFAULT_MODEL, provider=provider)
