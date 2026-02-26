def compute_score(priority, fatigued, similarity_penalty):
    score = priority

    if fatigued:
        score -= 20

    score -= similarity_penalty

    return max(min(score, 100), 0)


def classify(score):
    if score >= 70:
        return "NOW"
    elif score >= 40:
        return "LATER"
    else:
        return "NEVER"