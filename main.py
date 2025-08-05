import threading
import asyncio
import os
from bot import TNDBot
from web_server import create_web_server

def run_web_server():
    """Run the Flask web server in a separate thread"""
    app = create_web_server()
    app.run(host='0.0.0.0', port=5000, debug=False)

def main():
    # Get Discord bot token from environment variables
    bot_token = os.getenv('DISCORD_BOT_TOKEN', 'your_bot_token_here')
    
    if bot_token == 'your_bot_token_here':
        print("Warning: Using default bot token. Please set DISCORD_BOT_TOKEN environment variable.")
    
    # Start web server in a separate thread
    web_thread = threading.Thread(target=run_web_server, daemon=True)
    web_thread.start()
    print("Web server started on http://0.0.0.0:5000")
    
    # Create and run the Discord bot
    bot = TNDBot()
    
    try:
        # Run the bot
        asyncio.run(bot.start_bot(bot_token))
    except KeyboardInterrupt:
        print("Bot stopped by user")
    except Exception as e:
        print(f"Bot error: {e}")

if __name__ == "__main__":
    main()
