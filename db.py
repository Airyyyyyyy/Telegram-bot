from pymongo import MongoClient

MONGODB_URI = "mongodb+srv://abdulmaleeql:<db_password>@telegrambot.zttkoj8.mongodb.net/?retryWrites=true&w=majority&appName=Telegrambot"

# Initialize the database
client = MongoClient(MONGODB_URI)
db = client["kadickmoni"]
users_collection = db['users']