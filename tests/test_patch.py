import inspect
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import discord
from discord.ext import commands

ORIGINALS = {
    "send_message": discord.InteractionResponse.send_message,
    "edit_message": discord.InteractionResponse.edit_message,
    "edit_original_response": discord.Interaction.edit_original_response,
    "send": discord.Webhook.send,
}
calls = []


def fake(name):
    """Record calls instead of sending them, but only accept valid arguments."""
    signature = inspect.signature(ORIGINALS[name])

    async def method(self, *args, **kwargs):
        bound = signature.bind(self, *args, **kwargs)
        calls.append({k: v for k, v in bound.arguments.items() if k != "self"})
        return "result"

    method.__signature__ = signature
    return method


# The originals are wrapped on import, so they have to be replaced before
with (
    patch.object(discord.InteractionResponse, "send_message", fake("send_message")),
    patch.object(discord.InteractionResponse, "edit_message", fake("edit_message")),
    patch.object(discord.Interaction, "edit_original_response", fake("edit_original_response")),
    patch.object(discord.Webhook, "send", fake("send")),
):
    from discord_i18n import I18n, apply_patches
    from discord_i18n.mixin import I18nBotMixin


def make_interaction(locale):
    interaction = discord.Interaction.__new__(discord.Interaction)
    interaction.locale = locale
    interaction.application_id = 1
    interaction.token = "token"
    http = SimpleNamespace(_HTTPClient__session=None, proxy=None, proxy_auth=None, token=None)
    interaction._state = SimpleNamespace(http=http)
    interaction._cs_response = discord.InteractionResponse(interaction)
    return interaction


class PatchTest(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name)
        (path / "en.yaml").write_text('a:\n  hi: "Hello {user}"\n  plain: Text\n')
        (path / "de.yaml").write_text('a:\n  hi: "Hallo {user}"\n  plain: Inhalt\n')
        self.lang_dir = path
        I18n(path)
        apply_patches()
        calls.clear()
        self.de = make_interaction(discord.Locale.german)
        self.en = make_interaction(discord.Locale.american_english)

    async def test_all_methods_translate_with_variables(self):
        for method in (
            self.de.response.send_message,
            self.de.response.edit_message,
            self.de.edit_original_response,
            self.de.followup.send,
        ):
            self.assertEqual(await method(content="a.hi", user="X"), "result")
            self.assertEqual(calls.pop(), {"content": "Hallo X"})

    async def test_unknown_placeholder_is_kept(self):
        await self.de.response.send_message("{a.plain} {foo}")  # positional content
        self.assertEqual(calls.pop()["content"], "Inhalt {foo}")

    async def test_discord_arguments_are_kept(self):
        await self.de.response.send_message("a.plain", ephemeral=True)
        self.assertEqual(calls.pop(), {"content": "Inhalt", "ephemeral": True})
        await self.de.response.edit_message(content=None, embed=None, view=None)
        self.assertEqual(calls.pop(), {"content": None, "embed": None, "view": None})

    async def test_embed_can_be_reused(self):
        embed = discord.Embed(title="a.plain", description="a.hi")
        embed.add_field(name="a.plain", value="a.hi")
        embed.set_footer(text="a.plain")
        embed.set_author(name="a.plain")
        for interaction, plain, hi in (
            (self.de, "Inhalt", "Hallo X"),
            (self.en, "Text", "Hello X"),
        ):
            await interaction.response.send_message(embed=embed, user="X")
            await interaction.followup.send(embeds=[embed], user="X")
            for sent in (calls.pop()["embeds"][0], calls.pop()["embed"]):
                self.assertEqual((sent.title, sent.description), (plain, hi))
                self.assertEqual((sent.fields[0].name, sent.fields[0].value), (plain, hi))
                self.assertEqual((sent.footer.text, sent.author.name), (plain, plain))

    async def test_view(self):
        view = discord.ui.View()
        view.add_item(discord.ui.Button(label="a.hi"))
        view.add_item(discord.ui.Select(placeholder="a.plain"))
        await self.de.response.send_message(view=view, user="X")
        self.assertEqual(view.children[0].label, "Hallo X")
        self.assertEqual(view.children[1].placeholder, "Inhalt")

    async def test_only_followup_webhook_is_patched(self):
        self.assertIsInstance(self.de.followup, discord.Webhook)
        self.assertIs(self.de.followup, self.de.followup)
        self.assertIs(discord.Webhook.send, ORIGINALS["send"])

    async def test_mixin_sets_translator(self):
        class Bot(I18nBotMixin, commands.Bot):
            i18n_lang_dir = self.lang_dir

        bot = Bot(command_prefix="!", intents=discord.Intents.none())
        await bot.setup_i18n(sync=False)
        self.assertIsNotNone(bot.tree.translator)


if __name__ == "__main__":
    unittest.main()
