import os
from dotenv import load_dotenv
from pymongo import MongoClient
from bson import ObjectId
from db import users as users_collection

load_dotenv()
TOKEN = os.environ.get('TOKEN')
MONGODB_URI = os.environ.get('MONGODB_URI')

client = MongoClient(MONGODB_URI)
db = client["kadickmoni"]
users = db['users']

# Create indexes
users_collection.create_index('user_id', unique=True)
users_collection.create_index('phone', unique=True)

# Define Conversation states
FIRST_NAME, LAST_NAME, PHONE, ADDRESS, STATE, LGA, REFERRAL_CODE, OTP_VERIFICATION, PASSWORD,\
CONFIRM_PASSWORD, CONTINUE, EMAIL, PHONE_LOGIN, PASSWORD_LOGIN, BVN, BANK_NAME, ACCOUNT_NUMBER,\
GENDER, DOB, BUY_AIRTIME_PHONE, BUY_AIRTIME_NETWORK, BUY_AIRTIME_AMOUNT, BUY_DATA_PHONE,\
BUY_DATA_PLAN, SETUP_PIN, CONFIRM_PIN, ENTER_PIN, ENTER_DATA_PIN,\
ELECTRICITY_PAYMENT_TYPE, ELECTRICITY_METER_NUMBER, ELECTRICITY_AMOUNT,\
BUY_WAEC_PIN, WAEC_PHONE_NUMBER, BET_ID, BET_AMOUNT, BUY_DSTV_PACKAGE, DSTV_SMARTCARD_NUMBER,\
BUY_GOTV_PACKAGE, GOTV_SMARTCARD_NUMBER, BUY_STARTIMES_PACKAGE,\
STARTIMES_SMARTCARD_NUMBER = range(41)

# Email validation pattern
EMAIL_PATTERN = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'