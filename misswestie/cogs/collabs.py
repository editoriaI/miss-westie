"""Collaboration workflow."""
from typing import Optional

import discord
from discord import app_commands
from discord.ext import commands

from misswestie import config
from misswestie.utils import db
from misswestie.utils.file_utils import FileValidationError, save_upload


class Collabs(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="collab", description="Request a collab")
    @app_commands.describe(details="What do you need?", attachment="Optional inspo")
    async def collab_request(self, interaction: discord.Interaction, details: str, attachment: Optional[discord.Attachment] = None) -> None:
        await interaction.response.defer(ephemeral=True, thinking=True)
        meta = None
        if attachment:
            try:
                meta = await save_upload(attachment, "collabs")
            except FileValidationError as exc:
                await interaction.followup.send(f"File drama: {exc}", ephemeral=True)
                return
        collab_id = await db.add_collab(
            requester_id=interaction.user.id,
            requester_name=str(interaction.user),
            details=details,
            attachment_path=meta["path"] if meta else None,
            size=meta["size"] if meta else None,
            status="pending",
        )
        embed = discord.Embed(title=f"Collab Request #{collab_id}", description=details, color=config.EMBED_COLOR)
        embed.add_field(name="Requester", value=interaction.user.mention, inline=False)
        if meta:
            embed.add_field(name="Attachment", value=meta["filename"], inline=False)
        embed.set_footer(text=config.EMBED_FOOTER)
        await interaction.followup.send(embed=embed)

    @app_commands.command(name="collab_accept", description="Accept a collab")
    @app_commands.describe(collab_id="Which one, queen?")
    async def collab_accept(self, interaction: discord.Interaction, collab_id: int) -> None:
        updated = await db.update_collab_status(collab_id, "accepted")
        if updated:
            await interaction.response.send_message(f"Collab #{collab_id} locked in. Werk! {config.EMOJI_KISS}")
        else:
            await interaction.response.send_message("That collab doesn't exist, babe.", ephemeral=True)

    @app_commands.command(name="collab_decline", description="Decline a collab")
    @app_commands.describe(collab_id="ID to decline")
    async def collab_decline(self, interaction: discord.Interaction, collab_id: int) -> None:
        updated = await db.update_collab_status(collab_id, "declined")
        if updated:
            await interaction.response.send_message(f"Collab #{collab_id} got ghosted.")
        else:
            await interaction.response.send_message("Can't decline what isn't there.", ephemeral=True)

    @app_commands.command(name="collab_list", description="List collabs")
    async def collab_list(self, interaction: discord.Interaction) -> None:
        collabs = await db.list_collabs()
        if not collabs:
            await interaction.response.send_message("No collabs in the queue. Wake up the creatives!", ephemeral=True)
            return
        embed = discord.Embed(title="Collab Board", color=config.EMBED_COLOR)
        for item in collabs:
            embed.add_field(
                name=f"#{item['id']} — {item['status']}",
                value=f"{item['details']}\nBy: <@{item['requester_id']}>",
                inline=False,
            )
        embed.set_footer(text=config.EMBED_FOOTER)
        await interaction.response.send_message(embed=embed)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Collabs(bot))
