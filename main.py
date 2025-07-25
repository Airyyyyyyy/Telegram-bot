from telegram import Update
from telegram.ext import Application
from handlers.init import register_handlers
from handlers.conversation_handlers import get_conversation_handlers
from states import (TOKEN, MONGODB_URI)
import os
from aiohttp import web


def main() -> None:
    application = Application.builder().token(TOKEN).build()
    
    for handler in get_conversation_handlers():
        application.add_handler(handler)
    
    # Register all handlers
    register_handlers(application)
    
    print("Kadick Bot is running.....")
    
    PORT = int(os.environ.get('PORT', 5000))
    APP_URL = os.environ.get('APP_URL', '')
    
    if APP_URL:
        async def webhook_handler(request):
            if request.method == 'GET':
                return web.Response(text="Kadick Bot is running...")
            
            secret_token = os.environ.get('WEBHOOK SECRET')
            if secret_token:
                if request.headers.get('X-Telegram-Bot-Api-Secret-Token') != secret_token:
                    return web.Response(status=403)
                
            data = await request.json()
            update = Update.de_json(data, application.bot)
            await application.process_update(update)
            return web.Response()
        
        async def set_webhook():
            await application.bot.set_webhook(
                url=APP_URL,
                secret_token=os.environ.get('WEBHOOK SECRET', '')
            )
            print(f"✅ Webhook set to: {APP_URL}")
        
        async def on_startup(app):
            print("Initializing application...")
            await application.initialize()
            await application.start()
            await set_webhook()

        async def on_shutdown(app):
            print("Shutting down application...")
            await application.shutdown()
            await application.stop()
        
        app = web.Application()
        app.router.add_post("/", webhook_handler)
        app.router.add_get("/", webhook_handler)
        app.on_startup.append(on_startup)
        app.on_shutdown.append(on_shutdown)

        print(f"Starting web server on port {PORT}")
        web.run_app(
            app,
            host='0.0.0.0',
            port=PORT
        )  
    else:
        print("Running in polling mode...")
        application.run_polling()
        
if __name__ == '__main__':
    main()