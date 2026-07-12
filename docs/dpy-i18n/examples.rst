Examples
========

Complete, runnable examples for dpy-i18n.

.. toctree::
   :maxdepth: 1

   main_example
   localization

.. code-block:: python

    import discord
    from dotenv import load_dotenv
    import os
    from pathlib import Path
    from discord_i18n import I18nBot

    class Bot(I18nBot):
        def __init__(self):
            load_dotenv()
            super().__init__(
                command_prefix="!",
                intents=discord.Intents.all(),
                lang_dir=Path(__file__).parent / "lang",
                fallback="en",
            )

        async def setup_hook(self):
            await super().setup_hook()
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