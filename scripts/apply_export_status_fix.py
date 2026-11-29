"""Add /export_status to the user's existing bot files without overwriting edits."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HANDLERS = ROOT / "app/bot/handlers.py"
RUN_BOT = ROOT / "app/bot/run_bot.py"
HANDLER_CODE = 'async def export_status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):\n    if len(context.args) != 1:\n        await update.effective_message.reply_text(\n            "Usage: /export_status 2026-09-19"\n        )\n        return\n    try:\n        from app.services.report_service import parse_report_date\n        report_date = parse_report_date(context.args[0])\n    except ValueError:\n        await update.effective_message.reply_text(\n            "Invalid date. Use /export_status YYYY-MM-DD"\n        )\n        return\n    wait = await update.effective_message.reply_text(\n        f"📊 Checking final combined summaries for {report_date}..."\n    )\n    try:\n        message = await _run_fast(\n            format_export_status, report_date, timeout_seconds=50\n        )\n        await wait.edit_text(message)\n    except Exception as exc:\n        await wait.edit_text(f"❌ Export status failed: {exc}")\n\n\n'


def insert_once(text, token, anchor, replacement):
    if token in text:
        return text
    if anchor not in text:
        raise RuntimeError(f"Expected project anchor missing: {anchor[:70]}")
    return text.replace(anchor, replacement + anchor, 1)


def main():
    handlers = HANDLERS.read_text(encoding="utf-8")
    bot = RUN_BOT.read_text(encoding="utf-8")
    new_handlers = insert_once(
        handlers, "from app.services.export_status_service import format_export_status",
        "from app.services.submission_alert_service import ",
        "from app.services.export_status_service import format_export_status\n",
    )
    new_handlers = insert_once(
        new_handlers, "async def export_status_cmd(",
        "async def export_cmd(", HANDLER_CODE,
    )
    if "/export_status 2026-09-19" not in new_handlers:
        new_handlers = insert_once(new_handlers, "/export_status 2026-09-19",
            "/alert_submit 10", "/export_status 2026-09-19\n")
    new_bot = insert_once(bot, "    export_status_cmd,", "    export_cmd,",
                          "    export_status_cmd,\n")
    new_bot = insert_once(new_bot, 'CommandHandler("export_status",',
        '    app.add_handler(CommandHandler("export", export_cmd))',
        '    app.add_handler(CommandHandler("export_status", export_status_cmd))\n')
    # Validate all anchors before either write so an unfamiliar project stays untouched.
    HANDLERS.write_text(new_handlers, encoding="utf-8")
    RUN_BOT.write_text(new_bot, encoding="utf-8")
    print("/export_status handler and registration are ready")


if __name__ == "__main__":
    main()
