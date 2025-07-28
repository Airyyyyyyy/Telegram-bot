from telegram.ext import ConversationHandler, CommandHandler, CallbackQueryHandler, MessageHandler, filters
from states import (
    FIRST_NAME, LAST_NAME, PHONE, ADDRESS, STATE, LGA, REFERRAL_CODE, OTP_VERIFICATION, PASSWORD,
    CONFIRM_PASSWORD, EMAIL, PHONE_LOGIN, PASSWORD_LOGIN, BVN, BANK_NAME, ACCOUNT_NUMBER,
    GENDER, DOB, BUY_AIRTIME_PHONE, BUY_AIRTIME_NETWORK, BUY_AIRTIME_AMOUNT, BUY_DATA_PHONE,
    BUY_DATA_PLAN, SETUP_PIN, CONFIRM_PIN, ENTER_PIN, ENTER_DATA_PIN,
    ELECTRICITY_PAYMENT_TYPE, ELECTRICITY_METER_NUMBER, ELECTRICITY_AMOUNT,
    BUY_WAEC_PIN, WAEC_PHONE_NUMBER, BET_ID, BET_AMOUNT, BUY_DSTV_PACKAGE, DSTV_SMARTCARD_NUMBER,
    BUY_GOTV_PACKAGE, GOTV_SMARTCARD_NUMBER, BUY_STARTIMES_PACKAGE,
    STARTIMES_SMARTCARD_NUMBER, CONTINUE
)
from handlers import (auth_handlers, registration_handlers, data_handlers, bill_handlers, profile_handlers)

