from telegram import Update
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CallbackQueryHandler, CommandHandler, ConversationHandler
from states import users_collection
from states import PHONE_LOGIN, PASSWORD_LOGIN
from keyboards import get_main_menu_keyboard
from bson import ObjectId
import re

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    welcome_message = (
        "👋 Welcome to *Kadick Integrated Limited*!\n\n"
        "This is the official bot for *KadickMoni* your trusted platform for *airtime and data vending*, "
        "designed to help agents and customers transact seamlessly.\n\n"
        "💡 What we offer here:\n"
        "• Register as a new agent or user\n"
        "• Get information about your wallet balance\n"
        "• Vend airtime or data\n"
        "• Access support\n\n"
        "To get started, please choose an option below:\n\n"
    )
    reply_markup = get_main_menu_keyboard()
    await update.message.reply_text(
        welcome_message, 
        parse_mode='Markdown', 
        reply_markup=reply_markup
    )
    
async def help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.callback_query.answer()
    await update.callback_query.message.reply_text(
        'Available commands:\n'
        '/register - Register your details\n'
        '/login - Login to your account\n'
        '/help - Show help\n'
        '/start - Show the welcome message\n'        
    )

async def login(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.message.reply_text(
        "📱 Please enter your registered phone number:",
        parse_mode="Markdown"
    )
        return PHONE_LOGIN
    else:
        await update.message.reply_text(
            "📱 Please enter your registered phone number:",
        parse_mode="Markdown"
        )
        return PHONE_LOGIN
    
async def cancel_registration_and_login(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Cancel registration and start login flow."""
    query = update.callback_query
    await query.answer()
    
    # Clear registration data if any
    if 'current_account_id' not in context.user_data:
        context.user_data.clear()
    
    await query.message.reply_text(
        "📱 Please enter your registered phone number:",
        parse_mode="Markdown"
    )
    return PHONE_LOGIN

async def receive_login_phone(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    raw_phone = update.message.text.strip()
    clean_phone = re.sub(r'\D', '', raw_phone)

    if len(clean_phone) != 11 or not clean_phone.isdigit():
        await update.message.reply_text(
            " Invalid phone number format. Please enter 11 digits(e.g 08012345678):"
        )
        return PHONE_LOGIN
    
    user_data = users_collection.find_one({'phone': clean_phone})

    if not user_data:
        await update.message.reply_text(
            "❌ No account found with this number.\n " 
            "Please register first with /register. or try again with /login."
        )
        return ConversationHandler.END
    
    # Store user data for verification
    context.user_data['login_user_id'] = str(user_data['_id'])
    context.user_data['stored_password'] = user_data['password']
    context.user_data['first_name'] = user_data['first_name']
    context.user_data['last_name'] = user_data['last_name']

    await update.message.reply_text(
        "🔒 Please enter your password:"
    )
    return PASSWORD_LOGIN

async def receive_login_password(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    stored_password = context.user_data['stored_password']
    attempted_password = update.message.text.strip()

    if attempted_password == stored_password:
        account_id = context.user_data['login_user_id']
        context.user_data['current_account_id'] = account_id

        user_data = users_collection.find_one({'_id': ObjectId(account_id)})
        reg_data = (user_data.get('bvn'), user_data.get('bank_name'), user_data.get('account_number'))

        is_full_registration = all(reg_data) and all(field is not None for field in reg_data)

        first_name = user_data.get('first_name', '')
        last_name = user_data.get('last_name', '')

        if is_full_registration:
            keyboard = [
                [InlineKeyboardButton("Services", callback_data="full_services")],
                [InlineKeyboardButton("My Profile", callback_data="my_profile")],
                [InlineKeyboardButton("Logout", callback_data="logout")],
            ]
        else:
            keyboard = [
            [InlineKeyboardButton("Services", callback_data="services")],
            [InlineKeyboardButton("My Profile", callback_data="my_profile")],
            [InlineKeyboardButton("Logout", callback_data="logout")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.message.reply_text(
            "✅ Login successful!\n\n"
            f"Welcome back, {last_name} {first_name}\n"
            "Your balance:  ₦0.00\n\n"
            "Please select an option:",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
        return ConversationHandler.END
    else:
        await update.message.reply_text(
            "❌ Incorrect password. Please try /login again."
        )
        return ConversationHandler.END

async def logout(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()    
    context.user_data.clear()
        
    welcome_message = (
        "👋 Welcome to *Kadick Integrated Limited*!\n\n"
        "This is the official bot for *KadickMoni* your trusted platform for *airtime and data vending*, "
        "designed to help agents and customers transact seamlessly.\n\n"
        "💡 What we offer here:\n"
        "• Register as a new agent or user\n"
        "• Get information about your wallet balance\n"
        "• Vend airtime or data\n"
        "• Access support\n\n"
        "To get started, please choose an option below:\n\n"
    )
    reply_markup = get_main_menu_keyboard()
    
    await query.edit_message_text(
        text=welcome_message,
        parse_mode='Markdown',
        reply_markup=reply_markup
    )
    return ConversationHandler.END

def register_auth_handlers(application):
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help))
    application.add_handler(CommandHandler("login", login))
    application.add_handler(CallbackQueryHandler(help, pattern="^help$"))
    application.add_handler(CallbackQueryHandler(login, pattern="^login$"))
    application.add_handler(CallbackQueryHandler(logout, pattern="^logout$"))