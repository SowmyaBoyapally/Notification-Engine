import hashlib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

exact_cache = set()
message_cache = []


def exact_duplicate(user_id, dedupe_key):
    if not dedupe_key:
        return False

    hash_key = hashlib.sha256((user_id + dedupe_key).encode()).hexdigest()

    if hash_key in exact_cache:
        return True

    exact_cache.add(hash_key)
    return False


def near_duplicate(message):
    if not message_cache:
        message_cache.append(message)
        return False

    vectorizer = TfidfVectorizer().fit_transform([message] + message_cache)
    vectors = vectorizer.toarray()

    similarity = cosine_similarity([vectors[0]], vectors[1:])

    if similarity.max() > 0.85:
        return True

    message_cache.append(message)
    return False