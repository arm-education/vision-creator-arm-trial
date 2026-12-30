"""Native feasibility adapter: original course loading, preparation and inference.
No training or device-performance claim. Environment is recorded by the test harness.
"""
import numpy as np
from PIL import Image
from pathlib import Path
import json, hashlib, time, sys, platform

LABELS = ['circle', 'square']
ROOT = Path(__file__).parent
MANIFEST = json.loads((ROOT / 'manifest.json').read_text())

def fingerprint(data):
    return hashlib.sha256(data).hexdigest()

def load(input_id):
    """Read a supplied file as RGB. Raise a named error, never reuse old data."""
    records = {r['id']: r for r in MANIFEST}
    if input_id not in records:
        raise ValueError('INPUT_UNKNOWN: choose an ID from manifest.json')
    record = records[input_id]
    path = ROOT / record['file']
    if not path.is_file():
        raise FileNotFoundError('INPUT_MISSING: ' + input_id)
    if path.suffix.lower() != '.png':
        raise ValueError('INPUT_FORMAT: expected a PNG image')
    return np.asarray(Image.open(path).convert('RGB'), dtype=np.uint8)

def prepare(image, method='nearest', brightness=1.0):
    """Reference adapter. Learners implement their own where the task requires it."""
    if image.ndim != 3 or image.shape[2] != 3 or image.dtype != np.uint8:
        raise ValueError('IMAGE_CONTRACT: expected RGB uint8 HWC')
    if method not in ['nearest', 'bilinear'] or brightness not in [0.5, 1.0, 1.5]:
        raise ValueError('PREPARATION_SETTING: select nearest/bilinear and 0.5/1/1.5 brightness')
    a = np.clip(image.astype(np.float32)*brightness,0,255).astype(np.uint8)
    mode = Image.Resampling.NEAREST if method == 'nearest' else Image.Resampling.BILINEAR
    return np.asarray(Image.fromarray(a).resize((32,32),mode),dtype=np.float32).reshape(-1)/255

def parameters(path='model.bin'):
    a=np.frombuffer((ROOT/path).read_bytes(),dtype='<f4').copy()
    if a.size != 3072*16+16+16*2+2:
        raise ValueError('MODEL_SIZE: checkpoint has unexpected parameter count')
    return [a[:49152].reshape(3072,16),a[49152:49168],a[49168:49200].reshape(16,2),a[49200:]]

def parameter_bytes(params):
    return np.concatenate([p.ravel() for p in params]).astype('<f4').tobytes()

def infer(values, params=None):
    x=np.asarray(values)
    if x.shape != (3072,) or not np.isfinite(x).all() or x.min()<0 or x.max()>1:
        raise ValueError('MODEL_INPUT: expected 3072 finite RGB HWC values in [0,1]')
    w,b,v,c=parameters() if params is None else params
    return np.maximum(x.astype(np.float32)@w+b,0)@v+c


def save_json(name,data):
    if Path(name).name != name or not name.endswith('.json'):
        raise ValueError('Use a simple JSON filename')
    (ROOT/name).write_text(json.dumps(data,indent=2))
