# Completed author reference for a technical feasibility trial; not learner achievement.
import lab
import numpy as np

from creator_prepare import prepare_image

def predict_label(scores):
    # Replace THIS placeholder, keeping this one function definition.
    # np.argmax(scores) gives the first position with the largest score.
    # Use that position to select from lab.LABELS, then return the label.
    return lab.LABELS[int(np.argmax(scores))]

if __name__ == '__main__':
    # Supplied scores test your label selection, not the trained model.
    for scores, expected in [([2,-1],'circle'), ([-0.2,0.7],'square'), ([0.5,0.5],'circle')]:
        assert predict_label(scores) == expected
        print('Label check passed:', scores, expected)
    # These scores are calculated by the supplied, unchanged model.
    for name in ['circle-64', 'square-64']:
        scores = lab.infer(prepare_image(lab.load(name)))
        print(name, 'actual scores:', scores.tolist(), 'prediction:', predict_label(scores))
