import yaml
import random
from src.core.config import settings

def get_ab_test_config(user_id: int):
    try:
        with open("config/ab_test.yaml", "r") as f:
            config = yaml.safe_load(f)
        
        tests = config.get("tests", [])
        if not tests:
            return None
            
        # Determenistic choice based on user_id
        random.seed(user_id)
        weights = [t.get("weight", 0) for t in tests]
        choice = random.choices(tests, weights=weights)[0]
        return choice
    except Exception:
        return None
