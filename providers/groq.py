from .http_adapter import HttpProviderAdapter


class GroqAdapter(HttpProviderAdapter):
    def __init__(self, **kwargs: object) -> None:
        kwargs.setdefault("name", "groq")
        kwargs.setdefault("api_key_env", "GROQ_API_KEY")
        kwargs.setdefault("base_url", "https://api.groq.com/openai/v1")
        super().__init__(**kwargs)
