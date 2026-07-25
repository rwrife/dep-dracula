import requests
import yaml
import httpx


def ping() -> None:
    requests.get("https://example.com", timeout=1)
