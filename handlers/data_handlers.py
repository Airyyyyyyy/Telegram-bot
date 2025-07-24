from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CallbackQueryHandler, MessageHandler, filters, ConversationHandler
from states import users_collection
from states import (
    BUY_AIRTIME_PHONE, BUY_AIRTIME_NETWORK, BUY_AIRTIME_AMOUNT, BUY_DATA_PHONE,
    BUY_DATA_PLAN, ENTER_PIN, ENTER_DATA_PIN, SETUP_PIN,)
from .profile_handlers import start_pin_setup
from bson import ObjectId

async def start_buy_airtime(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.callback_query.answer()
    await update.callback_query.message.reply_text(
        "📱 Enter the phone number to recharge"
    )
    return BUY_AIRTIME_PHONE

async def receive_airtime_phone(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    phone = update.message.text.strip()
    if not phone.isdigit() or len(phone) != 11:
        await update.message.reply_text(
            "❌Invalid phone number. Please enter an 11-digit phone number."
        )
        return BUY_AIRTIME_PHONE
    
    context.user_data['airtime_phone'] = phone
    keyboard = [
        [InlineKeyboardButton("MTN", callback_data="MTN")],
        [InlineKeyboardButton("Airtel", callback_data="Airtel")],
        [InlineKeyboardButton("Glo", callback_data="Glo")],
        [InlineKeyboardButton("9mobile", callback_data="9mobile")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "📶 Select your *network provider*:",
        parse_mode='Markdown',
        reply_markup=reply_markup
    )
    return BUY_AIRTIME_NETWORK

async def airtime_network(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    selected_network = query.data
    context.user_data['airtime_network'] = selected_network


    await query.edit_message_text(
        text=f"Selected network: {selected_network}"
    )
    await query.message.reply_text(
        "💰 Enter the *amount to recharge*:",
        parse_mode='Markdown'
    )
    return BUY_AIRTIME_AMOUNT

async def receive_airtime_amount(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    amount = update.message.text.strip()
    if not amount.isdigit() or int(amount) <= 0:
        await update.message.reply_text(
            "Invalid amount.:"
        )
        return BUY_AIRTIME_AMOUNT
    context.user_data["airtime_amount"] = amount

    account_id = context.user_data.get('current_account_id')
    user = users_collection.find_one({'_id': ObjectId(account_id)})
    
    pin = user.get("transaction_pin")
    if not pin:
        context.user_data['pending_airtime'] = True
        await update.message.reply_text(
            "🔒 You need to create a transaction PIN first."
        )
        await start_pin_setup(update, context)
        return SETUP_PIN
    
    await update.message.reply_text(
        "🔒 Enter your transaction PIN."
    )
    return ENTER_PIN

async def verify_pin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    entered_pin = update.message.text.strip()
    account_id = context.user_data.get('current_account_id')

    if not account_id:
        await update.message.reply_text(
            "❌ Session expired. Please /login again."
        )
        return ConversationHandler.END

    user = users_collection.find_one({'_id': ObjectId(account_id)})

    stored_pin = user.get("transaction_pin")
    if entered_pin != stored_pin:
        await update.message.reply_text(
            "❌ PIN is incorrect. Try again:"
        )
        return ENTER_PIN

    phone = context.user_data.get('airtime_phone')
    selected_network = context.user_data.get('airtime_network')
    amount = context.user_data.get('airtime_amount')

    completed = all([
        user.get("bvn"),
        user.get("bank_name"),
        user.get("account_number")
    ])
    back_target = "full_services" if completed else "services"

    keyboard = [
        [InlineKeyboardButton("Back", callback_data=back_target)]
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
    return ConversationHandler.END

async def start_buy_data(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.callback_query.answer()
    await update.callback_query.message.reply_text(
        "📱Enter the phone number for *data purchase*:",
        parse_mode='Markdown'
    )
    return BUY_DATA_PHONE

async def receive_data_phone(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    phone = update.message.text.strip()
    if not phone.isdigit() or len(phone) != 11:
        await update.message.reply_text(
            "❌Invalid phone number. Please enter an 11-digit phone number"
        )
        return BUY_DATA_PHONE
    
    context.user_data['data_phone'] = phone
    keyboard = [
        [InlineKeyboardButton("MTN", callback_data="MTN")],
        [InlineKeyboardButton("Airtel", callback_data="Airtel")],
        [InlineKeyboardButton("Glo", callback_data="Glo")],
        [InlineKeyboardButton("9mobile", callback_data="9mobile")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "📶 Select your network provider",
        reply_markup=reply_markup
    )
    return BUY_DATA_PLAN

async def buy_data_plan(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    selected_network = query.data
    context.user_data['data_network'] = selected_network
    await query.edit_message_text(
        text=f"Selected network: {selected_network}"

    )
    await query.message.reply_text(
        "Select a data plan:\n"
        "1. 1GB - #1000\n"
        "2. 2GB - #2000\n"
        "3. 5GB - #5000\n"
        "4. 10GB - #10000\n"
        "5. 500MB - #500\n"
        )
    return BUY_DATA_PLAN

async def receive_data_plan(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    plan = update.message.text.strip()
    plan_amounts = {
        "1": ("1GB", "1000"),
        "2": ("2GB", "2000"),
        "3": ("5GB", "5000"),
        "4": ("10GB", "10000"),
        "5": ("500MB", "500"), 
    }
    if plan not in plan_amounts:
        await update.message.reply_text(
            "❌ Invalid plan selected. Please choose a valid data plan:\n\n"
            "1. 1GB - #1000\n"
            "2. 2GB - #2000\n"
            "3. 5GB - #5000\n"
            "4. 10GB - #10000\n"
            "5. 500MB - #500\n"
        )
        return BUY_DATA_PLAN
    
    plan_name, amount = plan_amounts[plan]
    context.user_data['data_plan'] = plan_name
    context.user_data['data_amount'] = amount

    account_id = context.user_data.get('current_account_id')
    user = users_collection.find_one({'_id': ObjectId(account_id)})

    stored_pin = user.get("transaction_pin")
    if not stored_pin:
        context.user_data['pending_data'] = True
        await update.message.reply_text(
            "You need to create a transaction PIN first"
        )
        await start_pin_setup(update, context)
        return SETUP_PIN

    await update.message.reply_text(
        f"💰 You selected {plan_name} for ₦{amount}.\n\n"
        "🔒Enter your transaction PIN:"
    )
    return ENTER_DATA_PIN

async def verify_data_pin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    entered_pin = update.message.text.strip()
    account_id = context.user_data.get('current_account_id')
    if not account_id:
        await update.message.reply_text(
            "❌ Session expired. Please /login again."
        )
        return ConversationHandler.END

    user = users_collection.find_one({'_id': ObjectId(account_id)})

    stored_pin = user.get("transaction_pin")
    if entered_pin != stored_pin:
        await update.message.reply_text(
            "❌ PIN is incorrect. Try again:"
        )
        return ENTER_DATA_PIN

    phone = context.user_data.get('data_phone')
    selected_network = context.user_data.get('data_network')
    plan = context.user_data.get('data_plan')
    amount = context.user_data.get('data_amount')

    completed = all([
        user.get("bvn"),
        user.get("bank_name"),
        user.get("account_number")
    ])
    back_target = "full_services" if completed else "services"

    keyboard = [
        [InlineKeyboardButton("Back", callback_data=back_target)]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        f"✅ Data purchase successful!\n\n"
        f"📱 Phone: {phone}\n"
        f"📶 Network: {selected_network}\n"
        f"📦 Plan Selected: {plan}\n"
        f"💵 Amount: ₦{amount}\n\n"
        "Thank you for using KadickMoni!\n",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )

    for key in ['data_phone', 'data_network', 'data_plan', 'data_amount']:
        context.user_data.pop(key, None)

    return ConversationHandler.END


def register_data_handlers(application):
    # These are handled by conversation handlers
    pass