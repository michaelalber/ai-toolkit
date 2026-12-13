import httpx
import pytest

from ollama_evals.client import OllamaClient


def _mock_client(handler) -> httpx.Client:
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_loaded_context_reads_api_ps():
    urls = []

    def handler(request: httpx.Request) -> httpx.Response:
        urls.append(str(request.url))
        return httpx.Response(200, json={"models": [
            {"name": "other:1b", "model": "other:1b", "context_length": 2048},
            {"name": "m:7b", "model": "m:7b", "context_length": 32768},
        ]})

    client = OllamaClient("http://host:11434/v1", http_client=_mock_client(handler))
    assert client.loaded_context("m:7b") == 32768
    assert client.loaded_context("absent:1b") is None
    assert urls[0] == "http://host:11434/api/ps"


def test_loaded_context_is_none_when_server_omits_it_or_errors():
    def no_field(request):
        return httpx.Response(200, json={"models": [{"name": "m", "model": "m"}]})

    def boom(request):
        return httpx.Response(500)

    for handler in (no_field, boom):
        client = OllamaClient("http://h/v1", http_client=_mock_client(handler))
        assert client.loaded_context("m") is None


def test_chat_posts_to_completions_endpoint_and_parses_content():
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        import json

        captured["url"] = str(request.url)
        captured["body"] = json.loads(request.content)
        return httpx.Response(
            200,
            json={
                "model": "qwen2.5-coder:7b",
                "choices": [{"message": {"role": "assistant", "content": "42"}}],
            },
        )

    client = OllamaClient("http://host:11434/v1", http_client=_mock_client(handler))
    result = client.chat(
        model="qwen2.5-coder:7b",
        messages=[{"role": "user", "content": "2+2*20?"}],
        temperature=0.0,
        seed=7,
        num_ctx=8192,
    )

    assert captured["url"] == "http://host:11434/v1/chat/completions"
    assert captured["body"]["model"] == "qwen2.5-coder:7b"
    assert captured["body"]["temperature"] == 0.0
    assert captured["body"]["seed"] == 7
    assert captured["body"]["options"]["num_ctx"] == 8192
    assert result.content == "42"
    assert result.model == "qwen2.5-coder:7b"


def test_chat_parses_tool_calls():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "model": "llama3.1:8b",
                "choices": [
                    {
                        "message": {
                            "role": "assistant",
                            "content": None,
                            "tool_calls": [
                                {
                                    "id": "call_1",
                                    "type": "function",
                                    "function": {
                                        "name": "get_weather",
                                        "arguments": '{"city": "Paris"}',
                                    },
                                }
                            ],
                        }
                    }
                ],
            },
        )

    client = OllamaClient("http://host:11434/v1", http_client=_mock_client(handler))
    result = client.chat(model="llama3.1:8b", messages=[{"role": "user", "content": "weather?"}])

    assert result.content == ""
    assert len(result.tool_calls) == 1
    assert result.tool_calls[0]["name"] == "get_weather"
    assert result.tool_calls[0]["arguments"] == {"city": "Paris"}


def test_list_models_hits_native_tags_endpoint_not_v1():
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        return httpx.Response(
            200,
            json={"models": [{"name": "qwen2.5-coder:7b"}, {"name": "llama3.1:8b"}]},
        )

    client = OllamaClient("http://host:11434/v1", http_client=_mock_client(handler))
    models = client.list_models()

    assert captured["url"] == "http://host:11434/api/tags"
    assert models == ["qwen2.5-coder:7b", "llama3.1:8b"]


def test_chat_passes_tools_and_max_tokens():
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        import json

        captured["body"] = json.loads(request.content)
        return httpx.Response(200, json={"choices": [{"message": {"content": "ok"}}]})

    client = OllamaClient("http://host:11434/v1", http_client=_mock_client(handler))
    tools = [{"type": "function", "function": {"name": "f", "parameters": {}}}]
    client.chat(model="x", messages=[{"role": "user", "content": "hi"}], tools=tools, max_tokens=64)

    assert captured["body"]["tools"] == tools
    assert captured["body"]["max_tokens"] == 64


def test_tool_call_with_invalid_json_arguments_keeps_raw_string():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": None,
                            "tool_calls": [
                                {"function": {"name": "f", "arguments": "{not json"}}
                            ],
                        }
                    }
                ]
            },
        )

    client = OllamaClient("http://host:11434/v1", http_client=_mock_client(handler))
    result = client.chat(model="x", messages=[{"role": "user", "content": "hi"}])
    assert result.tool_calls[0]["arguments"] == "{not json"


def test_chat_raises_on_http_error():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(500, json={"error": "boom"})

    client = OllamaClient("http://host:11434/v1", http_client=_mock_client(handler))
    with pytest.raises(httpx.HTTPStatusError):
        client.chat(model="x", messages=[{"role": "user", "content": "hi"}])


def _auth_seen(
    monkeypatch, key: str | None, base_url: str = "https://ollama.com/v1"
) -> list[str | None]:
    """Authorization header on a chat and a list_models call, with OLLAMA_API_KEY = key."""
    if key is None:
        monkeypatch.delenv("OLLAMA_API_KEY", raising=False)
    else:
        monkeypatch.setenv("OLLAMA_API_KEY", key)
    seen: list[str | None] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request.headers.get("authorization"))
        if request.url.path.endswith("/api/tags"):
            return httpx.Response(200, json={"models": []})
        return httpx.Response(200, json={"choices": [{"message": {"content": "ok"}}]})

    client = OllamaClient(base_url, http_client=_mock_client(handler))
    client.chat(model="x", messages=[{"role": "user", "content": "hi"}])
    client.list_models()
    return seen


@pytest.mark.parametrize("base_url", [
    "http://192.168.1.20:11434/v1",      # LAN server over plain HTTP
    "http://127.0.0.1:11434/v1",
    "http://ollama.com/v1",              # right host, but not encrypted
    "https://ollama.com.evil.example/v1",
    "https://my-proxy.example/v1",
])
def test_cloud_key_is_never_sent_to_any_other_endpoint(monkeypatch, base_url):
    assert _auth_seen(monkeypatch, "test-key", base_url) == [None, None]


def test_chat_without_sampling_values_sends_none_of_them():
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        import json

        captured["body"] = json.loads(request.content)
        return httpx.Response(200, json={"choices": [{"message": {"content": "ok"}}]})

    client = OllamaClient("http://host:11434/v1", http_client=_mock_client(handler))
    client.chat(model="x", messages=[{"role": "user", "content": "hi"}], temperature=None)
    assert not {"temperature", "seed", "options"} & captured["body"].keys()


def test_sends_bearer_token_from_ollama_api_key(monkeypatch):
    """Ollama Cloud (https://ollama.com/v1) requires `Authorization: Bearer <key>`."""
    assert _auth_seen(monkeypatch, "test-key") == ["Bearer test-key", "Bearer test-key"]


def test_sends_no_authorization_without_ollama_api_key(monkeypatch):
    """A local server needs no key; send nothing rather than an empty bearer."""
    assert _auth_seen(monkeypatch, None) == [None, None]
