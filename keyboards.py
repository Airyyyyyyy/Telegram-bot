from telegram import InlineKeyboardButton, InlineKeyboardMarkup

def get_main_menu_keyboard():
    keyboard = [
        [InlineKeyboardButton("Register", callback_data="register")],
        [InlineKeyboardButton("Login", callback_data="login")],
    ]
    return InlineKeyboardMarkup(keyboard)

def get_services_keyboard(is_full=False):
    if is_full:
        keyboard = [
            [InlineKeyboardButton("Buy Airtime", callback_data="buy_airtime")],
            [InlineKeyboardButton("Buy Data", callback_data="buy_data")],
            [InlineKeyboardButton("Pay Bills", callback_data="pay_bills")],
            [InlineKeyboardButton("Back", callback_data="back_to_login")]
        ]
    else:
        keyboard = [
            [InlineKeyboardButton("Buy Airtime", callback_data="buy_airtime")],
            [InlineKeyboardButton("Buy Data", callback_data="buy_data")],
            [InlineKeyboardButton("Other Services", callback_data="other_services")],
            [InlineKeyboardButton("Back", callback_data="back_to_login")]
        ]
    return InlineKeyboardMarkup(keyboard)

def get_profile_keyboard():
    keyboard = [
        [InlineKeyboardButton("Back", callback_data="back_to_login")]
    ]
    return InlineKeyboardMarkup(keyboard)