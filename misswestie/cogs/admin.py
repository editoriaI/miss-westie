"""Admin utilities."""
import discord
from discord import app_commands
from discord.ext import commands

from misswestie.utils.checks import is_da_chef


class Admin(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="admin_purge", description="Purge messages")
    @app_commands.describe(amount="How many to yeet")
    @is_da_chef()
    async def admin_purge(self, interaction: discord.Interaction, amount: int) -> None:
        if not interaction.channel or not isinstance(interaction.channel, discord.TextChannel):
            await interaction.response.send_message("Can't purge here, sweetie.", ephemeral=True)
            return
        await interaction.response.defer(ephemeral=True, thinking=True)
        deleted = await interaction.channel.purge(limit=amount)
        await interaction.followup.send(f"Deleted {len(deleted)} messages. Floors are shiny again.")

    @app_commands.command(name="admin_roles", description="List server roles")
    @is_da_chef()
    async def admin_roles(self, interaction: discord.Interaction) -> None:
        if not interaction.guild:
            await interaction.response.send_message("Not in a guild, babe.", ephemeral=True)
            return
        roles = [role.name for role in interaction.guild.roles if role != interaction.guild.default_role]
        await interaction.response.send_message("Roles: " + ", ".join(roles))

    @app_commands.command(name="admin_id", description="Get your user ID")
    async def admin_id(self, interaction: discord.Interaction) -> None:
        await interaction.response.send_message(f"Your ID is {interaction.user.id}. Frame it.", ephemeral=True)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Admin(bot))
