"""Producer uploads."""
import discord
from discord import app_commands
from discord.ext import commands

from misswestie import config
from misswestie.utils import db
from misswestie.utils.checks import is_producer
from misswestie.utils.file_utils import FileValidationError, save_upload


class Producers(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="producer", description="Upload a production drop")
    @app_commands.describe(title="Name of your beat", description="Spill the tea", attachment="Audio file")
    @is_producer()
    async def producer_upload(self, interaction: discord.Interaction, title: str, description: str, attachment: discord.Attachment) -> None:
        await interaction.response.defer(ephemeral=True, thinking=True)
        try:
            meta = await save_upload(attachment, "producers")
        except FileValidationError as exc:
            await interaction.followup.send(f"Nope. {exc}", ephemeral=True)
            return

        upload_id = await db.add_producer_upload(
            title=title,
            description=description,
            filename=meta["filename"],
            path=meta["path"],
            size=meta["size"],
            uploader_id=interaction.user.id,
            uploader_name=str(interaction.user),
        )

        embed = discord.Embed(
            title=f"{config.EMOJI_STAR} Producer Upload #{upload_id}",
            description=description,
            color=config.EMBED_COLOR,
        )
        embed.add_field(name="Title", value=title, inline=False)
        embed.add_field(name="File", value=meta["filename"], inline=True)
        embed.add_field(name="Size", value=f"{meta['size'] / 1024:.1f} KB", inline=True)
        embed.add_field(name="Uploader", value=interaction.user.mention, inline=False)
        embed.set_footer(text=config.EMBED_FOOTER)
        file = await attachment.to_file()
        await interaction.followup.send(embed=embed, file=file)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Producers(bot))
