import asyncio
import os
import sys
from pathlib import Path

# Ensure an event loop exists before Pyrogram/Pyroblack Client instantiation
try:
    asyncio.get_event_loop()
except RuntimeError:
    asyncio.set_event_loop(asyncio.new_event_loop())

from pyrogram import Client
from pyrogram.enums import ChatMemberStatus
from pyrogram.types import (
    BotCommand,
    BotCommandScopeAllChatAdministrators,
    BotCommandScopeAllGroupChats,
    BotCommandScopeAllPrivateChats,
)

import config

from ..logging import LOGGER


def _package_version(distribution: str) -> str:
    try:
        from importlib.metadata import version
        return str(version(distribution))
    except Exception:
        return "unknown"


_BOT_SESSION_FILE = Path("cache/bot_session.str")


class AyuBot(Client):
    def __init__(self):
        LOGGER(__name__).info("Starting Bot...")
        if not config.BOT_TOKEN:
            LOGGER(__name__).critical("BOT_TOKEN is missing! Set BOT_TOKEN in environment variables.")
            sys.exit(1)
        if not config.API_HASH:
            LOGGER(__name__).critical("API_HASH is missing! Set API_HASH in environment variables.")
            sys.exit(1)

        session_string = os.getenv("BOT_SESSION_STRING", "").strip() or None
        if not session_string:
            try:
                if _BOT_SESSION_FILE.exists():
                    session_string = _BOT_SESSION_FILE.read_text().strip() or None
            except Exception:
                session_string = None

        init_kwargs = dict(
            name="PhoenixMusic",
            api_id=config.API_ID,
            api_hash=config.API_HASH,
            bot_token=config.BOT_TOKEN,
            in_memory=True,
            workers=32,
            max_concurrent_transmissions=10,
            sleep_threshold=15,
        )
        if session_string:
            init_kwargs["session_string"] = session_string

        super().__init__(**init_kwargs)

    async def start(self, *args, **kwargs):
        from pyrogram.errors import FloodWait

        for _attempt in range(12):
            try:
                LOGGER(__name__).info("Connecting bot client (attempt %d/12)...", _attempt + 1)
                await asyncio.wait_for(super().start(*args, **kwargs), timeout=60)
                LOGGER(__name__).info("Bot client connected.")
                break
            except FloodWait as e:
                wait = int(e.value) + 5
                LOGGER(__name__).warning(
                    "Bot auth flood-wait %ss — sleeping, will retry", wait
                )
                await asyncio.sleep(wait)
            except asyncio.TimeoutError:
                LOGGER(__name__).warning(
                    "Bot connect timed out after 60s (attempt %d/12) — retrying", _attempt + 1
                )
                try:
                    await super().stop()
                except Exception:
                    pass
                await asyncio.sleep(3)
        else:
            raise RuntimeError("Bot login kept failing/flood-waiting; giving up")

        try:
            if not _BOT_SESSION_FILE.exists():
                _BOT_SESSION_FILE.parent.mkdir(parents=True, exist_ok=True)
                _BOT_SESSION_FILE.write_text(await self.export_session_string())
        except Exception:
            pass

        get_me = await asyncio.wait_for(self.get_me(), timeout=20)
        self.username = get_me.username
        self.id = get_me.id
        self.name = (get_me.first_name or "") + (" " + get_me.last_name if get_me.last_name else "")
        self.mention = get_me.mention

        try:
            from PhoenixMusic.utils.rich_msg import register_anchor_hook

            register_anchor_hook(self)
        except Exception:
            LOGGER(__name__).warning("anchor hook registration failed", exc_info=True)

        if config.LOGGER_ID:
            try:
                python_version = "%d.%d.%d" % sys.version_info[:3]
                tgcalls_version = _package_version("py-tgcalls")
                owner_display = config.OWNER_ID[0] if config.OWNER_ID else "N/A"
                start_msg = f"""
╔══════════╗
  🎵 **{self.mention}** 🎵
╚══════════╝

⚡ **ʙᴏᴛ sᴛᴀʀᴛᴇᴅ sᴜᴄᴄᴇssғᴜʟʟʏ**

┌────────────┐
│ 🔑 **ɪᴅ :** <code>{self.id}</code>
│ 🧑 **ɴᴀᴍᴇ :** {self.name}
│ 🔗 **ᴜsᴇʀɴᴀᴍᴇ :** @{self.username}
│ 📡 **ʜᴜɴᴛᴇʀ :** {owner_display}
│ 🌐 **ᴘʟᴀᴛғᴏʀᴍ :** ᴄʟᴏᴜᴅ ʟɪɴᴜx
│ 🐍 **ᴘʏᴛʜᴏɴ :** {python_version}
│ ⚙️ **ᴘʏᴛɢᴄᴀʟʟs :** v{tgcalls_version}
└────────────┘

🚀 **ʀᴇᴀᴅʏ ᴛᴏ ᴘʟᴀʏ ᴍᴜsɪᴄ**
💎 **ᴘʀᴇᴍɪᴜᴍ ᴜɪ ᴀᴄᴛɪᴠᴇ**
🔥 **ᴠᴏɪᴄᴇᴄʜᴀᴛ ᴄᴏɴɴᴇᴄᴛᴇᴅ**
"""
                await asyncio.wait_for(
                    self.send_message(
                        config.LOGGER_ID,
                        text=start_msg,
                    ),
                    timeout=15,
                )
            except Exception as ex:
                LOGGER(__name__).warning(
                    "Bot could not send to log group/channel (non-fatal): %s", type(ex).__name__
                )

            try:
                a = await asyncio.wait_for(self.get_chat_member(config.LOGGER_ID, self.id), timeout=15)
                if a.status != ChatMemberStatus.ADMINISTRATOR:
                    LOGGER(__name__).warning(
                        "Bot is not admin in log group/channel (non-fatal)."
                    )
            except Exception:
                LOGGER(__name__).warning("Could not check admin status in log group (non-fatal).")

        if config.SET_CMDS == str(True):
            try:
                await asyncio.wait_for(
                    self.set_bot_commands(
                        commands=[
                            BotCommand("start", "sᴛᴀʀᴛ ᴛʜᴇ ʙᴏᴛ"),
                            BotCommand("help", "ɢᴇᴛ ᴛʜᴇ ʜᴇʟᴘ ᴍᴇɴᴜ"),
                            BotCommand("ping", "ᴄʜᴇᴄᴋ ʙᴏᴛ ɪs ᴀʟɪᴠᴇ ᴏʀ ᴅᴇᴀᴅ"),
                        ],
                        scope=BotCommandScopeAllPrivateChats(),
                    ),
                    timeout=15,
                )
                await asyncio.wait_for(
                    self.set_bot_commands(
                        commands=[
                            BotCommand("play", "sᴛᴀʀᴛ ᴘʟᴀʏɪɴɢ ʀᴇǫᴜᴇsᴛᴇᴅ sᴏɴɢ"),
                        ],
                        scope=BotCommandScopeAllGroupChats(),
                    ),
                    timeout=15,
                )
                await asyncio.wait_for(
                    self.set_bot_commands(
                        commands=[
                            BotCommand("play", "sᴛᴀʀᴛ ᴘʟᴀʏɪɴɢ ʀᴇǫᴜᴇsᴛᴇᴅ sᴏɴɢ"),
                            BotCommand("skip", "ᴍᴏᴠᴇ ᴛᴏ ɴᴇxᴛ ᴛʀᴀᴄᴋ ɪɴ ǫᴜᴇᴜᴇ"),
                            BotCommand("pause", "ᴘᴀᴜsᴇ ᴛʜᴇ ᴄᴜʀʀᴇɴᴛ ᴘʟᴀʏɪɴɢ sᴏɴɢ"),
                            BotCommand("resume", "ʀᴇsᴜᴍᴇ ᴛʜᴇ ᴘᴀᴜsᴇᴅ sᴏɴɢ"),
                            BotCommand("end", "ᴄʟᴇᴀʀ ᴛʜᴇ ǫᴜᴇᴜᴇ ᴀɴᴅ ʟᴇᴀᴠᴇ ᴠᴏɪᴄᴇᴄʜᴀᴛ"),
                            BotCommand("shuffle", "ʀᴀɴᴅᴏᴍʟʏ sʜᴜғғʟᴇs ᴛʜᴇ ǫᴜᴇᴜᴇᴅ ᴘʟᴀʏʟɪsᴛ."),
                            BotCommand(
                                "playmode",
                                "ᴀʟʟᴏᴡs ʏᴏᴜ ᴛᴏ ᴄʜᴀɴɢᴇ ᴛʜᴇ ᴅᴇғᴀᴜʟᴛ ᴘʟᴀʏᴍᴏᴅᴇ ғᴏʀ ʏᴏᴜʀ ᴄʜᴀᴛ",
                            ),
                            BotCommand(
                                "settings",
                                "Oᴘᴇɴ ᴛʜᴇ sᴇᴛᴛɪɴɢs ᴏғ ᴛʜᴇ ᴍᴜsɪᴄ ʙᴏᴛ ғᴏʀ ʏᴏᴜʀ ᴄʜᴀᴛ.",
                            ),
                        ],
                        scope=BotCommandScopeAllChatAdministrators(),
                    ),
                    timeout=15,
                )
            except Exception:
                pass

        LOGGER(__name__).info(f"MusicBot Started as {self.name} (@{self.username})")

    async def stop(self, *args, **kwargs):
        await super().stop(*args, **kwargs)
