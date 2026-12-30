# Completed author reference for a technical feasibility trial; not learner achievement.
import lab
import numpy as np

from creator_loader import safe_read
from creator_prepare import prepare_image
from creator_predict import predict_label
from creator_response import respond

def run_application(input_id):
    loaded = safe_read(input_id)
    if loaded['error'] is not None:
        return {'input_id': input_id, 'prediction': None,
                'response': 'input error', 'error': loaded['error']}
    # Connect these stages using YOUR functions above:
    # image -> prepared values -> lab.infer(values) -> scores
    # scores -> prediction; scores and valid=True -> response
    # Return a dictionary with input_id, prediction, response and error=None.
    values = prepare_image(loaded['image'])
    scores = lab.infer(values)
    return {'input_id': input_id, 'prediction': predict_label(scores),
            'response': respond(scores, True), 'error': None}

if __name__ == '__main__':
    # This named selector is the small application's text interface.
    selected_input = 'circle-64'
    print('Selected:', run_application(selected_input))
    rows = [run_application(name) for name in ['circle-64','square-64','missing']]
    for row in rows:
        print(row)
    lab.save_json('creator-system.json', rows)
