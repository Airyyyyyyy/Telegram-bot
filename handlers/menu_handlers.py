from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CallbackQueryHandler
from states import users_collection
from bson import ObjectId


async def full_services(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.callback_query.answer()
    keyboard = [
        [InlineKeyboardButton("Buy Airtime", callback_data="buy_airtime")],
        [InlineKeyboardButton("Buy Data", callback_data="buy_data")],
        [InlineKeyboardButton("Pay Bills", callback_data="pay_bills")],
        [InlineKeyboardButton("Back", callback_data="back_to_login")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.callback_query.message.reply_text(
        "🔧 Please choose an option:", 
        reply_markup=reply_markup
    )

async def services(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.callback_query.answer()
    keyboard = [
        [InlineKeyboardButton("Buy Airtime", callback_data="buy_airtime")],
        [InlineKeyboardButton("Buy Data", callback_data="buy_data")],
        [InlineKeyboardButton("Other Services", callback_data="other_services")],
        [InlineKeyboardButton("Back", callback_data="back_to_login")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.callback_query.message.reply_text(
        "🔧 Please choose an option:", 
        reply_markup=reply_markup
    )

async def other_services(update: Update, context:ContextTypes.DEFAULT_TYPE) -> None:
    await update.callback_query.answer()
    account_id = context.user_data.get('current_account_id')
    
    user_data = users_collection.find_one({'_id': ObjectId(account_id)})

    if not user_data:
        await update.callback_query.message.reply_text(
            "You need to complete your registration to access other services.\n"
        )
        return
    bvn = user_data.get('bvn')
    bank_name = user_data.get('bank_name')
    account_number = user_data.get('account_number')    
    
    has_completed_second_phase = all([bvn, bank_name, account_number])

    if has_completed_second_phase:
        keyboard = [
            [InlineKeyboardButton("Back", callback_data="full_services")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.callback_query.message.reply_text(
            "✅ You've completed the second phase of registration:\n\n"
            "You can now access other services.",
            reply_markup=reply_markup
        )
    else:
        keyboard = [
            [InlineKeyboardButton("Continue", callback_data="continue_registration")],
            [InlineKeyboardButton("Back", callback_data="services")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.callback_query.message.reply_text(
            "You need to continue your registration to have access to other services\n"
            "Click on continue to proceed.",
            reply_markup=reply_markup
        )

async def back_to_login(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    account_id = context.user_data.get('current_account_id')
    if not account_id:
        await query.message.reply_text(
            "❌ No active session. Please /login again."
        )
        return
    
    user_data = users_collection.find_one({'_id': ObjectId(account_id)})

    if not user_data:
        await query.message.reply_text(
            "❌ User not found. Please login again."
        )
        return
    
    first_name = user_data.get('first_name', '')
    last_name = user_data.get('last_name', '')

    bvn = user_data.get('bvn')
    bank_name = user_data.get('bank_name')
    account_number = user_data.get('account_number')

    completed = all([bvn, bank_name, account_number])
    back_target = "full_services" if completed else "services"

    keyboard = [
            [InlineKeyboardButton("Services", callback_data=back_target)],
            [InlineKeyboardButton("My Profile", callback_data="my_profile")],
            [InlineKeyboardButton("Logout", callback_data="logout")],
        ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.message.reply_text(
            f"Welcome back, {last_name} {first_name}\n"
            "Your balance:  ₦0.00\n\n"
            "Please select an option:",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )


def register_menu_handlers(application):
    application.add_handler(CallbackQueryHandler(full_services, pattern="^full_services$"))
    application.add_handler(CallbackQueryHandler(services, pattern="^services$"))
    application.add_handler(CallbackQueryHandler(other_services, pattern="^other_services$"))
    application.add_handler(CallbackQueryHandler(back_to_login, pattern="^back_to_login$"))