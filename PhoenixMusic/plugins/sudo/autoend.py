
#

from strings import command
from PhoenixMusic import app
from PhoenixMusic.misc import SUDOERS
from PhoenixMusic.utils.database import autoend_off, autoend_on
from PhoenixMusic.utils.rich_msg import reply_note, status_card


@app.on_message(command("AUTOEND_COMMAND") & SUDOERS)
async def auto_end_stream(client, message):
    usage = "**ᴜsᴀɢᴇ:**\n\n/autoend [enable|disable]"
    if len(message.command) != 2:
        return await reply_note(message, usage)
    state = message.text.split(None, 1)[1].strip()
    state = state.lower()
    if state == "enable":
        await autoend_on()
        await reply_note(message, 
            "Auto End enabled.\n\nBot will leave voicechat automatically after 30 secinds if one is listening song with a warning message.."
        )
    elif state == "disable":
        await autoend_off()
        await reply_note(message, "Autoend disabled")
    else:
        await reply_note(message, usage)