def get_conversation_handlers():
    # First phase registration handler
    conv_handler = ConversationHandler(
        entry_points=[
            CommandHandler("register", registration_handlers.register),
            CallbackQueryHandler(registration_handlers.register, pattern="^register$")
        ],
        states={
            FIRST_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, registration_handlers.receive_first_name)],
            LAST_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, registration_handlers.receive_last_name)],
            PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, registration_handlers.receive_phone)],
            ADDRESS: [MessageHandler(filters.TEXT & ~filters.COMMAND, registration_handlers.receive_address)],
            STATE: [CallbackQueryHandler(registration_handlers.receive_state)],
            LGA: [CallbackQueryHandler(registration_handlers.receive_lga)],
            PASSWORD: [MessageHandler(filters.TEXT & ~filters.COMMAND, registration_handlers.receive_password)],
            CONFIRM_PASSWORD: [MessageHandler(filters.TEXT & ~filters.COMMAND, registration_handlers.confirm_password)],
            REFERRAL_CODE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, registration_handlers.receive_referral_code),
                CallbackQueryHandler(registration_handlers.skip_referral_code, pattern="^Skip Referral$")
            ], 
            OTP_VERIFICATION: [MessageHandler(filters.TEXT &  ~filters.COMMAND, registration_handlers.verify_otp)],
            CONTINUE: [CallbackQueryHandler(registration_handlers.continue_, pattern="^continue$")],
        },
        fallbacks=[
            CommandHandler("login", auth_handlers.login),
            CallbackQueryHandler(auth_handlers.login, pattern="^login$"),
            CommandHandler("cancel", registration_handlers.cancel)
            ],
    )

    # Login conversation handler
    login_conv_handler = ConversationHandler(
        entry_points=[
            CommandHandler("login", auth_handlers.login),
            CallbackQueryHandler(auth_handlers.login, pattern="^login$")
        ],
        states={
            PHONE_LOGIN: [MessageHandler(filters.TEXT & ~filters.COMMAND, auth_handlers.receive_login_phone)],
            PASSWORD_LOGIN: [MessageHandler(filters.TEXT & ~filters.COMMAND, auth_handlers.receive_login_password)]
        },
        fallbacks=[CommandHandler("cancel", registration_handlers.cancel)]
    )

    # Registration phase conversation handler
    registration_conv_handler = ConversationHandler(
        entry_points=[
            CommandHandler("registration", registration_handlers.registration),
            CallbackQueryHandler(registration_handlers.registration, pattern="^continue_registration$")
        ],
        states={
            EMAIL: [MessageHandler(filters.TEXT & ~filters.COMMAND, registration_handlers.receive_email)],
            BVN: [MessageHandler(filters.TEXT & ~filters.COMMAND, registration_handlers.receive_bvn)],
            BANK_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, registration_handlers.receive_bank_name)],
            ACCOUNT_NUMBER: [MessageHandler(filters.TEXT & ~filters.COMMAND, registration_handlers.receive_account_number)],
            GENDER: [CallbackQueryHandler(registration_handlers.receive_gender, pattern="(?i)^male|female$")],
            DOB: [MessageHandler(filters.TEXT & ~filters.COMMAND, registration_handlers.receive_dob)]
        },
        fallbacks=[CommandHandler("cancel", registration_handlers.cancel)],
    )

    # Airtime purchase handler
    buy_airtime_conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(data_handlers.start_buy_airtime, pattern="^buy_airtime$")],
        states={
            BUY_AIRTIME_PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, data_handlers.receive_airtime_phone)],
            BUY_AIRTIME_NETWORK: [CallbackQueryHandler(data_handlers.airtime_network)],
            BUY_AIRTIME_AMOUNT: [MessageHandler(filters.TEXT & ~filters.COMMAND, data_handlers.receive_airtime_amount)],
            ENTER_PIN: [MessageHandler(filters.TEXT & ~filters.COMMAND, data_handlers.verify_pin)],
            SETUP_PIN: [MessageHandler(filters.TEXT & ~filters.COMMAND, profile_handlers.setup_pin)],
            CONFIRM_PIN: [MessageHandler(filters.TEXT & ~filters.COMMAND, profile_handlers.confirm_pin)]
        },
        fallbacks=[CommandHandler("cancel", registration_handlers.cancel)],
    )

    # Data purchase handler
    buy_data_conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(data_handlers.start_buy_data, pattern="^buy_data$")],
        states={
            BUY_DATA_PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, data_handlers.receive_data_phone)],
            BUY_DATA_PLAN: [
                CallbackQueryHandler(data_handlers.buy_data_plan),
                MessageHandler(filters.TEXT & ~filters.COMMAND, data_handlers.receive_data_plan)
            ],
            ENTER_DATA_PIN: [MessageHandler(filters.TEXT & ~filters.COMMAND, data_handlers.verify_data_pin)],
            SETUP_PIN: [MessageHandler(filters.TEXT & ~filters.COMMAND, profile_handlers.setup_pin)],
            CONFIRM_PIN: [MessageHandler(filters.TEXT & ~filters.COMMAND, profile_handlers.confirm_pin)]
        },
        fallbacks=[CommandHandler("cancel", registration_handlers.cancel)],
    )

    # Electricity bill handler
    electricity_conv_handler = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(
                bill_handlers.select_electricity_biller, 
                pattern="^(eko|ikeja_disco|kaduna|port_harcourt|abuja|ibadan|jos|kano|benin)_electricity$")
        ],
        states={
            ELECTRICITY_PAYMENT_TYPE: [CallbackQueryHandler(bill_handlers.receive_payment_type, pattern="^(prepaid|postpaid)$")],
            ELECTRICITY_METER_NUMBER: [MessageHandler(filters.TEXT & ~filters.COMMAND, bill_handlers.receive_meter_number)],
            ELECTRICITY_AMOUNT: [MessageHandler(filters.TEXT & ~filters.COMMAND, bill_handlers.receive_electricity_amount)]
        },
        fallbacks=[CommandHandler("Cancel", registration_handlers.cancel)]    
    )

    # Education bill handler
    education_conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(bill_handlers.buy_waec_pin, pattern="^Waec$")],
        states={
            BUY_WAEC_PIN: [
                CallbackQueryHandler(bill_handlers.buy_waec_pin),
                MessageHandler(filters.TEXT & ~filters.COMMAND, bill_handlers.receive_waec_pin)
            ],
            WAEC_PHONE_NUMBER: [MessageHandler(filters.TEXT & ~filters.COMMAND, bill_handlers.receive_waec_phone)]
        },
        fallbacks=[CommandHandler("Cancel", registration_handlers.cancel)]
    )

    # Betting bill handler
    bet_conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(bill_handlers.select_betting_biller, pattern="^(1xbet|bet9ja|betking|betway)$")],
        states={
            BET_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, bill_handlers.receive_bet_id)],
            BET_AMOUNT: [MessageHandler(filters.TEXT & ~filters.COMMAND, bill_handlers.receive_bet_amount)]
        },
        fallbacks=[CommandHandler("cancel", registration_handlers.cancel)]
    )

    # DSTV bill handler
    dstv_conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(bill_handlers.select_dstv_package, pattern="^Dstv$")],
        states={
            BUY_DSTV_PACKAGE: [MessageHandler(filters.TEXT & ~filters.COMMAND, bill_handlers.receive_dstv_package)],
            DSTV_SMARTCARD_NUMBER: [MessageHandler(filters.TEXT & ~filters.COMMAND, bill_handlers.receive_smartcard_number)]
        },
        fallbacks=[CommandHandler("cancel", registration_handlers.cancel)]
    )

    # GOTV bill handler
    gotv_conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(bill_handlers.select_gotv_package, pattern="^GOtv$")],
        states={
            BUY_GOTV_PACKAGE: [MessageHandler(filters.TEXT & ~filters.COMMAND, bill_handlers.receive_gotv_package)],
            GOTV_SMARTCARD_NUMBER: [MessageHandler(filters.TEXT & ~filters.COMMAND, bill_handlers.receive_gotv_smartcard_number)]
        },
        fallbacks=[CommandHandler("cancel", registration_handlers.cancel)]
    )

    # Startimes bill handler
    startimes_conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(bill_handlers.select_startimes_package, pattern="^Startimes$")],
        states={
            BUY_STARTIMES_PACKAGE: [MessageHandler(filters.TEXT & ~filters.COMMAND, bill_handlers.receive_startimes_package)],
            STARTIMES_SMARTCARD_NUMBER: [MessageHandler(filters.TEXT & ~filters.COMMAND, bill_handlers.receive_start_smartcard_number)]
        },
        fallbacks=[CommandHandler("cancel", registration_handlers.cancel)]
    )

    return [
        conv_handler,
        login_conv_handler,
        registration_conv_handler,
        buy_airtime_conv_handler,
        buy_data_conv_handler,
        electricity_conv_handler,
        education_conv_handler,
        bet_conv_handler,
        dstv_conv_handler,
        gotv_conv_handler,
        startimes_conv_handler
    ]