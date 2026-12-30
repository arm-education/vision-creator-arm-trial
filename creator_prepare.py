# Completed author reference for a technical feasibility trial; not learner achievement.
import lab
import numpy as np

from creator_transforms import resize_rgb

def prepare_image(image):
    if image.ndim != 3 or image.shape[2] != 3 or image.dtype != np.uint8:
        raise ValueError('Expected an RGB image with whole-number values 0 to 255')
    small = resize_rgb(image, 32, 'nearest')
    # Replace the next line: convert small to float32, divide by 255 ONCE,
    # then use reshape(-1) to place the RGB values in one row-order list.
    return (small.astype(np.float32) / 255).reshape(-1)

if __name__ == '__main__':
    values = prepare_image(lab.load('colour-patch'))
    assert values.shape == (3072,)
    assert values.dtype == np.float32
    assert np.isfinite(values).all() and values.min() >= 0 and values.max() <= 1
    # Red at the top-left provides a known-value check, not just a range check.
    assert np.allclose(values[:3], [1, 0, 0]), 'Check channel order and divide only once'
    print('PASS: shape, type, range and first red pixel')
    print(values.shape, values.dtype, 'first six:', values[:6].tolist())
    try:
        prepare_image(np.zeros((32,32), dtype=np.uint8))
        raise AssertionError('A one-channel image should have been stopped')
    except ValueError as problem:
        print('Expected stop:', problem)
