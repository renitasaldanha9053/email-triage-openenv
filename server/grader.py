def grade_email(action, ground_truth):
    label_score = 1.0 if action.label == ground_truth["label"] else 0.0
    priority_score = 1.0 - abs(action.priority - ground_truth["priority"])
    action_score = 1.0 if action.action == ground_truth["action"] else 0.0
    return {
        "score": 0.4 * label_score + 0.3 * priority_score + 0.3 * action_score
    }