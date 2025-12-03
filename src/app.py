"""
Main Flask Application for Discord Channel Permission Manager
"""
import os
import sys
import threading
import webbrowser
import asyncio
from concurrent.futures import ThreadPoolExecutor
from typing import Optional
import logging
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import discord
from werkzeug.serving import is_running_from_reloader

from .config.config import config
from .bot.client import create_bot
from .api.routes.channels import channels_bp
from .api.routes.categories import categories_bp
from .api.routes.templates import templates_bp

# Set up logging
logging.basicConfig(
    level=getattr(logging, config.log_level.upper()),
    format='%(asctime)s %(name)s %(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)

# Create Flask app
app = Flask(__name__, 
            template_folder='../../templates',
            static_folder='../../static')

# Configure Flask app
app.config.update(config.get_flask_config())

# Enable CORS for localhost development
CORS(app)

# Register blueprints
app.register_blueprint(channels_bp)
app.register_blueprint(categories_bp)
app.register_blueprint(templates_bp)

# Global variables for bot and executor
bot: Optional[discord.Client] = None
executor = ThreadPoolExecutor(max_workers=2)

# Store the bot loop for async operations
bot_loop = None


def run_bot(token: str):
    """Run the Discord bot in a separate thread"""
    global bot, bot_loop
    
    # Create bot instance
    bot = create_bot(token)
    
    # Store the bot's event loop
    bot_loop = bot.loop
    
    # Run the bot
    try:
        bot.run(token, reconnect=True)
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Error running bot: {e}")


@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')


@app.route('/channel/<int:channel_id>')
def channel_editor(channel_id: int):
    """Channel permission editor page"""
    return render_template('channel_editor.html', channel_id=channel_id)


@app.route('/bulk')
def bulk_editor():
    """Bulk permission editor page"""
    return render_template('bulk_editor.html')


@app.route('/templates')
def templates_page():
    """Template management page"""
    return render_template('templates.html')


@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "ok",
        "bot_ready": bot.is_ready() if bot else False,
        "discord_token_set": bool(config.discord_token)
    })


@app.route('/api/configure', methods=['POST'])
def configure_bot():
    """Configure the bot with a new token"""
    global bot
    
    data = request.get_json()
    token = data.get('token')
    
    if not token:
        return jsonify({"error": "Token is required"}), 400
    
    # Update config
    config.discord_token = token
    
    # Save to config file
    config_data = {"discord_token": token}
    config.save_config(config_data)
    
    # If bot is already running, stop it
    if bot:
        try:
            bot.loop.call_soon_threadsafe(bot.loop.stop)
        except:
            pass
    
    # Start new bot in background thread
    bot_thread = threading.Thread(target=run_bot, args=(token,), daemon=True)
    bot_thread.start()
    
    return jsonify({"message": "Bot configured successfully"})


@app.route('/api/guilds', methods=['GET'])
def get_guilds():
    """Get all guilds the bot is in"""
    if not bot or not bot.is_ready():
        return jsonify({"error": "Bot is not ready"}), 500
    
    guilds = []
    for guild in bot.guilds:
        guilds.append({
            "id": guild.id,
            "name": guild.name,
            "icon_url": str(guild.icon.url) if guild.icon else None,
            "member_count": guild.member_count
        })
    
    return jsonify({"guilds": guilds})


def open_browser():
    """Open the default browser to the application after a delay"""
    # Wait a bit for the server to start
    import time
    time.sleep(2)
    webbrowser.open(f'http://localhost:{config.port}')


def main():
    """Main function to run the application"""
    global bot
    
    # Check if we're in the reloader process (Werkzeug's reloader spawns child processes)
    if is_running_from_reloader():
        # Don't run the bot in the reloader process
        pass
    else:
        # Check if token is configured
        if not config.is_configured():
            logger.warning("No Discord token found. Please configure the bot first.")
        else:
            # Start the bot in a background thread
            bot_thread = threading.Thread(target=run_bot, args=(config.discord_token,), daemon=True)
            bot_thread.start()
    
    # Open browser in a separate thread after a delay
    browser_thread = threading.Thread(target=open_browser, daemon=True)
    browser_thread.start()
    
    # Run Flask app
    app.run(
        host=config.host,
        port=config.port,
        debug=config.debug,
        use_reloader=False  # Disable reloader to prevent bot from starting multiple times
    )


if __name__ == '__main__':
    main()