from pymongo import MongoClient

MONGODB_URI = "mongodb+srv://abdulmaleeql:<HyWrwrkaH90DQLGi>@telegrambot.zttkoj8.mongodb.net/?retryWrites=true&w=majority&kadickmoni=Telegrambot"

# Initialize the database
client = MongoClient(MONGODB_URI)
db = client.get_database()
users_collection = db['users']