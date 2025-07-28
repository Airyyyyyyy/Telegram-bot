from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import ContextTypes, CallbackQueryHandler, CommandHandler, MessageHandler, filters, ConversationHandler
from states import users_collection, EMAIL_PATTERN
from states import FIRST_NAME, LAST_NAME, PHONE, ADDRESS, STATE, LGA, REFERRAL_CODE,\
    OTP_VERIFICATION, PASSWORD, CONFIRM_PASSWORD, EMAIL, BVN, BANK_NAME, ACCOUNT_NUMBER, GENDER, DOB, CONTINUE
import re
import random
from datetime import datetime
from bson import ObjectId
from pymongo.errors import DuplicateKeyError
from keyboards import get_main_menu_keyboard
from utils import generate_otp
from nigerian_states import NIGERIAN_STATES

async def register(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.message.reply_text( 
        "📝 Let's start your registration!\n"
        "Please enter your *First Name*",
        parse_mode="Markdown"
    )
        return FIRST_NAME
    else:
        await update.message.reply_text(
        "📝 Let's start your registration!\n"
            "Please enter your *First Name*:",
            parse_mode="Markdown"
        )
    return FIRST_NAME

async def receive_first_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data['first_name'] = update.message.text
    await update.message.reply_text(
        "⌨️ Please enter your *Last Name*:",
        parse_mode='Markdown'
    )
    return LAST_NAME

async def receive_last_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data['last_name'] = update.message.text
    await update.message.reply_text(
        "📱 Enter your *Phone Number*:",
        parse_mode='Markdown'
    )
    return PHONE

async def receive_phone(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    raw_phone = update.message.text.strip()
    clean_phone = re.sub(r'\D', '', raw_phone)

    if not clean_phone.isdigit() or len(clean_phone) != 11:                              
        await update.message.reply_text(
            "⚠️ Please enter a valid phone number")
        return PHONE

    user_id = update.effective_user.id

    existing_user = users_collection.find_one({
        "user_id": user_id,
        "phone": clean_phone
    })

    if existing_user:
        await update.message.reply_text(
            "❌ This phone number is already registered.\n"
            "Please login with /login or Enter a different phone number."
        )
        return PHONE
    
    context.user_data['phone'] = clean_phone

    await update.message.reply_text(
        "🏠 Enter your *Residential Address*:",
        parse_mode='Markdown'
    )
    return ADDRESS

async def receive_address(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data['address'] = update.message.text
    states = list(NIGERIAN_STATES.keys())
    keyboard =[ 
        [InlineKeyboardButton(state, callback_data=state)] for state in states
        ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "🌍 Select your *State*:",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )
    return STATE

async def receive_state(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
   query = update.callback_query
   await query.answer()
   selected_state = query.data
   context.user_data['state'] = selected_state

   lgas = NIGERIAN_STATES[selected_state]
   keyboard =[ [InlineKeyboardButton(lga, callback_data=lga)] for lga in lgas]
   reply_markup = InlineKeyboardMarkup(keyboard)

   await query.edit_message_text(
       text="🏙️ Now Select your LGA",
       reply_markup=reply_markup,
       parse_mode='Markdown'
       )
   return LGA
   
async def receive_lga(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    selected_lga = query.data
    context.user_data['lga'] = selected_lga

    
    keyboard = [[InlineKeyboardButton("Skip Referral", callback_data="Skip Referral")]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(
    text=f"✅ Selected state: [{context.user_data['state']}]\n"
        f"✅ Selected LGA: {selected_lga}\n\n"
        f"📎 Please enter your *Referral Code* or press 'Skip Referral' ",
         reply_markup=reply_markup,
        parse_mode='Markdown'
    )
    return REFERRAL_CODE
        
async def receive_referral_code(update: Update, context:ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data['referral_code'] = update.message.text.strip()
    user_phone = context.user_data['phone']

    otp = generate_otp()
    context.user_data['otp'] = otp
    
    await update.message.reply_text(
        f"🔐 OTP sent to *{user_phone}* via SMS. Please enter it here: `{otp}` (Demo)",
    parse_mode='Markdown',
    reply_markup=ReplyKeyboardRemove()
    )
    return OTP_VERIFICATION

async def skip_referral_code(update: Update, context:ContextTypes.DEFAULT_TYPE) -> int:
    await update.callback_query.answer()

    context.user_data['referral_code'] = None

    user_phone = context.user_data['phone']
    otp = generate_otp()
    context.user_data['otp'] = otp

    await update.callback_query.message.reply_text(
        f"🔐 OTP sent to *{user_phone}* via SMS. Please enter it here: `{otp}` (Demo)",
        parse_mode='Markdown'
    )
    return OTP_VERIFICATION

async def verify_otp(update: Update, context:ContextTypes.DEFAULT_TYPE) -> int:
    user_input = update.message.text.strip()
    stored_otp = context.user_data.get('otp')

    if user_input == stored_otp:
        await update.message.reply_text(
            "✅ OTP verified!\n\n"
            "Create your password.\n"
            "Must be at least 8 characters.\n"
            "Must contain at least one special character and one number."
        )
        return PASSWORD
    else:
        await update.message.reply_text("❌ Invalid OTP. Try again.")
        return OTP_VERIFICATION

async def receive_password(update: Update, context:ContextTypes.DEFAULT_TYPE) -> int:
        password = update.message.text.strip()
        if len(password) < 8 or not re.search(r'[^a-zA-Z0-9\s]', password ) or not re.search('[0-9]', password):
            await update.message.reply_text(
                "⚠️ Password must be at least 8 characters long and include at least one special character and one number. " \
                "Please try again:",
                parse_mode='Markdown'
            )
            return PASSWORD
        context.user_data['password'] = password
        await update.message.reply_text("🔒 Please confirm your password:")
        return CONFIRM_PASSWORD

async def confirm_password(update: Update, context:ContextTypes.DEFAULT_TYPE) -> int:
        confirmed_password = update.message.text.strip()
        original_password = context.user_data.get('password', '')

        if confirmed_password != original_password:
            await update.message.reply_text("❌ Passwords do not match. Please enter your password again.")
            return PASSWORD

        # Save to database
        user_id = update.effective_user.id
        registration_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        user_doc = {
        "user_id": user_id,
        "first_name": context.user_data['first_name'],
        "last_name": context.user_data['last_name'],
        "phone": context.user_data['phone'],
        "address": context.user_data['address'],
        "state": context.user_data['state'],
        "lga": context.user_data['lga'],
        "password": context.user_data['password'],
        "referral_code": context.user_data.get('referral_code', ''),
        "email": context.user_data.get('email', ''),
        "registration_date": registration_date,
        "bvn": context.user_data.get('bvn', ''),
        "bank_name": context.user_data.get('bank_name', ''),
        "account_number": context.user_data.get('account_number', ''),
        "gender": context.user_data.get('gender', ''),
        "dob": context.user_data.get('dob', ''),
        "transaction_pin": None
        }
        try:
            users_collection.insert_one(user_doc)
            
            confirmation = (
                f"✅ *Registration Successful!* 🎉\n\n"
                f"Here are your details:\n\n"
                f"👤 **Name**: {context.user_data['last_name']} {context.user_data['first_name']}\n"
                f"📞 **Phone**: {context.user_data['phone']}\n"
                f"🏠 **Address**: {context.user_data['address']}\n"
                f"📍 **State**: {context.user_data['state']}\n"
                f"🏙️ **LGA**: {context.user_data['lga']}\n\n"
                f"Thank you for registering with KadickMoni! 💰\n"
                f"Type or click on continue to proceed."
            )
            keyboard = [
                [InlineKeyboardButton("Continue", callback_data="continue")],  
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            await update.message.reply_text(confirmation, parse_mode='Markdown', reply_markup=reply_markup)
            return CONTINUE
        
        except DuplicateKeyError:
            await update.message.reply_text(
                "❌ This user is already registered.\n"
            "Please use /login to access your account."
            )
            return ConversationHandler.END
        
        except Exception as e:
            print(f"Database error: {str(e)}")
            await update.message.reply_text(
                "⚠️ An error occurred while saving your data. Please try again.",
            parse_mode='Markdown'
            )
            return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Cancel any ongoing operation (registration/login)."""
    if update.message:
        await update.message.reply_text("❌ Operation cancelled.")
    elif update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.message.reply_text("❌ Operation cancelled.")
    
    context.user_data.clear()
    return ConversationHandler.END

async def continue_(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.callback_query:
        await update.callback_query.answer()
        keyboard = [
            [InlineKeyboardButton("Login", callback_data="login")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.callback_query.message.reply_text(
            "✅ You have now completed your registration.\n\n"
            "You have access to the following features:\n"
            "• Airtime Recharge\n"
            "• Data Recharge\n\n"
            "Click on Login to view your account.",
            reply_markup=reply_markup
        )
    else:
        keyboard = [
            [InlineKeyboardButton("Login", callback_data="login")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            "✅ You have now completed your registration.\n\n"
            "You have access to the following features:\n"
            "• Airtime Recharge\n"
            "• Data Recharge\n\n"
            "Click on Login to view your account.",
            reply_markup=reply_markup
        )
    return CONTINUE


# Second phases registration handlers
async def registration(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if 'current_account_id' not in context.user_data:
        if update.callback_query:
            await update.callback_query.answer()
            await update.callback_query.message.reply_text(
                "❌ Session expired. Please login again."
            )
        else:
            await update.message.reply_text(
                "❌ Session expired. Please login again."
            )
        return ConversationHandler.END
    
    account_id = context.user_data['current_account_id']

    user = users_collection.find_one({
        "_id": ObjectId(account_id),
        "bvn": {"$ne": None},
        "bank_name": {"$ne": None},
        "account_number": {"$ne": None}
    })
    
    if user:
        if update.callback_query:
            await update.callback_query.answer()
            await update.callback_query.message.reply_text(
                "Please enter your *Email Address*",
                parse_mode='Markdown'
            )
        return EMAIL
    else:
        await update.message.reply_text(
            "Please enter your *Email Address*",
            parse_mode='Markdown'
            )
        return EMAIL

async def receive_email(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    email = update.message.text.strip()

    if not re.match(EMAIL_PATTERN, email):
        await update.message.reply_text(
            "⚠️ Please enter a valid email address (e.g., example@domain.com):",
            parse_mode='Markdown'
        )
        return EMAIL
    context.user_data['email'] = email

    account_id = context.user_data.get('current_account_id')
    if not account_id:
        await update.message.reply_text("❌ Session expired. Please login again.")
        return ConversationHandler.END

    # Update database
    try:
        result = users_collection.update_one(
            {"_id": ObjectId(account_id)},
            {"$set": {"email": email}})
         
        if result.matched_count == 0:
            await update.message.reply_text(
                "⚠️ No user found. Please complete the first phase of registration with /register.",
                parse_mode='Markdown'
            )
            context.user_data.clear()
            return ConversationHandler.END
    
    except Exception as e:
        print(f"MongoDB Error: {str(e)}")
        await update.message.reply_text(
            "⚠️ An error occurred while saving your email. Please try again.",
            parse_mode='Markdown'
        )
        return EMAIL
    
    await update.message.reply_text(
        "🔒 Please enter your BVN (11 digits):"
    )
    return BVN

async def receive_bvn(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    bvn = update.message.text.strip()
    if not bvn.isdigit() or len(bvn) != 11:
        await update.message.reply_text(
        "⚠️ Invalid, BVN must be 11 digits. Try again:"
        )
        return BVN
    
    context.user_data['bvn'] = bvn
    await update.message.reply_text(
        "🏦 Enter your Bank Name:"
    )
    return BANK_NAME

async def receive_bank_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data['bank_name'] = update.message.text.strip()
    await update.message.reply_text(
        "💳 Please enter your *Bank Account Number* (10 digits)",
        parse_mode='Markdown'
    )
    return ACCOUNT_NUMBER

async def receive_account_number(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    acc_num = update.message.text.strip()
    if not acc_num.isdigit() or len(acc_num) < 10:
        await update.message.reply_text(
            "⚠️ Invalid account number. Minimum 10 digits. Try again:"
        )
        return ACCOUNT_NUMBER
    context.user_data['account_number'] = acc_num

    keyboard = [
        [InlineKeyboardButton("Male", callback_data="male")],
        [InlineKeyboardButton("Female", callback_data="female")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "👤 Select your Gender:",
        reply_markup=reply_markup)
    return GENDER

async def receive_gender(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    
    gender = query.data
    context.user_data['gender'] = gender.capitalize()
    
    await query.edit_message_text(
        text=f"✅ Gender selected: {context.user_data['gender']}"
    )

    await query.message.reply_text(
        "🎂 Enter Date of Birth (DD-MM-YYYY):"
    )
    return DOB

async def receive_dob(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    try:
        dob = datetime.strptime(update.message.text.strip(), "%d-%m-%Y")
        context.user_data['dob'] = dob.strftime("%d-%m-%Y")
    except ValueError:
        await update.message.reply_text("⚠️ Invalid date format. Use DD-MM-YYYY:"
        )
        return DOB
    account_id = context.user_data.get('current_account_id')
    if not account_id:
        await update.message.reply_text("❌ Session expired. Please login again.")
        return ConversationHandler.END
    
    try:
        users_collection.update_one(
            {"_id": ObjectId(account_id)},
            {"$set": {
                "bvn": context.user_data['bvn'],
                "bank_name": context.user_data['bank_name'],
                "account_number": context.user_data['account_number'],
                "gender": context.user_data['gender'],
                "dob": context.user_data['dob']
            }}
        )

        keyboard = [
            [InlineKeyboardButton("Services", callback_data="full_services")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.message.reply_text(
            "✅ Additional details saved!\n",
            reply_markup=reply_markup,
        )

    except Exception as e:
        print(f"MongoDB Error:  {str(e)}")
        await update.message.reply_text(
            "⚠️ Error saving details. Please start over."
        )

    for key in ['bvn', 'bank_name', 'account_number', 'gender', 'dob']:
        context.user_data.pop(key, None)
    return ConversationHandler.END

# def register_registration_handlers(application):
#     application.add_handler(CommandHandler("register", register))
#     application.add_handler(CallbackQueryHandler(register, pattern="^register$"))
#     application.add_handler(CommandHandler("continue", continue_))
#     application.add_handler(CallbackQueryHandler(continue_, pattern="^continue$"))
#     application.add_handler(CallbackQueryHandler(registration, pattern="^continue_registration$"))