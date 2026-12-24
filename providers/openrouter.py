from .http_adapter import HttpProviderAdapter


class OpenRouterAdapter(HttpProviderAdapter):
    def __init__(self, **kwargs: object) -> None:
        kwargs.setdefault("name", "openrouter")
        kwargs.setdefault("api_key_env", "OPENROUTER_API_KEY")
        kwargs.setdefault("base_url", "https://openrouter.ai/api/v1")
        super().__init__(**kwargs)
