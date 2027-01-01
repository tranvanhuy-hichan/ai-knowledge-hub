"""Writes .env once, with fresh secrets. Never overwrites."""

import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    target = ROOT / ".env"
    if target.exists():
        print(".env already exists")
        return
    password = secrets.token_hex(16)
    text = (ROOT / ".env.example").read_text(encoding="utf-8")
    text = text.replace("DB_PASSWORD=", f"DB_PASSWORD={password}", 1).replace(":PASSWORD@", f":{password}@")
    text = text.replace("KH_JWT_SECRET=", f"KH_JWT_SECRET={secrets.token_hex(32)}", 1)
    target.write_text(text, encoding="utf-8")
    target.chmod(0o600)
    print(".env written")


if __name__ == "__main__":
    main()
