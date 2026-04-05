def compute_reward(label_score, priority_score, action_score):
    return (
        0.4 * label_score +
        0.3 * priority_score +
        0.3 * action_score
    )