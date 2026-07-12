from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml


class I18n:
    """
    Singleton that holds all loaded translations.
    Instantiate once in main.py — t() and the auto-patch use this instance.
    """

    _instance: "I18n | None" = None

    def __init__(
        self,
        lang_dir: str | Path = "lang",
        fallback: str = "en",
    ) -> None:
        self.lang_dir = Path(lang_dir)
        self.fallback = fallback
        self._lang: dict[str, Any] = {}
        self._commands: dict[str, Any] = {}
        self.load()
        I18n._instance = self

    @classmethod
    def get_instance(cls) -> "I18n":
        if cls._instance is None:
            raise RuntimeError(
                "I18n not initialised. Call I18n() in main.py before starting the bot."
            )
        return cls._instance

    def load(self) -> None:
        self._lang.clear()
        self._commands.clear()
        for file in self.lang_dir.glob("*.yaml"):
            with open(file, encoding="utf-8") as f:
                self._lang[file.stem] = yaml.safe_load(f) or {}
        commands_dir = self.lang_dir / "commands"
        if commands_dir.is_dir():
            for file in commands_dir.glob("*.yaml"):
                with open(file, encoding="utf-8") as f:
                    self._commands[file.stem] = yaml.safe_load(f) or {}

    def reload(self) -> None:
        self.load()

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    @staticmethod
    def _resolve(data: dict, key: str) -> str | None:
        """Return value for dotted key, or None if not found."""
        for part in key.split("."):
            if not isinstance(data, dict) or part not in data:
                return None
            data = data[part]
        return data if isinstance(data, str) else None

    @staticmethod
    def _strip(locale: str) -> str:
        return str(locale).split("-")[0]

    # ------------------------------------------------------------------
    # Public
    # ------------------------------------------------------------------

    def get(self, locale: str, key: str, *, fallback: str | None = None) -> str:
        lang = self._strip(locale)
        for candidate in (lang, self.fallback):
            result = self._resolve(self._lang.get(candidate, {}), key)
            if result is not None:
                return result
        if fallback is not None:
            return fallback
        raise KeyError(f"Translation key '{key}' not found for locale '{locale}'.")

    def get_command(self, locale: str, key: str, *, fallback: str | None = None) -> str:
        lang = self._strip(locale)
        for candidate in (lang, self.fallback):
            result = self._resolve(self._commands.get(candidate, {}), key)
            if result is not None:
                return result
        if fallback is not None:
            return fallback
        raise KeyError(f"Command key '{key}' not found for locale '{locale}'.")

    def translate_string(self, locale: str, text: str, **variables: Any) -> str:
        """
        Translate *text* for *locale*.

        - If *text* is a plain dotted key (e.g. ``"embed.test.title"``),
          it is looked up directly.
        - If *text* contains ``{key.path}`` placeholders, each is replaced
          with its translation (other ``{variable}`` placeholders are left
          for the caller to fill in).
        - Anything that can't be resolved is returned unchanged.

        Variables (e.g. ``user=mention``) are substituted last.
        """
        # Pure key — e.g. "embed.test.title"
        if _is_key(text):
            resolved = self.get(locale, text, fallback=text)
        else:
            # Replace {some.dotted.key} patterns inline
            def replace_key(m: re.Match) -> str:
                candidate = m.group(1)
                result = self.get(locale, candidate, fallback=None)
                return result if result is not None else m.group(0)

            resolved = re.sub(r"\{([a-z][a-z0-9_.]*)\}", replace_key, text)

        # Substitute caller-supplied variables, e.g. {user}
        if variables:
            try:
                resolved = resolved.format(**variables)
            except (KeyError, ValueError):
                pass

        return resolved


# Keys look like "some.dotted.key" — all lowercase letters, digits, dots, underscores
_KEY_RE = re.compile(r"^[a-z][a-z0-9_.]*$")

def _is_key(text: str) -> bool:
    return bool(_KEY_RE.match(text)) and "." in text
