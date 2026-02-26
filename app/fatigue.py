from collections import defaultdict
from datetime import datetime, timedelta, timezone

now = datetime.now(timezone.utc)

user_history = defaultdict(list)


def update_user_history(user_id):
    now = datetime.utcnow()
    user_history[user_id].append(now)


def is_fatigued(user_id):
    now = datetime.utcnow()
    window = now - timedelta(minutes=10)

    recent = [t for t in user_history[user_id] if t > window]

    return len(recent) >= 5