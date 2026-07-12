"""
Monkey-patches discord.py so that translation keys are resolved
automatically whenever you send messages, create embeds, or build buttons.

Apply once by calling ``apply_patches()`` from ``I18nBot`` or manually.
"""
from __future__ import annotations

from typing import Any

import discord

from .i18n import I18n


# ── helpers ──────────────────────────────────────────────────────────────────

def _locale_from(obj: Any) -> str | None:
    """Try to find a locale string attached to an object."""
    if isinstance(obj, discord.Interaction):
        return str(obj.locale)
    locale = getattr(obj, "_i18n_locale", None)
    return str(locale) if locale else None


def _translate(locale: str, value: Any, **variables: Any) -> Any:
    if not isinstance(value, str) or not value:
        return value
    return I18n.get_instance().translate_string(locale, value, **variables)


def _patch_embed(embed: discord.Embed, locale: str) -> discord.Embed:
    if embed.title:
        embed.title = _translate(locale, embed.title)
    if embed.description:
        embed.description = _translate(locale, embed.description)
    if embed.footer.text:
        embed._footer["text"] = _translate(locale, embed.footer.text)  # type: ignore[index]
    if embed.author.name:
        embed._author["name"] = _translate(locale, embed.author.name)  # type: ignore[index]
    for field in embed.fields:
        field.name = _translate(locale, field.name)   # type: ignore[assignment]
        field.value = _translate(locale, field.value)  # type: ignore[assignment]
    return embed


def _patch_view(view: discord.ui.View, locale: str) -> None:
    for child in view.children:
        if isinstance(child, discord.ui.Button) and child.label:
            child.label = _translate(locale, child.label)
        elif isinstance(child, discord.ui.Select) and child.placeholder:
            child.placeholder = _translate(locale, child.placeholder)


def _process_kwargs(locale: str, content: Any, kwargs: dict) -> Any:
    # Translate content string
    variables = {k: v for k, v in kwargs.items() if not isinstance(v, (discord.Embed, discord.ui.View))}
    if isinstance(content, str):
        content = _translate(locale, content, **variables)

    # Translate embed(s)
    if "embed" in kwargs and isinstance(kwargs["embed"], discord.Embed):
        kwargs["embed"] = _patch_embed(kwargs["embed"], locale)
    if "embeds" in kwargs:
        kwargs["embeds"] = [
            _patch_embed(e, locale) if isinstance(e, discord.Embed) else e
            for e in kwargs["embeds"]
        ]

    # Translate view buttons/selects
    if "view" in kwargs and isinstance(kwargs["view"], discord.ui.View):
        _patch_view(kwargs["view"], locale)

    return content


# ── patches ───────────────────────────────────────────────────────────────────

_ORIGINAL_SEND_MESSAGE = discord.InteractionResponse.send_message
_ORIGINAL_EDIT_MESSAGE = discord.InteractionResponse.edit_message
_ORIGINAL_SEND_FOLLOWUP = discord.Webhook.send


async def _patched_send_message(
    self: discord.InteractionResponse,
    content: Any = None,
    *,
    count: int | None = None,
    **kwargs: Any,
) -> None:
    locale = _locale_from(self._parent)  # type: ignore[attr-defined]
    if locale:
        content = _process_kwargs(locale, content, kwargs)
    await _ORIGINAL_SEND_MESSAGE(self, content, **kwargs)


async def _patched_edit_message(
    self: discord.InteractionResponse,
    *,
    count: int | None = None,
    **kwargs: Any,
) -> None:
    locale = _locale_from(self._parent)  # type: ignore[attr-defined]
    if locale:
        _process_kwargs(locale, None, kwargs)
    await _ORIGINAL_EDIT_MESSAGE(self, **kwargs)


def apply_patches() -> None:
    """
    Monkey-patch discord.py's send/edit methods so that translation keys
    in ``content``, embed fields, and button labels are resolved automatically.

    Called automatically by :class:`I18nBot`. You can also call it manually.
    """
    discord.InteractionResponse.send_message = _patched_send_message  # type: ignore[method-assign]
    discord.InteractionResponse.edit_message = _patched_edit_message  # type: ignore[method-assign]
