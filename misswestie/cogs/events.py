"""Events with image uploads."""
from typing import Optional

import discord
from discord import app_commands
from discord.ext import commands

from misswestie import config
from misswestie.utils import db
from misswestie.utils.file_utils import FileValidationError, save_upload


class Events(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="event", description="Create an event")
    @app_commands.describe(title="Event title", datetime="When is it?", image="Flyer image")
    async def event_create(self, interaction: discord.Interaction, title: str, datetime: str, image: Optional[discord.Attachment] = None) -> None:
        await interaction.response.defer(ephemeral=True, thinking=True)
        meta = None
        if image:
            try:
                meta = await save_upload(image, "events")
            except FileValidationError as exc:
                await interaction.followup.send(f"Image flop: {exc}", ephemeral=True)
                return
        event_id = await db.add_event(
            title=title,
            datetime=datetime,
            image_path=meta["path"] if meta else None,
            size=meta["size"] if meta else None,
            created_by=interaction.user.id,
            created_by_name=str(interaction.user),
        )
        embed = discord.Embed(title=f"Event #{event_id}: {title}", description=datetime, color=config.EMBED_COLOR)
        if meta:
            embed.set_image(url=f"attachment://{meta['filename']}")
        embed.set_footer(text=config.EMBED_FOOTER)
        files = [await image.to_file()] if image else None
        await interaction.followup.send(embed=embed, files=files)

    @app_commands.command(name="event_announce", description="Announce upcoming events")
    async def event_announce(self, interaction: discord.Interaction) -> None:
        events = await db.list_events()
        if not events:
            await interaction.response.send_message("No events yet, stay tuned.", ephemeral=True)
            return
        embed = discord.Embed(title="Upcoming Events", color=config.EMBED_COLOR)
        for event in events:
            embed.add_field(name=f"#{event['id']} — {event['title']}", value=event["datetime"], inline=False)
        embed.set_footer(text=config.EMBED_FOOTER)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="event_delete", description="Delete an event")
    async def event_delete(self, interaction: discord.Interaction, event_id: int) -> None:
        deleted = await db.delete_event(event_id)
        if deleted:
            await interaction.response.send_message(f"Event #{event_id} poofed.")
        else:
            await interaction.response.send_message("Couldn't find that event, hun.", ephemeral=True)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Events(bot))
