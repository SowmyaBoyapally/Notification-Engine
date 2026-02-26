import json

def load_rules():
    with open("rules.json", "r") as f:
        return json.load(f)

def get_event_rule(event_type):
    rules = load_rules()
    return rules.get("event_type_rules", {}).get(event_type, {})