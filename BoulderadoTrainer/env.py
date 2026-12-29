"""Reads the configuration from the environment and from the file .env in the project directory (see .env.example)."""
import os
from pathlib import Path

ENV_FILE = Path(__file__).resolve().parent.parent / '.env'


def load_env_file(path=ENV_FILE):
    """Lines are KEY=value. Variables that are already set in the environment win."""
    if not path.exists():
        return
    for line in path.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if line and not line.startswith('#') and '=' in line:
            key, value = line.split('=', 1)
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in '"\'':
                value = value[1:-1]
            os.environ.setdefault(key.strip(), value)


def env_bool(name, default=False):
    value = os.environ.get(name)
    return default if value is None else value.strip().lower() in ('1', 'true', 'yes', 'on')
