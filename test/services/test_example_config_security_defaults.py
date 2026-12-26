from pathlib import Path

import toml


def test_example_api_listens_on_loopback_by_default():
    """A fresh local install must not expose the API to the whole network."""
    repository_root = Path(__file__).resolve().parents[2]
    config = toml.loads(
        (repository_root / "config.example.toml").read_text(encoding="utf-8")
    )

    assert config["listen_host"] == "127.0.0.1"
    assert config["listen_port"] == 8080
