from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CallbackQueryHandler, ConversationHandler
from states import (
    ELECTRICITY_PAYMENT_TYPE, ELECTRICITY_METER_NUMBER,
    ELECTRICITY_AMOUNT, BUY_WAEC_PIN, WAEC_PHONE_NUMBER, BET_ID, BET_AMOUNT,
    BUY_DSTV_PACKAGE, DSTV_SMARTCARD_NUMBER, BUY_GOTV_PACKAGE, GOTV_SMARTCARD_NUMBER,
    BUY_STARTIMES_PACKAGE, STARTIMES_SMARTCARD_NUMBER
)

async def pay_bills(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.callback_query.answer()
    keyboard = [
        [InlineKeyboardButton("Electricity", callback_data="electricity")],
        [InlineKeyboardButton("Cable TV", callback_data="cable_tv")],
        [InlineKeyboardButton("Education", callback_data="education")],
        [InlineKeyboardButton("Betting", callback_data="betting")],
        [InlineKeyboardButton("Back", callback_data="full_services"),]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.callback_query.message.reply_text(
        "💡 Please select a Bill payment",
        reply_markup=reply_markup
    )

async def start_buy_electricity(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.callback_query.answer()
    keyboard = [
        [InlineKeyboardButton("Eko Electric", callback_data="eko_electricity")],
        [InlineKeyboardButton("Ikeja Disco Electric", callback_data="ikeja_disco_electricity")],
        [InlineKeyboardButton("Kaduna Electric", callback_data="kaduna_electricity")],
        [InlineKeyboardButton("Port Harcourt Electric", callback_data="port_harcourt_electricity")],
        [InlineKeyboardButton("Abuja Electric", callback_data="abuja_electricity")],
        [InlineKeyboardButton("Ibadan Disco Electric", callback_data="ibadan_electricity")],
        [InlineKeyboardButton("JOS Electricity Distribution", callback_data="jos_electricity")],
        [InlineKeyboardButton("Kano Electricity Distribution", callback_data="kano_electricity")],
        [InlineKeyboardButton("Benin Electricity Distribution", callback_data="benin_electricity")],
        [InlineKeyboardButton("Back", callback_data="pay_bills")],
        ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.callback_query.message.reply_text(
        "Please select a *Biller*",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )

async def select_electricity_biller(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()

    biller = query.data
    context.user_data['electricity_biller'] = biller

    biller_names = {
        "eko_electricity": "Eko Electric",
        "ikeja_disco_electricity": "Ikeja Disco Electric",
        "kaduna_electricity": "Kaduna Electric",
        "port_harcourt_electricity": "Port Harcourt Electric",
        "abuja_electricity": "Abuja Electric",
        "ibadan_electricity": "Ibadan Disco Electric",
        "jos_electricity": "JOS Electricity Distribution",
        "kano_electricity": "Kano Electricity Distribution",
        "benin_electricity": "Benin Electricity Distribution"
        }
    
    context.user_data['biller_name'] = biller_names.get(biller, biller)

    keyboard = [
        [InlineKeyboardButton("Prepaid", callback_data="prepaid")],
        [InlineKeyboardButton("Postpaid", callback_data="postpaid")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(
        text=f"Selected biller: *{context.user_data['biller_name']}*\n\n"
              "Please select a payment type",
              parse_mode='Markdown',
              reply_markup=reply_markup
    )
    return ELECTRICITY_PAYMENT_TYPE

async def receive_payment_type(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()

    payment_type = query.data
    context.user_data['payment_type'] = payment_type.capitalize()

    await query.edit_message_text(
        "Please enter your *Meter Number*:",
        parse_mode='Markdown'
    )
    return ELECTRICITY_METER_NUMBER

async def receive_meter_number(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    meter_number = update.message.text.strip()

    if not meter_number.isdigit() or len(meter_number) < 6:
        await update.message.reply_text("❌ Invalid meter number. Please enter a valid meter number:")
        return ELECTRICITY_METER_NUMBER
    
    context.user_data['meter_number'] = meter_number

    await update.message.reply_text(
        "Please enter the *Amount*:",
        parse_mode='Markdown'
    )
    return ELECTRICITY_AMOUNT

async def receive_electricity_amount(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    amount = update.message.text.strip()
    if not amount.isdigit() or int(amount) <= 0:
        await update.message.reply_text(
            "❌ Invalid Amount."
        )
        return ELECTRICITY_AMOUNT

    meter_number = context.user_data.get('meter_number', '')

    success_message = (
        f"✅ *Electricity Payment Successful!*\n\n"
        f"• Biller: {context.user_data['biller_name']}\n"
        f"• Payment Type: {context.user_data['payment_type']}\n"
        f"• Meter Number: {meter_number}\n"
        f"• Amount Paid: ₦{amount}\n\n"    
        "Thank you for using KadickMoni!"
        )
    
    keyboard = [
        [InlineKeyboardButton("Back", callback_data="full_services")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        success_message,
        parse_mode='Markdown',
        reply_markup=reply_markup
    )

    context.user_data.pop('electricity_biller', None)
    context.user_data.pop('biller_name', None)
    context.user_data.pop('payment_type', None)
    context.user_data.pop('meter_number', None)
    context.user_data.pop('amount', None)
    
    return ConversationHandler.END


async def start_buy_cable_tv(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.callback_query.answer()
    keyboard = [
        [InlineKeyboardButton("DSTV", callback_data="Dstv")],
        [InlineKeyboardButton("GOTV", callback_data="GOtv")],
        [InlineKeyboardButton("Startimes", callback_data="Startimes")],
        [InlineKeyboardButton("Back", callback_data="pay_bills")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.callback_query.message.reply_text(
        "Please select a biller",
        reply_markup=reply_markup
    )

async def select_dstv_package(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()

    selected_package = query.data
    context.user_data['dstv_biller'] = selected_package
    await query.edit_message_text(
        text=f"Selected Package: {selected_package}"
    )

    await query.message.reply_text(
        "Select a package:\n"
        "1. DSTV Access - #2000\n"
        "2. DSTV Family - #4000\n"
        "3. DSTV Compact - #19000\n"
        "4. DSTV Compact Plus - #30000\n"
        "5. DSTV Premium - #44500\n"
    )
    return BUY_DSTV_PACKAGE

async def receive_dstv_package(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    plan = update.message.text.strip()
    plan_package = {
        "1": ("DSTV Access", "2000"),
        "2": ("DSTV Family", "4000"),
        "3": ("DSTV Compact", "19000"),
        "4": ("DSTV Compact Plus", "30000"),
        "5": ("DSTV Premium", "44500"),
    }
    if plan not in plan_package:
        await update.message.reply_text(
        "Invalid Package selected. Please choose a valid package:\n\n"
        "1. DSTV Access - #2000\n"
        "2. DSTV Family - #4000\n"
        "3. DSTV Compact - #19000\n"
        "4. DSTV Compact Plus - #30000\n"
        "5. DSTV Premium - #44500\n"
        )
        return BUY_DSTV_PACKAGE
    plan_name, amount = plan_package[plan]
    context.user_data['dstv_package'] = plan_name
    context.user_data['dstv_amount'] = amount

    await update.message.reply_text(
        "Enter your *SMARTCARD NUMBER*:",
        parse_mode='Markdown'
    )
    return DSTV_SMARTCARD_NUMBER

async def receive_smartcard_number(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    snumber = update.message.text.strip()
    if not snumber.isdigit or len(snumber) != 10:
        await update.message.reply_text(
            "❌ Invalid smartcard number. "
        )
        return DSTV_SMARTCARD_NUMBER
    
    context.user_data['dstv_snumber'] = snumber

    keyboard = [
        [InlineKeyboardButton("Back", callback_data="full_services")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        f"✅ Cable TV Top Up Purchase\n\n"
        f"• Biller: {context.user_data['dstv_biller']}\n"
        f"• Package: {context.user_data['dstv_package']}\n"
        f"• Amount: {context.user_data['dstv_amount']}\n"
        f"• Smartcard Number: {snumber}\n\n"
        "Thank You for using KadickMoni",
        reply_markup=reply_markup
    )
    # context.user_data.clear()
    return ConversationHandler.END


async def select_gotv_package(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()

    selected_package = query.data
    context.user_data['gotv_biller'] = selected_package
    await query.edit_message_text(
        text=f"Selected Package: {selected_package}"
    )
    await query.message.reply_text(
        "Select a package\n"
        "1. GOTV Jinja - #3900\n"
        "2. GOTV Jolli - #5800\n"
        "3. GOTV Max - #8500\n"
        "4. GOTV Supa - #11400\n"
        "5. GOTV Supa Plus - #12500\n"
    )
    return BUY_GOTV_PACKAGE

async def receive_gotv_package(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    plan = update.message.text.strip()
    plan_package = {
        "1": ("GOTV Jinja", "3900"),
        "2": ("GOTV Jolli", "5800"),
        "3": ("GOTV Max", "8500"),
        "4": ("GOTV Supa", "11400"),
        "5": ("GOTV Supa Plus", "12500"),
    }
    if plan not in plan_package:
        await update.message.reply_text(
        "Invalid Package selected. Please choose a valid package\n"
        "1. GOTV Jinja - #3900\n"
        "2. GOTV Jolli - #5800\n"
        "3. GOTV Max - #8500\n"
        "4. GOTV Supa - #11400\n"
        "5. GOTV Supa Plus - #12500\n"
        )
        return BUY_GOTV_PACKAGE
    
    plan_name, amount = plan_package[plan]
    context.user_data['gotv_package'] = plan_name
    context.user_data['gotv_amount'] = amount

    await update.message.reply_text(
        "Enter your *SMARTCARD NUMBER*:",
        parse_mode='Markdown'
    )
    return GOTV_SMARTCARD_NUMBER

async def receive_gotv_smartcard_number(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    snumber = update.message.text.strip()
    if not snumber.isdigit or len(snumber) != 10:
        await update.message.reply_text(
            "❌ Invalid smartcard number. "
        )
        return GOTV_SMARTCARD_NUMBER
    
    context.user_data['gotv_snumber'] = snumber

    keyboard = [
        [InlineKeyboardButton("Back", callback_data="full_services")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        f"✅ Cable TV Top Up Purchase\n\n"
        f"• Biller: {context.user_data['gotv_biller']}\n"
        f"• Package: {context.user_data['gotv_package']}\n"
        f"• Amount: {context.user_data['gotv_amount']}\n"
        f"• Smartcard Number: {snumber}\n\n"
        "Thank You for using KadickMoni",
        reply_markup=reply_markup
    )
    # context.user_data.clear()
    return ConversationHandler.END



async def select_startimes_package(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    selected_package = query.data
    context.user_data['start_biller'] = selected_package
    await query.edit_message_text(
        text=f"Selected Package: {selected_package}"
    ) 
    await query.message.reply_text(
        "Select a package\n"
        "1. Basic Dish (Monthly) - #4700\n"
        "2. Basic Dish (Weekly) - #1550\n"
        "3. Classic Dish (Monthly) - #6800\n"
        "4. Classic Dish (Weekly) - #2300\n"
        "5. Global Dish (Monthly) - #19000\n"
        "6. Global Dish (Weekly) - #6500\n"
    )
    return BUY_STARTIMES_PACKAGE

async def receive_startimes_package(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    plan = update.message.text.strip()
    plan_package = {
        "1": ("Basic Dish (Monthly)", "4700"),
        "2": ("Basic Dish (Weekly)", "1550"),
        "3": ("Classic Dish (Monthly)", "6800"),
        "4": ("Classic Dish (Weekly)", "2300"),
        "5": ("Global Dish (Monthly)", "19000"),
        "6": ("Global Dish (Weekly)", "6500"),
    }
    if plan not in plan_package:
        await update.message.reply_text(
        "Invalid Package selected. Please choose a valid package\n"
        "1. Basic Dish (Monthly) - #4700\n"
        "2. Basic Dish (Weekly) - #1550\n"
        "3. Classic Dish (Monthly) - #6800\n"
        "4. Classic Dish (Weekly) - #2300\n"
        "5. Global Dish (Monthly) - #19000\n"
        "6. Global Dish (Weekly) - #6500\n"
        )
        return BUY_STARTIMES_PACKAGE
    
    plan_name, amount = plan_package[plan]
    context.user_data['start_package'] = plan_name
    context.user_data['start_amount'] = amount

    await update.message.reply_text(
        "Enter your *SMARTCARD NUMBER*:",
        parse_mode='Markdown'
    )
    return STARTIMES_SMARTCARD_NUMBER

async def receive_start_smartcard_number(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    snumber = update.message.text.strip()
    if not snumber.isdigit or len(snumber) != 10:
        await update.message.reply_text(
            "❌ Invalid smartcard number. "
        )
        return STARTIMES_SMARTCARD_NUMBER
    
    context.user_data['start_snumber'] = snumber

    keyboard = [
        [InlineKeyboardButton("Back", callback_data="full_services")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        f"✅ Cable TV Top Up Purchase\n\n"
        f"• Biller: {context.user_data['start_biller']}\n"
        f"• Package: {context.user_data['start_package']}\n"
        f"• Amount: {context.user_data['start_amount']}\n"
        f"• Smartcard Number: {snumber}\n\n"
        "Thank You for using KadickMoni",
        reply_markup=reply_markup
    )
    # context.user_data.clear()
    return ConversationHandler.END



async def start_education(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.callback_query.answer()
    keyboard = [
        [InlineKeyboardButton("WAEC", callback_data="Waec")],
        [InlineKeyboardButton("Back", callback_data="pay_bills")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.callback_query.message.reply_text(
        "Please select a biller",
        reply_markup=reply_markup
    )

async def buy_waec_pin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    selected_biller = query.data
    context.user_data['waec_pin'] = selected_biller
    await query.edit_message_text(
        text=f"Selected Biller: {selected_biller}"
    )
    await query.message.reply_text(
        "Select a package:\n"
        "1. WAEC Scratch 1 PIN - #1850\n"
        "2. WAEC Scratch 2 PIN - #3700\n"
        "3. WAEC Scratch 3 PIN - #5550\n"
        "4. WAEC Scratch 4 PIN - #7400\n"
        "5. WAEC Scratch 5 PIN - #9250\n"
        "6. WAEC Scratch 6 PIN - #11100\n"
    )
    return BUY_WAEC_PIN

async def receive_waec_pin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    plan = update.message.text.strip()
    plan_package = {
        "1": ("WAEC Scratch 1 PIN", "1850"),
        "2": ("WAEC Scratch 2 PIN", "3700"),
        "3": ("WAEC Scratch 3 PIN", "5550"),
        "4": ("WAEC Scratch 4 PIN", "7400"),
        "5": ("WAEC Scratch 5 PIN", "9250"),
        "6": ("WAEC Scratch 6 PIN", "11100"),
    }
    if plan not in plan_package:
        await update.message.reply_text(
            "Invalid package selected. Please choose a valid package:\n\n"
            "1. WAEC Scratch 1 PIN - #1850\n"
            "2. WAEC Scratch 2 PIN - #3700\n"
            "3. WAEC Scratch 3 PIN - #5550\n"
            "4. WAEC Scratch 4 PIN - #7400\n"
            "5. WAEC Scratch 5 PIN - #9250\n"
            "6. WAEC Scratch 6 PIN - #11100\n"   
        )
        return BUY_WAEC_PIN
    
    plan_name, amount = plan_package[plan]
    context.user_data['waec_package'] = plan_name
    context.user_data['waec_amount'] = amount

    await update.message.reply_text(
        "📱 Please enter the phone number to receive the WAEC PIN:"
    )
    return WAEC_PHONE_NUMBER

async def receive_waec_phone(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    phone = update.message.text.strip()
    if not phone.isdigit() or len(phone) != 11:
        await update.message.reply_text("❌ Invalid phone number. Please enter an 11-digit phone number.")
        return WAEC_PHONE_NUMBER
    
    context.user_data['waec_phone'] = phone

    keyboard = [
        [InlineKeyboardButton("Back", callback_data="full_services")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        f"✅ WAEC PIN Purchase:\n\n"
        f"📦 Package: {context.user_data['waec_package']}\n"
        f"💵 Amount: ₦{context.user_data['waec_amount']}\n"
        f"📱 Phone: {phone}\n\n"
        "Thank you for using KadickMoni!",
        reply_markup=reply_markup
    )

    # context.user_data.clear()
    return ConversationHandler.END



async def start_betting(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.callback_query.answer()
    keyboard = [
        [InlineKeyboardButton("1XBET", callback_data="1xbet")],
        [InlineKeyboardButton("Bet9ja", callback_data="bet9ja")],
        [InlineKeyboardButton("Betking", callback_data="betking")],
        [InlineKeyboardButton("Betway", callback_data="betway")],
        [InlineKeyboardButton("Back", callback_data="pay_bills")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.callback_query.message.reply_text(
        "Please select a biller",
        reply_markup=reply_markup
    )

async def select_betting_biller(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    biller = query.data
    context.user_data['betting_biller'] = biller
    
    biller_names = {
        "1xbet": "1XBET",
        "bet9ja": "Bet9ja",
        "betking": "BetKing",
        "betway": "Betway"
    }
    context.user_data['biller_name'] = biller_names.get(biller, biller)

    await query.edit_message_text(
        text=f"Selected biller: *{context.user_data['biller_name']}*\n\n"
             "Please enter your *Customer ID*:",
        parse_mode='Markdown'
    )
    return BET_ID

async def receive_bet_id(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    customer_id = update.message.text.strip()
    if not customer_id.isdigit() or len(customer_id) < 10:
        await update.message.reply_text(
            "❌ Invalid customer ID. Try Again"
        )
        return BET_ID      

    context.user_data['bet_id'] = customer_id

    await update.message.reply_text(
        "💰 Please enter the *Amount* to recharge:",
        parse_mode='Markdown'
    )
    return BET_AMOUNT

async def receive_bet_amount(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    amount = update.message.text.strip()
    if not amount.isdigit() or int(amount) <= 0:
        await update.message.reply_text(
            "❌ Invalid amount. Please try again:"
        )
        return BET_AMOUNT
    
    context.user_data['bet_amount'] = amount
    biller_name = context.user_data.get('biller_name', 'betting service')
    customer_id = context.user_data.get('bet_id', '')

    keyboard = [
        [InlineKeyboardButton("Back", callback_data="full_services")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        f"✅ BET Recharge Successful for {biller_name}!\n\n"
        f"• Customer ID: {customer_id}\n"
        f"• Amount: ₦{amount}\n\n"
        "Thank you for using KadickMoni!",
        reply_markup=reply_markup
        )
    return ConversationHandler.END


def register_bill_handlers(application):
    application.add_handler(CallbackQueryHandler(pay_bills, pattern="^pay_bills$"))
    application.add_handler(CallbackQueryHandler(start_buy_electricity, pattern="^electricity$"))
    application.add_handler(CallbackQueryHandler(start_buy_cable_tv, pattern="^cable_tv$"))
    application.add_handler(CallbackQueryHandler(start_education, pattern="^education$"))
    application.add_handler(CallbackQueryHandler(start_betting, pattern="^betting$"))