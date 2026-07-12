from __future__ import annotations

import discord

from .i18n import I18n


def _get_locale(obj: discord.Interaction | discord.Locale | str) -> str:
    """Extract a locale string from whatever the caller passes in."""
    if isinstance(obj, discord.Interaction):
        return str(obj.locale)
    if isinstance(obj, discord.Locale):
        return str(obj)
    return str(obj)


def t(
    obj: discord.Interaction | discord.Locale | str,
    key: str,
    *,
    fallback: str | None = None,
) -> str:
    """
    Return the translation for *key* in the locale of *obj*.

    *obj* can be a ``discord.Interaction``, a ``discord.Locale``, or a
    plain locale string (e.g. ``"de"`` or ``"de-DE"``).

    Examples::

        # Inside a slash command:
        title = t(interaction, "embed.test.title")

        # With an explicit fallback instead of raising:
        footer = t(interaction, "embed.test.footer", fallback="—")

    :param obj:      Object to extract the locale from.
    :param key:      Dotted YAML key (e.g. ``"embed.test.title"``).
    :param fallback: Value to return when the key is missing.
    :raises KeyError: When the key is missing and no *fallback* is given.
    """
    locale = _get_locale(obj)
    return I18n.get_instance().get(locale, key, fallback=fallback)
