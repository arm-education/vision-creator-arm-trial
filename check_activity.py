"""Execute the Creator connected application and retain actual trial evidence."""
import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import zipfile

import numpy as np
import lab
import creator_application as app
from creator_prepare import prepare_image
from creator_response import respond

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
parser = argparse.ArgumentParser()
parser.add_argument('--require-github-arm', action='store_true')
parser.add_argument('--output', default='results')
parser.add_argument('--compare')
args = parser.parse_args()
out = Path(args.output).resolve()
out.mkdir(parents=True, exist_ok=True)
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
environment = {
    'execution_origin': 'GitHub-hosted runner' if os.getenv('GITHUB_ACTIONS') else 'local author preflight',
    'system': platform.system(), 'machine': platform.machine(),
    'python': sys.version, 'numpy': np.__version__,
    'pillow': importlib.metadata.version('Pillow'),
    'runner_arch': os.getenv('RUNNER_ARCH'), 'runner_os': os.getenv('RUNNER_OS'),
    'runner_image': os.getenv('ImageOS'), 'runner_image_version': os.getenv('ImageVersion'),
    'repository': os.getenv('GITHUB_REPOSITORY'), 'commit': os.getenv('GITHUB_SHA'),
    'run_id': os.getenv('GITHUB_RUN_ID'), 'run_attempt': os.getenv('GITHUB_RUN_ATTEMPT'),
    'claim': 'Native CPU execution; no Raspberry Pi, camera, energy or learner-achievement claim',
}
if platform.system() == 'Linux':
    environment['cpu'] = subprocess.check_output(['lscpu'], text=True)
(out/'environment.json').write_text(json.dumps(environment, indent=2))
checks = []
def check(name, condition):
    checks.append({'name': name, 'passed': bool(condition)})
    if not condition:
        raise AssertionError(name)

try:
    if args.require_github_arm:
        check('Native Linux ARM64 GitHub runner',
              os.getenv('GITHUB_ACTIONS') == 'true' and platform.system() == 'Linux'
              and platform.machine() in ('aarch64', 'arm64') and os.getenv('RUNNER_ARCH') == 'ARM64')
    provenance = json.loads((ROOT/'provenance.json').read_text())
    before = sha(ROOT/'model.bin')
    check('Original course model identity', before == provenance['model_sha256'])
    for r in lab.MANIFEST:
        if 'sha256' in r:
            check('Original input identity: '+r['id'], sha(ROOT/r['file']) == r['sha256'])
    patch = prepare_image(lab.load('colour-patch'))
    check('Input contract and RGB channel order', patch.shape == (3072,)
          and patch.dtype == np.float32 and np.isfinite(patch).all()
          and patch.min() >= 0 and patch.max() <= 1 and np.allclose(patch[:3], [1, 0, 0]))
    sequence = ['circle-64', 'square-64', 'missing', 'square-64', 'text-file', 'circle-64']
    rows = []
    for i, name in enumerate(sequence):
        row = app.run_application(name)
        row['occurrence'] = i + 1
        if name in ('circle-64', 'square-64'):
            row['logits'] = lab.infer(prepare_image(lab.load(name))).tolist()
            check('Finite calculated scores '+str(i+1), np.isfinite(row['logits']).all())
            expected = name.split('-')[0]
            check('Valid prediction '+str(i+1), row['prediction'] == expected and row['error'] is None)
            check('Valid response '+str(i+1), row['response'] == expected+' bin')
        else:
            check('Invalid input stops with no stale prediction '+str(i+1),
                  row['prediction'] is None and row['response'] == 'input error' and bool(row['error']))
        rows.append(row)
    check('Model weights unchanged', sha(ROOT/'model.bin') == before)
    check('Threshold boundary', respond([0.8, 0.3], True) == 'circle bin'
          and respond([0.79, 0.3], True) == 'review' and respond(None, False) == 'input error')
    original_respond = app.respond
    try:
        app.respond = lambda scores, valid: ('square bin' if int(np.argmax(scores)) == 0 else 'circle bin')
        faulty = app.run_application('circle-64')
        check('Deliberately reversed bins detected', faulty['response'] != 'circle bin')
    finally:
        app.respond = original_respond
    check('Repaired application passes again', app.run_application('circle-64')['response'] == 'circle bin')
    if args.compare:
        previous = json.loads(Path(args.compare).read_text())
        for a, b in zip(rows, previous['rows'], strict=True):
            check('Fresh-run decisions match '+str(a['occurrence']),
                  all(a[k] == b[k] for k in ['input_id','prediction','response','error','occurrence']))
            if 'logits' in a:
                check('Fresh-run scores match '+str(a['occurrence']),
                      np.allclose(a['logits'], b['logits'], rtol=1e-5, atol=1e-5))
    result = {'activity': 'CRE-06-03 / CRE-06-04 feasibility', 'reference_not_learner_work': True,
              'rows': rows, 'checks': checks, 'model_sha256': before, 'environment': environment,
              'fault_probe': faulty, 'status': 'passed'}
    (out/'results.json').write_text(json.dumps(result, indent=2))
    files = sorted(p for p in ROOT.rglob('*') if p.is_file() and
                   (p.parent == ROOT and p.suffix in ('.py','.json','.txt','.bin','.md')
                    or p.parent == ROOT/'images'))
    identities = {str(p.relative_to(ROOT)): sha(p) for p in files}
    (out/'source-hashes.json').write_text(json.dumps(identities, indent=2))
    with zipfile.ZipFile(out/'creator-project.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, p.relative_to(ROOT))
    summary = '# Creator Arm feasibility trial\n\n'
    summary += f"**PASS: {len(checks)} checks** — {environment['system']} / {environment['machine']}.\n\n"
    summary += 'Completed author reference; not learner achievement or release qualification.\n\n'
    summary += '| Input | Prediction | Response |\n|---|---|---|\n'
    for row in rows:
        summary += f"| {row['input_id']} | {row['prediction']} | {row['response']} |\n"
    summary += '\nOriginal model preserved. Reversed-bin fault detected and repaired. '
    summary += 'Runtime is native NumPy/Pillow; specified PyTorch/OpenCV route and Raspberry Pi target are not qualified.\n'
    (out/'Summary.md').write_text(summary)
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as f:
            f.write(summary)
    print(summary)
    print(json.dumps(result, indent=2))
except Exception as error:
    (out/'failure.json').write_text(json.dumps({'error':repr(error),'checks':checks,'environment':environment},indent=2))
    raise
