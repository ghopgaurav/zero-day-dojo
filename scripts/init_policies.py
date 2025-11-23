"""Initialize MongoDB with default RL policies"""
import pymongo
import sys

MONGO_URL = "mongodb://localhost:27017"
DB_NAME = "zeroday_dojo"

def init_policies():
    """Initialize default RL policies in MongoDB"""
    client = pymongo.MongoClient(MONGO_URL)
    db = client[DB_NAME]
    
    # Red policy
    red_policy = {
        "_id": "red_policy",
        "q_values": {
            "SQLI_LOGIN": 0.0,
            "TRAVERSAL_FILES": 0.0,
            "XSS_PROFILE": 0.0,
            "AUTH_BYPASS_ADMIN": 0.0
        },
        "epsilon": 0.2,
        "alpha": 0.5
    }
    
    # Blue policy
    blue_policy = {
        "_id": "blue_policy",
        "weights": {
            "PARAM_SQL": 1.0,
            "SANITIZE_PATH": 1.0,
            "ESCAPE_HTML": 1.0,
            "ADD_AUTH_MIDDLEWARE": 1.0
        },
        "temperature": 1.0,
        "alpha": 0.5
    }
    
    # Insert or update
    db.rl_policies.replace_one({"_id": "red_policy"}, red_policy, upsert=True)
    db.rl_policies.replace_one({"_id": "blue_policy"}, blue_policy, upsert=True)
    
    print("✅ Policies initialized successfully")
    print(f"Red Q-values: {red_policy['q_values']}")
    print(f"Blue weights: {blue_policy['weights']}")

if __name__ == "__main__":
    try:
        init_policies()
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
