import os
import asyncio
import aiohttp
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# Список сайтов для проверки (username подставляется в URL)
SITES = {
    "GitHub": "https://github.com/{}",
    "Twitter / X": "https://x.com/{}",
    "Instagram": "https://www.instagram.com/{}/",
    "Reddit": "https://www.reddit.com/user/{}/",
    "TikTok": "https://www.tiktok.com/@{}",
    "YouTube": "https://www.youtube.com/@{}",
    "Pinterest": "https://www.pinterest.com/{}/",
    "Twitch": "https://www.twitch.tv/{}",
    "Steam": "https://steamcommunity.com/id/{}",
    "VK": "https://vk.com/{}",
    "GitLab": "https://gitlab.com/{}",
    "Medium": "https://medium.com/@{}",
    "Telegram": "https://t.me/{}",
    "SoundCloud": "https://soundcloud.com/{}",
    "Spotify": "https://open.spotify.com/user/{}",
    "Flickr": "https://www.flickr.com/people/{}/",
    "DeviantArt": "https://www.deviantart.com/{}",
    "Roblox (forum)": "https://www.roblox.com/user.aspx?username={}",
    "Keybase": "https://keybase.io/{}",
    "HackerNews": "https://news.ycombinator.com/user?id={}",
}


async def check_site(session: aiohttp.ClientSession, site_name: str, url: str) -> str | None:
    """Проверяет, существует ли профиль по данному URL (HTTP 200 = найден)."""
    try:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=10), allow_redirects=True) as resp:
            if resp.status == 200:
                return f"✅ {site_name}: {url}"
    except Exception:
        pass
    return None


async def sherlock_search(username: str) -> list[str]:
    """Ищет username по всем сайтам параллельно."""
    results: list[str] = []
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    async with aiohttp.ClientSession(headers=headers) as session:
        tasks = [
            check_site(session, name, url.format(username))
            for name, url in SITES.items()
        ]
        done = await asyncio.gather(*tasks)
        results = [r for r in done if r is not None]
    return results


# ─── Обработчики бота ────────────────────────────────────────

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "🔍 Привет! Я Sherlock-бот.\n\n"
        "Отправь мне имя пользователя (username), и я проверю, "
        "на каких сайтах оно зарегистрировано.\n\n"
        "Пример: просто напиши  john_doe"
    )


async def search(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    username = update.message.text.strip()

    if not username or len(username) > 64 or not all(
        c.isalnum() or c in "._-" for c in username
    ):
        await update.message.reply_text("⚠️ Некорректный username. Допустимы буквы, цифры, точка, дефис, подчёркивание.")
        return

    msg = await update.message.reply_text(f"🔎 Ищу «{username}» — подожди немного…")

    results = await sherlock_search(username)

    if results:
        text = f"Результаты для «{username}»:\n\n" + "\n".join(results)
    else:
        text = f"😕 Ничего не найдено для «{username}»."

    await msg.edit_text(text, disable_web_page_preview=True)


def main() -> None:
    # Токен берётся из переменной окружения (безопасно для хостинга)
    # Или впиши вручную: BOT_TOKEN = "ТВОЙ_ТОКЕН"
    BOT_TOKEN = os.environ.get("BOT_TOKEN", "8737910756:AAEFf7D4lPrF4PZS5fGbrYGgYr6Wiq8zvCE")

    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, search))

    print("Бот запущен!")
    app.run_polling()


if __name__ == "__main__":
    main()
