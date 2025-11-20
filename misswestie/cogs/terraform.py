"""Server layout terraform commands."""
import json
from pathlib import Path
from typing import Dict, List

import discord
from discord import app_commands
from discord.ext import commands

from misswestie import config
from misswestie.utils.checks import CheckError, is_da_chef, tier_permissions
from misswestie.utils.logging_utils import setup_logging

logger = setup_logging()


class TerraformView(discord.ui.View):
    def __init__(self, bot: commands.Bot, layout: Dict[str, List[Dict[str, str]]]):
        super().__init__(timeout=60)
        self.bot = bot
        self.layout = layout
        self.value: bool | None = None

    async def terraform(self, interaction: discord.Interaction) -> None:
        guild = interaction.guild
        if not guild:
            await interaction.response.send_message("Girl, I can't rebuild a server I'm not in.", ephemeral=True)
            return

        role_specs = [
            ("Da Chef", discord.Color.red()),
            ("Producer", discord.Color.blue()),
            ("Resident", discord.Color.purple()),
            ("VIP", discord.Color.gold()),
        ]
        for name, color in role_specs:
            existing = discord.utils.get(guild.roles, name=name)
            if not existing:
                await guild.create_role(name=name, color=color)

        for channel in list(guild.channels):
            try:
                await channel.delete(reason="Terraforming by Miss Westie")
            except discord.Forbidden:
                logger.warning("Missing permissions to delete %s", channel)

        created_channels = {}
        for category_name, channels in self.layout.items():
            category = await guild.create_category(category_name)
            for channel_info in channels:
                overwrite = {guild.default_role: tier_permissions(channel_info["tier"])}
                channel = await guild.create_text_channel(channel_info["name"], category=category, overwrites=overwrite)
                created_channels[channel_info["name"]] = channel

        welcome_channel = created_channels.get("welcome")
        if welcome_channel:
            embed = discord.Embed(
                title="Welcome to Miss Westie's crib",
                description="Play nice, sparkle harder. Read the vibe, babes.",
                color=config.EMBED_COLOR,
            )
            embed.set_footer(text=config.EMBED_FOOTER)
            message = await welcome_channel.send(embed=embed)
            try:
                await message.pin()
            except discord.Forbidden:
                logger.warning("Couldn't pin welcome message")

        await interaction.followup.send("New palace constructed. Don't scuff the floors.")

    @discord.ui.button(label="Confirm", style=discord.ButtonStyle.danger, emoji="💣")
    async def confirm(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True, thinking=True)
        await self.terraform(interaction)
        self.value = True
        self.stop()

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.secondary, emoji="🙅")
    async def cancel(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("Crisis averted. Layout untouched.", ephemeral=True)
        self.value = False
        self.stop()


class Terraform(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.layout_path = Path(config.DATA_DIR / "server_layout.json")

    def load_layout(self) -> Dict[str, List[Dict[str, str]]]:
        with open(self.layout_path, "r", encoding="utf-8") as handle:
            return json.load(handle)

    @app_commands.command(name="terraform", description="Nuke + rebuild channels Westie style")
    @is_da_chef()
    async def terraform_command(self, interaction: discord.Interaction) -> None:
        layout = self.load_layout()
        description_lines = []
        for category, channels in layout.items():
            description_lines.append(f"**{category}**")
            for info in channels:
                description_lines.append(f"• {info['name']} [Tier {info['tier']}]")
        embed = discord.Embed(
            title="Server Glow-Up Preview",
            description="\n".join(description_lines),
            color=config.EMBED_COLOR,
        )
        embed.set_footer(text="Click confirm and let mama Westie redecorate.")
        view = TerraformView(self.bot, layout)
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Terraform(bot))
