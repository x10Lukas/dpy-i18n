from __future__ import annotations

from typing import Any

import discord
from discord.ext import commands

from .i18n import I18n
from .patch import apply_patches
from .translator import I18nTranslator


def t(
    obj: discord.Interaction | discord.Locale | str,
    key: str,
    **variables: Any,
) -> str:
    """
    Translate *key* for the locale of *obj*.

    Use this when you need a translated string outside of a send call,
    or when ``ctx`` / ``interaction`` is not in scope.

    Examples::

        text = t(interaction, "embed.test.title")
        text = t(interaction, "embed.test.description", user=interaction.user.mention)
    """
    if isinstance(obj, discord.Interaction):
        locale = str(obj.locale)
    elif isinstance(obj, discord.Locale):
        locale = str(obj)
    else:
        locale = str(obj)
    return I18n.get_instance().translate_string(locale, key, **variables)


class I18nBot(commands.Bot):
    """
    A ``commands.Bot`` subclass that sets up i18n automatically.

    - Loads translations from ``lang/``
    - Applies monkey-patches so keys in ``send_message`` / ``embed`` / ``view``
      are translated automatically
    - Registers the slash-command translator

    Usage::

        bot = I18nBot(command_prefix="!", intents=discord.Intents.default())
        bot.run("TOKEN")
    """

    def __init__(
        self,
        *args: Any,
        lang_dir: str = "lang",
        fallback: str = "en",
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.i18n = I18n(lang_dir=lang_dir, fallback=fallback)
        apply_patches()

    async def setup_hook(self) -> None:
        await self.tree.set_translator(I18nTranslator())
        await super().setup_hook()


class I18nCog(commands.Cog):
    """
    Optional Cog base class that gives you ``self.t()`` as a shortcut.

    Usage::

        class MyCog(I18nCog):
            @app_commands.command()
            async def cmd(self, interaction):
                text = self.t(interaction, "some.key")
    """

    def t(
        self,
        obj: discord.Interaction | discord.Locale | str,
        key: str,
        **variables: Any,
    ) -> str:
        return t(obj, key, **variables)
