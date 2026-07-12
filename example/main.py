import discord
from discord.ext import commands
from dotenv import load_dotenv
import os
from pathlib import Path
from discord_i18n import I18n, I18nTranslator, apply_patches

class Bot(commands.Bot):
    def __init__(self):
        load_dotenv()
        super().__init__(
            command_prefix="!",
            intents=discord.Intents.all(),
        )

        self.i18n = I18n(lang_dir=Path(__file__).parent / "lang", fallback="en")
        apply_patches()

    async def setup_hook(self):
        await self.tree.set_translator(I18nTranslator())
        await self._load_cogs()

    async def _load_cogs(self):
        cogs_dir = Path(__file__).parent / "cogs"
        if not cogs_dir.exists():
            return
        for file in sorted(cogs_dir.glob("*.py")):
            if not file.name.startswith("_"):
                cog = f"cogs.{file.stem}"
                await self.load_extension(cog)

    async def on_ready(self):
        print(f"\n{self.user} ist ready!")

if __name__ == "__main__":
    Bot().run(os.getenv("TOKEN"))
