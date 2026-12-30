"""Bounded supervisor for a learner's explicitly imported Creator components."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import signal
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
MODEL = '43d776e74c7badb55fc60545c79942367a624dbb48f34d4d0271f3265530b8c8'
NAMES = ['creator_loader_initial', 'creator_loader', 'creator_transforms',
         'creator_prepare', 'creator_predict', 'creator_response', 'creator_application']
sha = lambda b: hashlib.sha256(b).hexdigest()

def validate(project):
    if project.get('format') != 'creator-arm-project/1' or project.get('model_sha256') != MODEL:
        raise ValueError('Export a code-only arm-project.json using the Creator Arm route.')
    parts = project.get('components', [])
    if not isinstance(parts, list) or [p.get('name') for p in parts] != NAMES:
        raise ValueError('Exactly the seven named components, in export order, are required.')
    for p in parts:
        source = p.get('source')
        if not isinstance(source, str) or not source.strip() or len(source.encode()) > 100000:
            raise ValueError('Missing or oversized source: ' + p['name'])
        if sha(source.encode()) != p.get('sha256'):
            raise ValueError('Source fingerprint mismatch: export your project again.')
    fingerprint = sha(''.join(p['name']+'\0'+p['source']+'\0' for p in parts).encode())
    if fingerprint != project.get('project_sha256'):
        raise ValueError('Project fingerprint mismatch: export your project again.')
    return fingerprint

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--project', default='arm-project.json')
    parser.add_argument('--output', default='results')
    parser.add_argument('--compare')
    parser.add_argument('--require-github-arm', action='store_true')
    parser.add_argument('--seconds', type=int, default=30)
    args = parser.parse_args()
    out = Path(args.output).resolve(); out.mkdir(parents=True, exist_ok=True)
    result = dict(format='creator-arm-result/1', status='error', project_sha256='',
                  model_sha256=MODEL, checks=[], rows=[], environment={
                      'system': platform.system(), 'machine': platform.machine(),
                      'python': platform.python_version(),
                      'origin': 'GitHub Actions' if os.getenv('GITHUB_ACTIONS') else 'local preflight',
                      'run_url': 'https://github.com/'+os.getenv('GITHUB_REPOSITORY','')+'/actions/runs/'+os.getenv('GITHUB_RUN_ID',''),
                      'commit': os.getenv('GITHUB_SHA'), 'attempt': os.getenv('GITHUB_RUN_ATTEMPT')})
    try:
        raw = Path(args.project).read_bytes()
        if len(raw) > 2000000: raise ValueError('Project exceeds 2 MB.')
        project = json.loads(raw)
        result['project_sha256'] = validate(project)
        (out/'arm-project.json').write_text(json.dumps(project, indent=2))
        if args.require_github_arm and not (os.getenv('GITHUB_ACTIONS') == 'true' and
                platform.system() == 'Linux' and platform.machine() in ('aarch64','arm64') and
                os.getenv('RUNNER_ARCH') == 'ARM64'):
            raise ValueError('This run is not on the required GitHub Linux Arm runner.')
        if sha((ROOT/'model.bin').read_bytes()) != MODEL: raise ValueError('Course model changed.')
        with tempfile.TemporaryDirectory(prefix='creator-') as directory:
            work = Path(directory)
            for name in ['lab.py','model.bin','manifest.json','not-an-image.txt','worker.py']:
                shutil.copy2(ROOT/name, work/name)
            shutil.copytree(ROOT/'images', work/'images')
            for p in project['components']:
                (work/(p['name']+'.py')).write_text(p['source'])
            env = {k:v for k,v in os.environ.items() if k in ('PATH','LANG','SYSTEMROOT','LD_LIBRARY_PATH')}
            env.update(OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', PYTHONUNBUFFERED='1')
            # No repository credentials or workflow environment are passed to learner code.
            with (out/'execution.log').open('wb') as log:
                proc = subprocess.Popen([sys.executable, 'worker.py'], cwd=work, env=env,
                                        stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
                try:
                    proc.wait(timeout=args.seconds)
                except subprocess.TimeoutExpired:
                    os.killpg(proc.pid, signal.SIGKILL); proc.wait()
                    result['status'] = 'timeout'
                    raise TimeoutError('Code exceeded the 30-second limit. Check loops, then re-export and rerun.')
                finally:
                    try: os.killpg(proc.pid, signal.SIGKILL)
                    except ProcessLookupError: pass
            evidence = work/'worker-result.json'
            if not evidence.exists(): raise ValueError('Code did not finish. Open execution.log, correct it and re-export.')
            if evidence.stat().st_size > 1000000: raise ValueError('Output exceeds the result limit.')
            body = json.loads(evidence.read_text())
            result.update({k:body[k] for k in ('checks','rows','status')})
            if body.get('error'): result['error'] = body['error']
            result['environment'].update(body.get('runtime', {}))
            if args.compare:
                previous = json.loads(Path(args.compare).read_text())
                same = (previous.get('status') == 'passed' and previous.get('project_sha256') == result['project_sha256']
                        and previous.get('model_sha256') == MODEL and previous.get('rows') == result['rows'])
                result['checks'].append({'name':'Clean-machine rerun reproduces the submitted project and decisions', 'passed':same})
                if not same: result['status'] = 'failed'
    except Exception as error:
        result['error'] = str(error)[:4000]
    text = json.dumps(result, indent=2, ensure_ascii=True)
    (out/'arm-result.json').write_text(text)
    # Indented JSON cannot terminate a Markdown fence or inject summary HTML.
    summary = '# Creator Arm result\n\nStatus: **'+result['status']+'**.\n\n'
    summary += 'This is execution evidence for the submitted code, not an assessment pass or Raspberry Pi performance evidence.\n\n'
    summary += 'Download this job’s artifact, or copy the JSON below into the Creator Arm results page.\n\n## Copyable result JSON\n\n'
    summary += '\n'.join('    '+line for line in text.splitlines())+'\n'
    (out/'Summary.md').write_text(summary)
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as f: f.write(summary)
    print('BEGIN CREATOR ARM RESULT\n'+text+'\nEND CREATOR ARM RESULT')
    return 0 if result['status'] == 'passed' else 1

if __name__ == '__main__': sys.exit(main())
