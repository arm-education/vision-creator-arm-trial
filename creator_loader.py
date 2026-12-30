# Completed author reference for a technical feasibility trial; not learner achievement.
import lab
import numpy as np

from creator_loader_initial import read_image
from PIL import UnidentifiedImageError

def safe_read(input_id):
    try:
        result = read_image(input_id)
        result['error'] = None
        return result
    except (FileNotFoundError, UnidentifiedImageError, StopIteration) as problem:
        # Replace the next line. Return a NEW dictionary with:
        # input_id, image=None, error=a useful message, prediction=None.
        return {'input_id': input_id, 'image': None, 'error': type(problem).__name__, 'prediction': None}

if __name__ == '__main__':
    for name in ['circle-32', 'circle-64', 'missing', 'text-file', 'square-64']:
        result = safe_read(name)
        if result['error'] is not None:
            assert result['image'] is None and result.get('prediction') is None
            print(name, 'STOP:', result['error'], 'prediction:', result.get('prediction'))
        else:
            print(name, result['image'].shape, 'read successfully')
