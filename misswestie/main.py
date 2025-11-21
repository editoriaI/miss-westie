"""Entrypoint for Miss Westie bot."""
import asyncio
import importlib
import pkgutil

from misswestie import config
from misswestie.bot import MissWestieBot
from misswestie.utils import db
from misswestie.utils.logging_utils import setup_logging

logger = setup_logging()


async def load_cogs(bot: MissWestieBot) -> None:
    package_name = "misswestie.cogs"
    package = importlib.import_module(package_name)
    for module_info in pkgutil.iter_modules(package.__path__):
        module_name = f"{package_name}.{module_info.name}"
        module = importlib.import_module(module_name)
        if hasattr(module, "setup"):
            await module.setup(bot)
            logger.info("Loaded cog %s", module_name)
        else:
            logger.warning("Cog %s missing setup, skipping", module_name)


async def main() -> None:
    await db.init_db()
    bot = MissWestieBot()

    @bot.tree.error
    async def on_app_error(interaction, error):  # type: ignore
        await bot.on_app_command_error(interaction, error)

    await load_cogs(bot)
    await bot.start(config.TOKEN)


if __name__ == "__main__":
    asyncio.run(main())
