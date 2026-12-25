import pytest
from app import validate_apify_path


@pytest.mark.parametrize("path,method", [
    ("/users/me", "GET"),
    ("/store?search=facebook&limit=10", "GET"),
    ("/acts/apify~playwright-scraper/runs", "POST"),
    ("/actor-runs/abc123", "GET"),
    ("/actor-runs/abc123/abort", "POST"),
    ("/datasets/abc123/items?clean=true&limit=100", "GET"),
])
def test_allowed_routes(path, method):
    assert validate_apify_path(path, method) == path


@pytest.mark.parametrize("path,method", [
    ("https://evil.example", "GET"),
    ("//evil.example/path", "GET"),
    ("/../../etc/passwd", "GET"),
    ("/users/me", "POST"),
    ("/datasets/abc/items", "POST"),
    ("/anything/arbitrary", "GET"),
])
def test_rejects_unsafe_routes(path, method):
    with pytest.raises(ValueError):
        validate_apify_path(path, method)
