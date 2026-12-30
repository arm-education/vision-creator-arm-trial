# Completed author reference for a technical feasibility trial; not learner achievement.
import lab
import numpy as np

from creator_predict import predict_label

def respond(scores, valid, threshold=0.5):
    if not valid:
        return 'input error'
    margin = abs(float(scores[0]) - float(scores[1]))
    if margin < threshold:
        return 'review'
    # Replace the next line: use predict_label(scores) to choose
    # 'circle bin' or 'square bin'. Do not change the scores.
    return predict_label(scores) + ' bin'

if __name__ == '__main__':
    for scores in [[0.8,0.3],[0.79,0.3],[0.5,0.5],[0.3,0.8],[2,-1]]:
        print(scores, respond(scores, True))
    assert respond(None, False) == 'input error'
    print('Invalid input:', respond(None, False))
    # Choose a permitted threshold (0, 0.25, 0.5 or 1.0); rerun and explain it.
