"""
Monkey-patches discord.py so that translation keys are resolved
automatically whenever you send messages, create embeds, or build buttons.

Apply once by calling ``apply_patches()`` from ``I18nBot`` or manually.
"""
from __future__ import annotations

import copy
import functools
import inspect
from collections.abc import Awaitable, Callable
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


def _patch_embed(embed: discord.Embed, locale: str, **variables: Any) -> discord.Embed:
    # Work on a copy, so the keys are kept if the embed is sent again in another language
    embed = copy.deepcopy(embed)
    if embed.title:
        embed.title = _translate(locale, embed.title, **variables)
    if embed.description:
        embed.description = _translate(locale, embed.description, **variables)
    if embed.footer.text:
        embed._footer["text"] = _translate(locale, embed.footer.text, **variables)  # type: ignore[index]
    if embed.author.name:
        embed._author["name"] = _translate(locale, embed.author.name, **variables)  # type: ignore[index]
    # embed.fields only returns copies of the fields
    for field in getattr(embed, "_fields", []):
        field["name"] = _translate(locale, field["name"], **variables)
        field["value"] = _translate(locale, field["value"], **variables)
    return embed


def _patch_view(view: discord.ui.View, locale: str, **variables: Any) -> None:
    for child in view.children:
        if isinstance(child, discord.ui.Button) and child.label:
            child.label = _translate(locale, child.label, **variables)
        elif isinstance(child, discord.ui.Select) and child.placeholder:
            child.placeholder = _translate(locale, child.placeholder, **variables)


def _process_kwargs(locale: str, kwargs: dict[str, Any], variables: dict[str, Any]) -> None:
    """Translate the content, embeds and view in *kwargs* in place."""
    if "content" in kwargs:
        kwargs["content"] = _translate(locale, kwargs["content"], **variables)

    if isinstance(kwargs.get("embed"), discord.Embed):
        kwargs["embed"] = _patch_embed(kwargs["embed"], locale, **variables)
    if kwargs.get("embeds"):
        kwargs["embeds"] = [
            _patch_embed(e, locale, **variables) if isinstance(e, discord.Embed) else e
            for e in kwargs["embeds"]
        ]

    if isinstance(kwargs.get("view"), discord.ui.View):
        _patch_view(kwargs["view"], locale, **variables)


# ── patches ───────────────────────────────────────────────────────────────────

def _localized(
    original: Callable[..., Awaitable[Any]], get_source: Callable[[Any], Any]
) -> Callable[..., Awaitable[Any]]:
    """
    Wrap a send/edit method so that keys are translated before it is called.

    Keyword arguments that *original* does not know are used as variables.
    *get_source* returns the object that holds the locale.
    """
    params = inspect.signature(original).parameters

    @functools.wraps(original)
    async def wrapper(self: Any, *args: Any, **kwargs: Any) -> Any:
        locale = _locale_from(get_source(self))
        if locale is None:
            return await original(self, *args, **kwargs)

        if args:  # content is the only positional argument
            content, *args = args
            kwargs["content"] = content
        variables = {k: kwargs.pop(k) for k in list(kwargs) if k not in params}
        _process_kwargs(locale, kwargs, variables)
        return await original(self, *args, **kwargs)

    return wrapper


_patched_send_message = _localized(
    discord.InteractionResponse.send_message, lambda response: response._parent
)
_patched_edit_message = _localized(
    discord.InteractionResponse.edit_message, lambda response: response._parent
)
_patched_edit_original_response = _localized(
    discord.Interaction.edit_original_response, lambda interaction: interaction
)


class _FollowupWebhook(discord.Webhook):
    """A followup webhook that knows the locale of its interaction."""

    __slots__ = ("_i18n_locale",)

    send = _localized(discord.Webhook.send, lambda webhook: webhook)


def _patched_followup(self: discord.Interaction) -> discord.Webhook:
    # Same as the original property, including the cache
    try:
        return self._cs_followup
    except AttributeError:
        data = {"id": self.application_id, "type": 3, "token": self.token}
        webhook = _FollowupWebhook.from_state(data=data, state=self._state)
        webhook._i18n_locale = self.locale
        self._cs_followup = webhook
        return webhook


def apply_patches() -> None:
    """
    Monkey-patch discord.py's send/edit methods so that translation keys
    in ``content``, embed fields, and button labels are resolved automatically.

    Called automatically by :class:`I18nBot`. You can also call it manually.
    """
    discord.InteractionResponse.send_message = _patched_send_message  # type: ignore[method-assign]
    discord.InteractionResponse.edit_message = _patched_edit_message  # type: ignore[method-assign]
    discord.Interaction.edit_original_response = _patched_edit_original_response  # type: ignore[method-assign]
    discord.Interaction.followup = property(_patched_followup)  # type: ignore[assignment]
