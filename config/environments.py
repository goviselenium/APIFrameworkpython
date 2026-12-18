"""Environment selection for the API test framework.

The active environment is resolved in this order (highest wins):
1. `--env=staging` CLI option (registered in pyproject.toml / conftest).
2. `ENV` environment variable.
3. `default_env` in pyproject.toml `[tool.framework]` (currently "dev").
"""
from __future__ import annotations

import os

VALID_ENVS = ("dev", "qa", "staging")


def resolve_env(cli_env: str | None = None) -> str:
    """Return the validated active environment name."""
    env = cli_env or os.getenv("ENV", "dev")
    if env not in VALID_ENVS:
        raise ValueError(
            f"Unknown environment '{env}'. Valid environments: {', '.join(VALID_ENVS)}"
        )
    return env


def env_file_path(env: str) -> str:
    """Return the path of the env-specific dotenv file."""
    return os.path.join(os.path.dirname(os.path.dirname(__file__)), "config", f".env.{env}")
