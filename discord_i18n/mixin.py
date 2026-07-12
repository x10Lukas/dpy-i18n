from __future__ import annotations

from pathlib import Path

from .i18n import I18n
from .translator import I18nTranslator


class I18nBotMixin:
    """
    Mixin for ``discord.ext.commands.Bot`` (or ``AutoShardedBot``) that
    wires up :class:`I18n` and :class:`I18nTranslator` automatically.

    Typical usage::

        from discord.ext import commands
        from discord_i18n import I18nBotMixin

        class MyBot(I18nBotMixin, commands.Bot):
            async def setup_hook(self):
                await self.setup_i18n()   # registers translator + syncs tree
                await self.load_extension("cogs.test")

    You can access translations anywhere via ``self.i18n.get(locale, key)``.
    """

    # Override in your subclass if needed
    i18n_lang_dir: str | Path = "lang"
    i18n_fallback: str = "en"

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.i18n: I18n = I18n(
            lang_dir=self.i18n_lang_dir,
            fallback=self.i18n_fallback,
        )

    async def setup_i18n(self, *, sync: bool = True) -> None:
        """
        Register the translator and optionally sync the command tree.

        Call this inside ``setup_hook`` (preferred) or ``on_ready``.

        :param sync: Whether to call ``tree.sync()`` afterwards.
        """
        await self.tree.set_translator(I18nTranslator(self.i18n))  # type: ignore[attr-defined]
        if sync:
            await self.tree.sync()  # type: ignore[attr-defined]
