import random
import re
from datetime import datetime

def generate_otp():
    return str(random.randint(100000, 999999))

def validate_phone(phone):
    clean_phone = re.sub(r'\D', '', phone)
    return clean_phone if len(clean_phone) == 11 and clean_phone.isdigit() else None

def validate_password(password):
    return (
        len(password) >= 8 and 
        re.search(r'[^a-zA-Z0-9\s]', password) and 
        re.search(r'[0-9]', password)
    )

def format_user_details(user_data):
    return (
        f"👤 *Your Profile*\n\n"
        f"• **Full Name**: {user_data.get('last_name', '')} {user_data.get('first_name', '')}\n"
        f"• **Phone Number**: {user_data.get('phone', '')}\n"
        f"• **Email**: {user_data.get('email', 'Not provided')}\n"
        f"• **Residential Address**: {user_data.get('address', '')}\n"
    )