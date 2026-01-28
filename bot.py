import os
import logging
from datetime import datetime, timedelta
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from dotenv import load_dotenv

from plex_client import PlexClient
from matcher import TitleMatcher
from database import Database

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Global instances
db = Database()
plex_client = None
matcher = TitleMatcher(similarity_threshold=85)
watchlist_cache = []
last_watchlist_update = None


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    await update.message.reply_text(
        "🎬 **Plex Watchlist Bot activado!**\n\n"
        "Te notificaré cuando tu amigo añada películas o series que estén en tu watchlist de Plex.\n\n"
        "**Comandos disponibles:**\n"
        "/watchlist - Ver tu watchlist actual\n"
        "/check <título> - Buscar un título en tu watchlist\n"
        "/stats - Ver estadísticas\n"
        "/refresh - Actualizar watchlist manualmente",
        parse_mode='Markdown'
    )


async def refresh_watchlist(force: bool = False) -> bool:
    """Refresh watchlist cache if needed"""
    global watchlist_cache, last_watchlist_update
    
    # Check if we need to refresh (every hour or forced)
    if not force and last_watchlist_update:
        if datetime.now() - last_watchlist_update < timedelta(hours=1):
            logger.info("Watchlist cache is still fresh")
            return False
    
    try:
        logger.info("Refreshing watchlist from Plex...")
        watchlist_cache = plex_client.get_watchlist()
        db.update_watchlist_cache(watchlist_cache)
        last_watchlist_update = datetime.now()
        logger.info(f"Watchlist refreshed: {len(watchlist_cache)} items")
        return True
    except Exception as e:
        logger.error(f"Failed to refresh watchlist: {e}")
        return False


async def cmd_watchlist(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /watchlist command"""
    await refresh_watchlist()
    
    if not watchlist_cache:
        await update.message.reply_text("Tu watchlist está vacía o no se pudo cargar.")
        return
    
    message = f"📋 **Tu Watchlist de Plex** ({len(watchlist_cache)} items):\n\n"
    
    # Show first 20 items
    for i, item in enumerate(watchlist_cache[:20], 1):
        title = item['title']
        year = item.get('year', 'N/A')
        media_type = item.get('type', 'unknown')
        emoji = "🎬" if media_type == "movie" else "📺"
        
        message += f"{i}. {emoji} {title}"
        if year and year != 'N/A':
            message += f" ({year})"
        message += "\n"
    
    if len(watchlist_cache) > 20:
        message += f"\n... y {len(watchlist_cache) - 20} más"
    
    await update.message.reply_text(message, parse_mode='Markdown')


async def cmd_check(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /check command"""
    if not context.args:
        await update.message.reply_text("Uso: /check <título>")
        return
    
    search_title = ' '.join(context.args)
    await refresh_watchlist()
    
    matches = []
    for item in watchlist_cache:
        similarity = matcher.calculate_similarity(search_title, item['title'])
        if similarity >= 70:  # Lower threshold for manual search
            matches.append((item, similarity))
    
    if not matches:
        await update.message.reply_text(f"❌ No encontré '{search_title}' en tu watchlist.")
        return
    
    # Sort by similarity
    matches.sort(key=lambda x: x[1], reverse=True)
    
    message = f"🔍 **Resultados para '{search_title}':**\n\n"
    for item, similarity in matches[:5]:
        title = item['title']
        year = item.get('year', 'N/A')
        media_type = item.get('type', 'unknown')
        emoji = "🎬" if media_type == "movie" else "📺"
        
        message += f"{emoji} {title}"
        if year and year != 'N/A':
            message += f" ({year})"
        message += f" - {similarity}% match\n"
    
    await update.message.reply_text(message, parse_mode='Markdown')


async def cmd_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /stats command"""
    stats = db.get_stats()
    notified = db.get_notified_titles()
    
    message = "📊 **Estadísticas del Bot**\n\n"
    message += f"**Coincidencias encontradas:** {stats['matches_found']}\n"
    message += f"**Mensajes procesados:** {stats['messages_processed']}\n"
    message += f"**Última actualización:** {stats['last_updated']}\n"
    message += f"**Items en watchlist:** {len(watchlist_cache)}\n\n"
    
    if notified:
        message += "**Últimas notificaciones:**\n"
        for title, date in notified[:5]:
            message += f"• {title} - {date}\n"
    
    await update.message.reply_text(message, parse_mode='Markdown')


async def cmd_refresh(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /refresh command"""
    await update.message.reply_text("🔄 Actualizando watchlist...")
    success = await refresh_watchlist(force=True)
    
    if success:
        await update.message.reply_text(
            f"✅ Watchlist actualizada: {len(watchlist_cache)} items"
        )
    else:
        await update.message.reply_text("❌ Error al actualizar watchlist")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle incoming messages from friend (both regular messages and channel posts)"""
    # Get message from either regular message or channel post
    message = update.message or update.channel_post
    if not message or not message.text:
        return
    
    # Only process messages from friend's chat/channel
    friend_chat_id = int(os.getenv('FRIEND_CHAT_ID', '0'))
    if message.chat_id != friend_chat_id:
        return
    
    message_text = message.text
    logger.info(f"Processing message from friend: {message_text[:50]}...")
    
    # Increment messages processed
    db.increment_stat('messages_processed')
    
    # Refresh watchlist if needed
    await refresh_watchlist()
    
    # Extract titles from message
    extracted_titles = matcher.extract_titles_from_message(message_text)
    
    if not extracted_titles:
        logger.info("No titles extracted from message")
        return
    
    # Find matches with watchlist
    matches = matcher.find_matches(extracted_titles, watchlist_cache)
    
    if not matches:
        logger.info("No matches found with watchlist")
        return
    
    # Send notifications for new matches
    user_chat_id = int(os.getenv('TELEGRAM_CHAT_ID'))
    
    for extracted_title, watchlist_item, similarity in matches:
        # Check if already notified
        if db.is_title_notified(watchlist_item['title']):
            logger.info(f"Already notified about: {watchlist_item['title']}")
            continue
        
        # Send notification
        notification = matcher.format_match_message(extracted_title, watchlist_item, similarity)
        
        try:
            await context.bot.send_message(
                chat_id=user_chat_id,
                text=notification,
                parse_mode='Markdown'
            )
            
            # Mark as notified
            db.add_notified_title(watchlist_item['title'])
            db.increment_stat('matches_found')
            
            logger.info(f"Notification sent for: {watchlist_item['title']}")
            
        except Exception as e:
            logger.error(f"Failed to send notification: {e}")


def main():
    """Start the bot"""
    global plex_client
    
    # Get environment variables
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
    plex_token = os.getenv('PLEX_TOKEN')
    plex_server_url = os.getenv('PLEX_SERVER_URL')
    
    if not bot_token or not plex_token:
        logger.error("Missing required environment variables!")
        return
    
    # Initialize Plex client
    try:
        plex_client = PlexClient(plex_token, plex_server_url)
        logger.info("Plex client initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize Plex client: {e}")
        return
    
    # Create application
    application = Application.builder().token(bot_token).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("watchlist", cmd_watchlist))
    application.add_handler(CommandHandler("check", cmd_check))
    application.add_handler(CommandHandler("stats", cmd_stats))
    application.add_handler(CommandHandler("refresh", cmd_refresh))
    
    # Handle both regular messages and channel posts
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    application.add_handler(MessageHandler(filters.UpdateType.CHANNEL_POST, handle_message))
    
    # Start bot
    logger.info("Bot started successfully!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()
