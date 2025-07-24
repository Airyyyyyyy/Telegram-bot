from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CallbackQueryHandler, MessageHandler, filters, ConversationHandler
from states import users_collection
from states import ( SETUP_PIN, CONFIRM_PIN,)
from bson import ObjectId

async def show_my_profile(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    account_id = context.user_data.get('current_account_id')
    query = update.callback_query
    await query.answer()

    user_data = users_collection.find_one({'_id': ObjectId(account_id)})

    if not user_data:
        await query.message.reply_text("❌ User profile not found.")
        return
    
    first_name = user_data.get('first_name', '')
    last_name = user_data.get('last_name', '')
    phone = user_data.get('phone', '')
    email = user_data.get('email', 'Not provided')
    address = user_data.get('address', '')
    
    profile_message = (
        "👤 *Your Profile*\n\n"
        f"• **Full Name**: {last_name} {first_name}\n"
        f"• **Phone Number**: {phone}\n"
        f"• **Email**: {email if email else 'Not provided'}\n"
        f"• **Residential Address**: {address}\n"
    )
    
    keyboard = [
        [InlineKeyboardButton("Back", callback_data="back_to_login")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.message.reply_text(
        profile_message,
        parse_mode='Markdown',
        reply_markup=reply_markup
    )

async def start_pin_setup(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text(
        "Create a 4-digit transaction pin.\n"
    )
    return SETUP_PIN

async def setup_pin(update: Update, context:ContextTypes.DEFAULT_TYPE) -> int:
    pin = update.message.text.strip()
    if len(pin) != 4 or not pin.isdigit():
        await update.message.reply_text(
            "❌ PIN must be 4 digits. Try again:"
        )
        return SETUP_PIN
    context.user_data['new_pin'] = pin
    await update.message.reply_text(
        "Please confirm your transaction PIN"
    )
    return CONFIRM_PIN

async def confirm_pin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    confirmed_pin = update.message.text.strip()
    new_pin = context.user_data.get('new_pin')

    if confirmed_pin != new_pin:
        await update.message.reply_text(
            "❌ PINs do not match. Please try again:"
        )
        return SETUP_PIN
    
    account_id = context.user_data.get('current_account_id')
    try:
        users_collection.update_one(
            {"_id": ObjectId(account_id)},
            {"$set": {"transaction_pin": new_pin}}
        )
    except Exception as e:
        print(f"MongoDB Error (PIN Update): {e}")
        await update.message.reply_text("⚠️ Failed to set PIN. Please try again later.")
        return ConversationHandler.END

    await update.message.reply_text(
        "Transaction PIN set successfully!"

    )

    if context.user_data.get('pending_airtime'):
        phone = context.user_data.get('airtime_phone')
        selected_network = context.user_data.get('airtime_network')
        amount = context.user_data.get('airtime_amount')

        keyboard = [
            [InlineKeyboardButton("Back", callback_data="services")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            f"✅ Airtime purchase successful!\n\n"
            f"📱 Phone: {phone}\n"
            f"📶 Network: {selected_network}\n"
            f"💵 Amount: ₦{amount}\n\n"
            "Thank you for using KadickMoni!\n",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )

        for key in ['pending_airtime', 'airtime_phone', 'airtime_network', 'airtime_amount']:
            context.user_data.pop(key, None)
            # context.user_data.clear()
        return ConversationHandler.END
    
    elif context.user_data.get('pending_data'):
        phone = context.user_data.get('data_phone')
        selected_network = context.user_data.get('data_network')
        plan = context.user_data.get('data_plan')
        amount = context.user_data.get('data_amount')

        keyboard = [
            [InlineKeyboardButton("Back", callback_data="services")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            f"✅ Data Purchase Successfult!\n\n"
            f"📱 Phone: {phone}\n"
            f"📶 Network: {selected_network}\n"
            f"💵 Amount: ₦{amount}\n\n"
            "Thank you for using KadickMoni!\n",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
        for key in ['pending_airtime', 'airtime_phone', 'airtime_network', 'airtime_amount']:
            context.user_data.pop(key, None)
            # context.user_data.clear()
        return ConversationHandler.END

def register_profile_handlers(application):
    application.add_handler(CallbackQueryHandler(show_my_profile, pattern="^my_profile$"))