from pymongo import MongoClient

# Inside Docker, the MongoDB hostname is the service name "mongo",
# NOT localhost (localhost would refer to the Python container itself).
client = MongoClient("mongodb://admin:admin123@mongo:27017/?authSource=admin")
print("Ping:", client.admin.command("ping"))
print("SUCCESS: Python container can reach MongoDB container")
