from pymongo import MongoClient, ASCENDING
from pymongo.errors import ConnectionFailure, DuplicateKeyError
from bson import ObjectId


class Database:
    def __init__(self):
        try:
            self.client = MongoClient(
                "mongodb://localhost:27017/",
                serverSelectionTimeoutMS=3000
            )
            self.client.server_info()

            self.db = self.client["user_management_db"]
            self.users = self.db["users"]

            self.users.create_index([("phone", ASCENDING)], unique=True)

        except ConnectionFailure:
            raise Exception("Cannot connect to MongoDB. Make sure MongoDB is running.")

    def add_user(self, user):
        try:
            self.users.insert_one(user)
            return True, "User added successfully."
        except DuplicateKeyError:
            return False, "Phone number already exists."

    def get_all_users(self):
        return list(self.users.find())

    def search_users(self, keyword):
        query = {
            "$or": [
                {"first_name": {"$regex": keyword, "$options": "i"}},
                {"last_name": {"$regex": keyword, "$options": "i"}},
                {"birth_date": {"$regex": keyword, "$options": "i"}},
                {"birth_place": {"$regex": keyword, "$options": "i"}},
                {"phone": {"$regex": keyword, "$options": "i"}},
            ]
        }
        return list(self.users.find(query))

    def update_user(self, user_id, updated_user):
        try:
            result = self.users.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": updated_user}
            )

            if result.matched_count == 0:
                return False, "User not found."

            return True, "User updated successfully."

        except DuplicateKeyError:
            return False, "Phone number already exists."

    def delete_user(self, user_id):
        result = self.users.delete_one({"_id": ObjectId(user_id)})

        if result.deleted_count == 0:
            return False, "User not found."

        return True, "User deleted successfully."