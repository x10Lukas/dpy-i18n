import discord
from discord_i18n import I18nBot

# I18nBot handles everything:
# - loads lang/ automatically
# - patches send_message / edit_message so keys are auto-translated
# - registers the slash-command translator
bot = I18nBot(command_prefix="!", intents=discord.Intents.default())

async def setup_hook():
    await bot.load_extension("cogs.test")
    await bot.tree.sync()

bot.setup_hook = setup_hook

if __name__ == "__main__":
    bot.run("YOUR_TOKEN_HERE")
