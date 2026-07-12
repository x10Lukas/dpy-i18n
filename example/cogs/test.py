import discord
from discord import app_commands
from discord_i18n import I18nCog, t


class Test(I18nCog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(
        name=app_commands.locale_str("test"),
        description=app_commands.locale_str("test_description"),
    )
    async def test(self, interaction: discord.Interaction):

        # ── 1. Plain key as content — translated automatically ──────────
        await interaction.response.send_message("embed.test.title")

        # ── 2. Key embedded in a string ─────────────────────────────────
        # await interaction.response.send_message("🎉 {embed.test.title}")

        # ── 3. Key inside an Embed — translated automatically ────────────
        embed = discord.Embed(
            title="embed.test.title",
            description="embed.test.description",
        )
        embed.set_footer(text="embed.test.footer")
        # await interaction.response.send_message(embed=embed)

        # ── 4. Key inside a Button — translated automatically ────────────
        view = discord.ui.View()
        view.add_item(discord.ui.Button(label="embed.test.title"))
        # await interaction.response.send_message(view=view)

        # ── 5. Manual via self.t() ───────────────────────────────────────
        text = self.t(interaction, "embed.test.title")
        # await interaction.response.send_message(text)

        # ── 6. Manual via module-level t() — useful outside a cog ────────
        text = t(interaction, "embed.test.description")
        # await interaction.response.send_message(text)


async def setup(bot):
    await bot.add_cog(Test(bot))
