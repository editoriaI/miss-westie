"""Music drops and management."""
from typing import Optional

import discord
from discord import app_commands
from discord.ext import commands

from misswestie import config
from misswestie.utils import db
from misswestie.utils.file_utils import FileValidationError, save_upload


class Music(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="drops_post", description="Post a new drop")
    @app_commands.describe(title="Title", description="Deets", cover="Optional cover")
    async def drops_post(self, interaction: discord.Interaction, title: str, description: str, cover: Optional[discord.Attachment] = None) -> None:
        await interaction.response.defer(ephemeral=True, thinking=True)
        cover_meta = None
        if cover:
            try:
                cover_meta = await save_upload(cover, "releases")
            except FileValidationError as exc:
                await interaction.followup.send(f"Cover flop: {exc}", ephemeral=True)
                return
        drop_id = await db.add_release(
            title=title,
            description=description,
            cover_path=cover_meta["path"] if cover_meta else None,
            audio_path=None,
            cover_size=cover_meta["size"] if cover_meta else None,
            audio_size=None,
            created_by=interaction.user.id,
            created_by_name=str(interaction.user),
            category="drop",
        )
        embed = discord.Embed(title=f"Drop #{drop_id}: {title}", description=description, color=config.EMBED_COLOR)
        if cover_meta:
            embed.set_image(url=f"attachment://{cover_meta['filename']}")
        embed.set_footer(text=config.EMBED_FOOTER)
        files = [await cover.to_file()] if cover else None
        await interaction.followup.send(embed=embed, files=files)

    @app_commands.command(name="drops_edit", description="Edit a drop description")
    async def drops_edit(self, interaction: discord.Interaction, drop_id: int, description: str) -> None:
        updated = await db.update_release(drop_id, description=description)
        if updated:
            await interaction.response.send_message(f"Drop #{drop_id} got a facelift.")
        else:
            await interaction.response.send_message("Couldn't find that drop, boo.", ephemeral=True)

    @app_commands.command(name="drops_remove", description="Remove a drop")
    async def drops_remove(self, interaction: discord.Interaction, drop_id: int) -> None:
        deleted = await db.delete_release(drop_id)
        if deleted:
            await interaction.response.send_message(f"Drop #{drop_id} removed. On to the next!")
        else:
            await interaction.response.send_message("No drop with that ID, darling.", ephemeral=True)

    @commands.Cog.listener()
    async def on_reaction_add(self, reaction: discord.Reaction, user: discord.User) -> None:
        if user.bot:
            return
        if str(reaction.emoji) == config.EMOJI_STAR and reaction.message.author == self.bot.user:
            try:
                await reaction.message.channel.send(f"{user.mention} just starred this drop. Shine bright, babe!", reference=reaction.message)
            except discord.Forbidden:
                pass


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Music(bot))
