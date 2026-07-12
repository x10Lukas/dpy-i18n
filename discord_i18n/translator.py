from __future__ import annotations

from discord import app_commands

from .i18n import I18n


class I18nTranslator(app_commands.Translator):
    async def translate(
        self,
        string: app_commands.locale_str,
        locale: app_commands.Locale,
        context: app_commands.TranslationContext,
    ) -> str | None:
        try:
            return I18n.get_instance().get_command(str(locale), string.message)
        except KeyError:
            return None
