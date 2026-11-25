import asyncio
import importlib

from pyrogram import idle
from pytgcalls.exceptions import NoActiveGroupCall

import config
from config import BANNED_USERS
from PhoenixMusic import HELPABLE, LOGGER, app, userbot
from PhoenixMusic.core.call import AoiCall
from PhoenixMusic.plugins import ALL_MODULES
from PhoenixMusic.utils.database import get_banned_users, get_gbanned
from PhoenixMusic.utils.premium import install_text_entities_patch, validate_db
from PhoenixMusic.utils.premium_emoji import patch_pyrogram_premium_emoji

install_text_entities_patch()
patch_pyrogram_premium_emoji()


async def init():
    if len(config.STRING_SESSIONS) == 0:
        LOGGER("PhoenixMusic").error(
            "No Assistant Clients Vars Defined!.. Exiting Process."
        )
        return
    if not config.SPOTIFY_CLIENT_ID and not config.SPOTIFY_CLIENT_SECRET:
        LOGGER("PhoenixMusic").warning(
            "No Spotify vars defined. Spotify links will be resolved without the official API, which can be slower and more fragile."
        )
    LOGGER("PhoenixMusic").info("Loading banned users from MongoDB...")
    try:
        users = await asyncio.wait_for(get_gbanned(), timeout=15)
        for user_id in users:
            BANNED_USERS.add(user_id)
        users = await asyncio.wait_for(get_banned_users(), timeout=15)
        for user_id in users:
            BANNED_USERS.add(user_id)
        LOGGER("PhoenixMusic").info("Loaded %d banned users.", len(BANNED_USERS))
    except Exception as exc:
        LOGGER("PhoenixMusic").warning("Skipped loading banned users (%s: %s)", type(exc).__name__, exc)

    await app.start()

    LOGGER("PhoenixMusic").info("Validating premium emoji database...")
    try:
        await asyncio.wait_for(validate_db(app), timeout=20)
    except Exception as exc:
        LOGGER("PhoenixMusic").warning("Could not validate premium emoji database (%s).", type(exc).__name__)

    for all_module in ALL_MODULES:
        imported_module = importlib.import_module(all_module)
        if hasattr(imported_module, "__MODULE__") and imported_module.__MODULE__:
            if hasattr(imported_module, "__HELP__") and imported_module.__HELP__:
                HELPABLE[imported_module.__MODULE__.lower()] = imported_module
    LOGGER("PhoenixMusic.plugins").info("Successfully Imported All Modules")

    await userbot.start()
    await AoiCall.start()
    LOGGER("PhoenixMusic").info("Assistant & PyTgCalls Started Successfully")

    if config.LOGGER_ID:
        try:
            await asyncio.wait_for(
                AoiCall.stream_call(
                    "http://docs.evostream.com/sample_content/assets/sintel1m720p.mp4"
                ),
                timeout=25,
            )
        except NoActiveGroupCall:
            LOGGER("PhoenixMusic").warning(
                "No active voice call in log group (non-fatal — bot will still work in all chats)."
            )
        except Exception as exc:
            LOGGER("PhoenixMusic").warning("Startup media check skipped (%s)", type(exc).__name__)

    LOGGER("PhoenixMusic").info("PhoenixMusic Started Successfully")
    await idle()
    await app.stop()
    await userbot.stop()


if __name__ == "__main__":
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    loop.run_until_complete(init())
    LOGGER("PhoenixMusic").info("Stopping PhoenixMusic! GoodBye")
