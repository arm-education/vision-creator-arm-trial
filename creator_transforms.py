# Completed author reference for a technical feasibility trial; not learner achievement.
import lab
import numpy as np

from PIL import Image

def resize_rgb(image, size=32, method='nearest'):
    methods = {'nearest': Image.Resampling.NEAREST, 'bilinear': Image.Resampling.BILINEAR}
    return np.asarray(Image.fromarray(image).resize((size, size), methods[method]))

def brightness_view(image):
    # Pillow combines the RGB values into one brightness channel.
    return np.asarray(Image.fromarray(image).convert('L'))

def mean_brightness(image):
    # Replace this line: return the mean of brightness_view(image).
    return float(brightness_view(image).mean())

if __name__ == '__main__':
    for name in ['circle-64', 'square-64', 'colour-patch']:
        image = lab.load(name)
        small = resize_rgb(image)
        grey = brightness_view(image)
        Image.fromarray(image).save(name+'-original.png')
        Image.fromarray(small).save(name+'-resized.png')
        Image.fromarray(grey).save(name+'-grey.png')
        print(name, 'original:', image.shape, 'resized:', small.shape, 'grey:', grey.shape)
        print('Mean brightness:', mean_brightness(image))
    # Your comparison: use small = resize_rgb(image, method='bilinear').
