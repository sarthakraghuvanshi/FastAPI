from pymongo import MongoClient
from urllib.parse import quote_plus

username =  "your_username"
password = "your_password"
encoded_username = quote_plus(username)
encoded_password = quote_plus(password)



client  = MongoClient( f"mongodb+srv://{encoded_username}:{encoded_password}@cluster0.sv5leza.mongodb.net/?appName=Cluster0")

db = client.todo_app_db
collection = db["todo_app_collection"]