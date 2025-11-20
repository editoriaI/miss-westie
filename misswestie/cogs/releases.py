"""Release management."""
from typing import Optional, List

import discord
from discord import app_commands
from discord.ext import commands

from misswestie import config
from misswestie.utils import db
from misswestie.utils.file_utils import FileValidationError, save_upload


class Releases(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot


class ReleasePagination(discord.ui.View):
    def __init__(self, pages: List[discord.Embed]):
        super().__init__(timeout=120)
        self.pages = pages
        self.index = 0

    async def update_message(self, interaction: discord.Interaction) -> None:
        await interaction.response.edit_message(embed=self.pages[self.index], view=self)

    @discord.ui.button(label="Prev", style=discord.ButtonStyle.secondary)
    async def prev_page(self, interaction: discord.Interaction, button: discord.ui.Button):  # type: ignore
        self.index = (self.index - 1) % len(self.pages)
        await self.update_message(interaction)

    @discord.ui.button(label="Next", style=discord.ButtonStyle.primary)
    async def next_page(self, interaction: discord.Interaction, button: discord.ui.Button):  # type: ignore
        self.index = (self.index + 1) % len(self.pages)
        await self.update_message(interaction)

    @app_commands.command(name="release", description="Create a new release")
    @app_commands.describe(title="Release title", description="Story time", cover="Cover art", audio="Audio file")
    async def release_create(
        self,
        interaction: discord.Interaction,
        title: str,
        description: str,
        cover: Optional[discord.Attachment] = None,
        audio: Optional[discord.Attachment] = None,
    ) -> None:
        await interaction.response.defer(ephemeral=True, thinking=True)
        cover_meta = None
        audio_meta = None
        try:
            if cover:
                cover_meta = await save_upload(cover, "releases")
            if audio:
                audio_meta = await save_upload(audio, "releases")
        except FileValidationError as exc:
            await interaction.followup.send(f"No babe, file check failed: {exc}", ephemeral=True)
            return

        release_id = await db.add_release(
            title=title,
            description=description,
            cover_path=cover_meta["path"] if cover_meta else None,
            audio_path=audio_meta["path"] if audio_meta else None,
            cover_size=cover_meta["size"] if cover_meta else None,
            audio_size=audio_meta["size"] if audio_meta else None,
            created_by=interaction.user.id,
            created_by_name=str(interaction.user),
            category="release",
        )

        embed = discord.Embed(title=f"{config.EMOJI_HEART} Release #{release_id}", description=description, color=config.EMBED_COLOR)
        embed.add_field(name="Title", value=title, inline=False)
        if cover_meta:
            embed.set_image(url=f"attachment://{cover_meta['filename']}")
        if audio_meta:
            embed.add_field(name="Audio", value=audio_meta["filename"], inline=False)
        embed.add_field(name="Creator", value=interaction.user.mention, inline=True)
        embed.set_footer(text=config.EMBED_FOOTER)

        files = []
        if cover:
            files.append(await cover.to_file())
        if audio:
            files.append(await audio.to_file())
        await interaction.followup.send(embed=embed, files=files)

    @app_commands.command(name="release_list", description="List releases")
    async def release_list(self, interaction: discord.Interaction) -> None:
        releases = await db.list_releases(category="release")
        if not releases:
            await interaction.response.send_message("Crickets... drop something first.", ephemeral=True)
            return
        chunks = [releases[i : i + config.PAGE_SIZE] for i in range(0, len(releases), config.PAGE_SIZE)]
        embeds: List[discord.Embed] = []
        for idx, chunk in enumerate(chunks, start=1):
            embed = discord.Embed(title=f"Releases — Page {idx}", color=config.EMBED_COLOR)
            for item in chunk:
                lines = [item["description"]]
                if item.get("audio_path"):
                    lines.append(f"Audio: {item['audio_path']}")
                embed.add_field(
                    name=f"#{item['id']} — {item['title']}",
                    value="\n".join(lines),
                    inline=False,
                )
            embed.set_footer(text=config.EMBED_FOOTER)
            embeds.append(embed)
        if len(embeds) == 1:
            await interaction.response.send_message(embed=embeds[0])
        else:
            view = ReleasePagination(embeds)
            await interaction.response.send_message(embed=embeds[0], view=view)

    @app_commands.command(name="release_archive", description="Archive a release")
    @app_commands.describe(release_id="ID to archive")
    async def release_archive(self, interaction: discord.Interaction, release_id: int) -> None:
        success = await db.archive_release(release_id)
        if success:
            await interaction.response.send_message(f"Release #{release_id} put in the vault.")
        else:
            await interaction.response.send_message("Couldn't find that release, doll.", ephemeral=True)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Releases(bot))
