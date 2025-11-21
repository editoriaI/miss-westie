"""Miss Westie bot core."""
import discord
from discord.ext import commands

from misswestie import config
from misswestie.utils.logging_utils import setup_logging

logger = setup_logging()


class MissWestieBot(commands.Bot):
    """Y2K diva Discord bot with slash commands."""

    def __init__(self) -> None:
        intents = discord.Intents.all()
        super().__init__(command_prefix=commands.when_mentioned_or("!"), intents=intents, application_id=None)
        self.remove_command("help")

    async def setup_hook(self) -> None:
        logger.info("Synchronizing slash commands with the glam squad...")
        await self.tree.sync()

    def create_embed(self, title: str, description: str, *, color: int = config.EMBED_COLOR) -> discord.Embed:
        embed = discord.Embed(title=f"{config.EMOJI_HEART} {title}", description=description, color=color)
        embed.set_footer(text=config.EMBED_FOOTER)
        return embed

    async def on_ready(self) -> None:
        logger.info("mwuah 💋 Miss Westie clocked in, babes.")
        print("mwuah 💋 Miss Westie clocked in, babes.")

    async def on_app_command_error(self, interaction: discord.Interaction, error: discord.app_commands.AppCommandError) -> None:
        message = "Hold up, that flopped. Try again sweeter?"
        if isinstance(error, discord.app_commands.CheckFailure):
            message = "Access denied, bestie. Wrong glam pass ✋"
        elif isinstance(error, discord.app_commands.CommandOnCooldown):
            message = f"Chill, babe. Cooldown: {error.retry_after:.1f}s"
        logger.error("Command error: %s", error)
        if interaction.response.is_done():
            await interaction.followup.send(message, ephemeral=True)
        else:
            await interaction.response.send_message(message, ephemeral=True)
