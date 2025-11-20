"""Permission and role checks."""
import functools
from typing import Callable, Coroutine, TypeVar

import discord
from discord import app_commands
from discord.ext import commands

from misswestie import config

T = TypeVar("T")


class CheckError(commands.CheckFailure):
    """Raised when a Miss Westie check fails."""


async def _role_check(interaction: discord.Interaction, role_id: int) -> bool:
    if not interaction.user or not isinstance(interaction.user, discord.Member):
        raise CheckError("Who even are you? Log back in, babe.")
    role = interaction.guild.get_role(role_id) if interaction.guild else None
    if role and role in interaction.user.roles:
        return True
    raise CheckError("Access denied, bestie. Wrong glam pass ✋")


def is_da_chef() -> Callable[[T], T]:
    """Ensure the invoker has the boss role."""

    def predicate(func: T) -> T:
        @app_commands.check
        async def wrapped(interaction: discord.Interaction) -> bool:
            return await _role_check(interaction, config.ROLE_IDS["da_chef"])

        return functools.wraps(func)(wrapped)  # type: ignore

    return predicate


def is_producer() -> Callable[[T], T]:
    """Ensure the invoker is a producer."""

    def predicate(func: T) -> T:
        @app_commands.check
        async def wrapped(interaction: discord.Interaction) -> bool:
            return await _role_check(interaction, config.ROLE_IDS["producer"])

        return functools.wraps(func)(wrapped)  # type: ignore

    return predicate


def tier_permissions(tier: str) -> discord.PermissionOverwrite:
    """Return permission overwrites for the tier."""
    tier = tier.upper()
    perms = config.PERMISSION_TIERS.get(tier, config.PERMISSION_TIERS["A"])
    return discord.PermissionOverwrite(**perms)
