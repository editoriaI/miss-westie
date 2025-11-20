"""Feedback submissions."""
from typing import Optional

import discord
from discord import app_commands
from discord.ext import commands

from misswestie import config
from misswestie.utils import db
from misswestie.utils.file_utils import FileValidationError, save_upload


class Feedback(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot


class FeedbackModal(discord.ui.Modal, title="Spill your tea"):
    def __init__(self, bot: commands.Bot):
        super().__init__()
        self.bot = bot
        self.text = discord.ui.TextInput(label="Feedback", style=discord.TextStyle.paragraph, max_length=500)
        self.rating = discord.ui.TextInput(label="Rating 1-5", required=False, max_length=1)
        self.add_item(self.text)
        self.add_item(self.rating)

    async def on_submit(self, interaction: discord.Interaction) -> None:  # type: ignore
        rating_val = int(self.rating.value) if self.rating.value else None
        if rating_val is not None and (rating_val < 1 or rating_val > 5):
            await interaction.response.send_message("Rating must be 1-5, gorgeous.", ephemeral=True)
            return
        feedback_id = await db.add_feedback(
            user_id=interaction.user.id,
            user_name=str(interaction.user),
            content=self.text.value,
            attachment_path=None,
            size=None,
            rating=rating_val,
        )
        stars = config.EMOJI_STAR * rating_val if rating_val else "No rating"
        embed = discord.Embed(title=f"Feedback #{feedback_id}", description=self.text.value, color=config.EMBED_COLOR)
        embed.add_field(name="Rating", value=stars, inline=True)
        embed.set_footer(text=config.EMBED_FOOTER)
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @app_commands.command(name="feedback", description="Drop your thoughts")
    @app_commands.describe(text="Spill your mind", rating="1-5 stars", attachment="Optional media")
    async def feedback_submit(
        self,
        interaction: discord.Interaction,
        text: str,
        rating: Optional[int] = None,
        attachment: Optional[discord.Attachment] = None,
    ) -> None:
        await interaction.response.defer(ephemeral=True, thinking=True)
        if rating is not None and (rating < 1 or rating > 5):
            await interaction.followup.send("Star rating must be between 1 and 5, diva.", ephemeral=True)
            return
        meta = None
        if attachment:
            try:
                meta = await save_upload(attachment, "feedback")
            except FileValidationError as exc:
                await interaction.followup.send(f"Media flop: {exc}", ephemeral=True)
                return
        feedback_id = await db.add_feedback(
            user_id=interaction.user.id,
            user_name=str(interaction.user),
            content=text,
            attachment_path=meta["path"] if meta else None,
            size=meta["size"] if meta else None,
            rating=rating,
        )
        stars = config.EMOJI_STAR * rating if rating else "No rating"
        embed = discord.Embed(title=f"Feedback #{feedback_id}", description=text, color=config.EMBED_COLOR)
        embed.add_field(name="User", value=interaction.user.mention, inline=False)
        embed.add_field(name="Rating", value=stars, inline=True)
        if meta:
            embed.add_field(name="Attachment", value=meta["filename"], inline=False)
        embed.set_footer(text=config.EMBED_FOOTER)
        await interaction.followup.send(embed=embed)

    @app_commands.command(name="feedback_view", description="See latest feedback")
    async def feedback_view(self, interaction: discord.Interaction) -> None:
        entries = await db.list_feedback(limit=10)
        if not entries:
            await interaction.response.send_message("No feedback yet. Silence is loud.", ephemeral=True)
            return
        embed = discord.Embed(title="Feedback Wall", color=config.EMBED_COLOR)
        for item in entries:
            rating_display = config.EMOJI_STAR * item["rating"] if item["rating"] else "Unrated"
            embed.add_field(
                name=f"#{item['id']} — {rating_display}",
                value=f"{item['content']}\nBy: <@{item['user_id']}>",
                inline=False,
            )
        embed.set_footer(text=config.EMBED_FOOTER)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="feedback_form", description="Open a feedback modal")
    async def feedback_form(self, interaction: discord.Interaction) -> None:
        await interaction.response.send_modal(FeedbackModal(self.bot))


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Feedback(bot))
