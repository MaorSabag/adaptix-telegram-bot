from __future__ import annotations

import logging

from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ConversationHandler,
    MessageHandler,
    filters,
)

from .api import AdaptixApi
from .config import Settings, get_settings
from .handlers import (
    agent_list_cb,
    cancel_cb,
    chat_send_cb,
    chat_send_text,
    creds_add_cb,
    creds_add_host,
    creds_add_password,
    creds_add_realm,
    creds_add_storage,
    creds_add_tag,
    creds_add_type,
    creds_add_username,
    creds_edit_cb,
    creds_edit_field_cb,
    creds_edit_value,
    creds_list_cb,
    creds_pick_edit_cb,
    creds_pick_remove_cb,
    creds_remove_cb,
    download_list_cb,
    download_pick_file_cb,
    download_sync_cb,
    error_handler,
    exec_cmd_cb,
    exec_cmdline_text,
    exec_pick_agent_cb,
    main_menu_cb,
    relogin_cb,
    start,
    task_list_cb,
    task_list_limit,
    task_list_skip,
    task_pick_agent_cb,
)
from .state import (
    CHAT_SEND_MSG,
    CREDS_ADD_HOST,
    CREDS_ADD_PASSWORD,
    CREDS_ADD_REALM,
    CREDS_ADD_STORAGE,
    CREDS_ADD_TAG,
    CREDS_ADD_TYPE,
    CREDS_ADD_USERNAME,
    CREDS_EDIT_FIELD,
    CREDS_EDIT_VALUE,
    CREDS_PICK_EDIT,
    CREDS_PICK_REMOVE,
    DOWNLOAD_PICK_FILE,
    EXEC_CMDLINE,
    EXEC_PICK_AGENT,
    MAIN_MENU,
    TASK_LIST_LIMIT,
    TASK_PICK_AGENT,
    BotState,
)


logger = logging.getLogger(__name__)


def _verify_telegram_version() -> None:
    try:
        import telegram as telegram_pkg
    except ImportError:
        raise SystemExit('python-telegram-bot is not installed. Run: pip install "python-telegram-bot>=20.0" aiohttp')

    version_tuple = tuple(int(x) for x in telegram_pkg.__version__.split(".")[:2])
    if version_tuple < (20, 0):
        raise SystemExit(
            f"python-telegram-bot {telegram_pkg.__version__} is too old. "
            'Run: pip install --upgrade "python-telegram-bot>=20.0" aiohttp'
        )


def create_application(settings: Settings | None = None) -> Application:
    _verify_telegram_version()

    settings = settings or get_settings()
    if settings.telegram_token == "YOUR_TELEGRAM_BOT_TOKEN":
        raise SystemExit("No token set. Set TELEGRAM_TOKEN in your environment or .env file.")

    app = (
        Application.builder()
        .token(settings.telegram_token)
        .connect_timeout(30)
        .read_timeout(30)
        .build()
    )

    state = BotState()
    api = AdaptixApi(settings=settings, state=state)

    app.bot_data["settings"] = settings
    app.bot_data["state"] = state
    app.bot_data["api"] = api

    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            MAIN_MENU: [
                CallbackQueryHandler(main_menu_cb, pattern="^main_menu$"),
                CallbackQueryHandler(relogin_cb, pattern="^relogin$"),
                CallbackQueryHandler(cancel_cb, pattern="^cancel$"),
                CallbackQueryHandler(chat_send_cb, pattern="^chat_send$"),
                CallbackQueryHandler(agent_list_cb, pattern="^agent_list$"),
                CallbackQueryHandler(task_list_cb, pattern="^task_list$"),
                CallbackQueryHandler(exec_cmd_cb, pattern="^exec_cmd$"),
                CallbackQueryHandler(download_list_cb, pattern="^download_list$"),
                CallbackQueryHandler(download_sync_cb, pattern="^download_sync$"),
                CallbackQueryHandler(creds_list_cb, pattern="^creds_list$"),
                CallbackQueryHandler(creds_add_cb, pattern="^creds_add$"),
                CallbackQueryHandler(creds_edit_cb, pattern="^creds_edit$"),
                CallbackQueryHandler(creds_remove_cb, pattern="^creds_remove$"),
            ],
            CHAT_SEND_MSG: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, chat_send_text),
                CallbackQueryHandler(cancel_cb, pattern="^cancel$"),
            ],
            TASK_PICK_AGENT: [
                CallbackQueryHandler(task_pick_agent_cb, pattern="^taskagent_"),
                CallbackQueryHandler(cancel_cb, pattern="^cancel$"),
            ],
            TASK_LIST_LIMIT: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, task_list_limit),
                CommandHandler("skip", task_list_skip),
                CallbackQueryHandler(cancel_cb, pattern="^cancel$"),
            ],
            EXEC_PICK_AGENT: [
                CallbackQueryHandler(exec_pick_agent_cb, pattern="^execagent_"),
                CallbackQueryHandler(cancel_cb, pattern="^cancel$"),
            ],
            EXEC_CMDLINE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, exec_cmdline_text),
                CallbackQueryHandler(cancel_cb, pattern="^cancel$"),
            ],
            DOWNLOAD_PICK_FILE: [
                CallbackQueryHandler(download_pick_file_cb, pattern="^syncfile_"),
                CallbackQueryHandler(cancel_cb, pattern="^cancel$"),
            ],
            CREDS_ADD_USERNAME: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, creds_add_username),
                CallbackQueryHandler(cancel_cb, pattern="^cancel$"),
            ],
            CREDS_ADD_PASSWORD: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, creds_add_password),
                CallbackQueryHandler(cancel_cb, pattern="^cancel$"),
            ],
            CREDS_ADD_REALM: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, creds_add_realm),
                CallbackQueryHandler(cancel_cb, pattern="^cancel$"),
            ],
            CREDS_ADD_TYPE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, creds_add_type),
                CallbackQueryHandler(cancel_cb, pattern="^cancel$"),
            ],
            CREDS_ADD_TAG: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, creds_add_tag),
                CallbackQueryHandler(cancel_cb, pattern="^cancel$"),
            ],
            CREDS_ADD_STORAGE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, creds_add_storage),
                CallbackQueryHandler(cancel_cb, pattern="^cancel$"),
            ],
            CREDS_ADD_HOST: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, creds_add_host),
                CallbackQueryHandler(cancel_cb, pattern="^cancel$"),
            ],
            CREDS_PICK_EDIT: [
                CallbackQueryHandler(creds_pick_edit_cb, pattern="^editcred_"),
                CallbackQueryHandler(cancel_cb, pattern="^cancel$"),
            ],
            CREDS_EDIT_FIELD: [
                CallbackQueryHandler(creds_edit_field_cb, pattern="^editfield_"),
                CallbackQueryHandler(cancel_cb, pattern="^cancel$"),
            ],
            CREDS_EDIT_VALUE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, creds_edit_value),
                CallbackQueryHandler(cancel_cb, pattern="^cancel$"),
            ],
            CREDS_PICK_REMOVE: [
                CallbackQueryHandler(creds_pick_remove_cb, pattern="^rmcred_"),
                CallbackQueryHandler(cancel_cb, pattern="^cancel$"),
            ],
        },
        fallbacks=[
            CommandHandler("start", start),
            CallbackQueryHandler(main_menu_cb, pattern="^main_menu$"),
        ],
        allow_reentry=True,
    )

    app.add_handler(conv)
    app.add_error_handler(error_handler)
    return app


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    app = create_application()
    logger.info("Adaptix Telegram Bot starting")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
