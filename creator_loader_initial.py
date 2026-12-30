# Completed author reference for a technical feasibility trial; not learner achievement.
import lab
import numpy as np

from PIL import Image
from pathlib import Path

def read_image(input_id):
    # 1. Find the named file in the supplied list (manifest).
    record = next(r for r in lab.MANIFEST if r['id'] == input_id)
    # 2. Decode its pixels and put colours in RGB order.
    with Image.open(Path(record['file'])) as picture:
        rgb = np.asarray(picture.convert('RGB'), dtype=np.uint8)
    # 3. Keep the name beside the pixels.
    return {'input_id': input_id, 'image': rgb}

if __name__ == '__main__':
    # First run uses two different shapes and sizes.
    for name in ['circle-64', 'square-32']:
        result = read_image(name)
        image = result['image']
        print(name, 'shape:', image.shape, 'top-left RGB:', image[0, 0].tolist())
    # Your changes: try square-64 and colour-patch; also print image.dtype.
