Localization
============

Localizing your bot's message content and slash command names/descriptions.

Localize Commands
---------------------------------

To translate command names and descriptions, use ``app_commands.locale_str()`` in your command decorator and provide translations in ``lang/commands/<locale>.yaml``.

**lang/commands/en.yaml:**

.. code-block:: yaml

    greet: "greet"
    greet_description: "Greets you with a friendly message."

**lang/commands/de.yaml:**

.. code-block:: yaml

    greet: "grüßen"
    greet_description: "Grüßt dich mit einer freundlichen Nachricht."

**main.py:**

.. code-block:: python

    import discord
    from discord import app_commands
    from discord_i18n import I18nCog

    class ExampleCog(I18nCog):
        @app_commands.command(
            name=app_commands.locale_str("greet"),
            description=app_commands.locale_str("greet_description"),
        )
        async def greet(self, interaction: discord.Interaction):
            await interaction.response.send_message("greeting.message")

    async def setup(bot):
        await bot.add_cog(ExampleCog(bot))

Translation Strings
---------------------------------

To translate message content, embed titles, button labels, and more, store translations in ``lang/<locale>.yaml`` and use keys in your code.

**lang/en.yaml:**

.. code-block:: yaml

    greeting:
      message: "Hello, {user}! Welcome to the bot."
      footer: "Have fun!"

**lang/de.yaml:**

.. code-block:: yaml

    greeting:
      message: "Hallo, {user}! Willkommen im Bot."
      footer: "Viel Spaß!"

**Usage Example (example_cog.py):**

.. code-block:: python

    import discord
    from discord import app_commands
    from discord_i18n import I18nCog, t

    class GreetingCog(I18nCog):
        @app_commands.command(
            name=app_commands.locale_str("hello"),
            description=app_commands.locale_str("hello_description"),
        )
        async def hello(self, interaction: discord.Interaction):
            # Translation 1: plain key with variable
            await interaction.response.send_message(
                "greeting.message",
                user=interaction.user.mention
            )

            # Translation 2: embed with translated fields
            embed = discord.Embed(
                title="greeting.message",
                description="greeting.footer",
            )
            await interaction.followup.send(embed=embed)

            # Translation 3: manual via t()
            custom_text = t(interaction, "greeting.message", user="Bot User")
            await interaction.followup.send(custom_text)

    async def setup(bot):
        await bot.add_cog(GreetingCog(bot))

**Result:**

When a German user runs ``/hello``, they see:
- Command name: ``hallo`` (from ``commands/de.yaml``)
- Command description: ``Grüßt dich...`` (from ``commands/de.yaml``)
- Message: ``Hallo, @user! Willkommen im Bot.`` (from ``de.yaml``)

When an English user runs ``/hello``, they see:
- Command name: ``hello`` (from ``commands/en.yaml``)
- Command description: ``Greets you...`` (from ``commands/en.yaml``)
- Message: ``Hello, @user! Welcome to the bot.`` (from ``en.yaml``)
