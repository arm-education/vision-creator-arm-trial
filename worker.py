"""Run supplied components only; development cases, not protected final tests."""
import json
from pathlib import Path
import resource
import traceback

# Bound ordinary mistakes, output growth and runaway child processes.
resource.setrlimit(resource.RLIMIT_FSIZE, (2_000_000, 2_000_000))
resource.setrlimit(resource.RLIMIT_CPU, (25, 25))
resource.setrlimit(resource.RLIMIT_NOFILE, (128, 128))
result = {'status':'error','checks':[],'rows':[]}
def check(name, condition):
    result['checks'].append({'name':name,'passed':bool(condition)})

try:
    import hashlib
    import numpy as np
    import PIL
    import lab
    result['runtime'] = {'numpy':np.__version__,'pillow':PIL.__version__}
    before = hashlib.sha256(Path('model.bin').read_bytes()).hexdigest()
    for record in lab.MANIFEST:
        if record.get('sha256'):
            check('Supplied input unchanged: '+record['id'], hashlib.sha256(Path(record['file']).read_bytes()).hexdigest()==record['sha256'])
    import creator_application as app
    from creator_prepare import prepare_image
    values = prepare_image(lab.load('colour-patch'))
    check('Preparation produces 3072 finite float32 values in RGB HWC order',
          values.shape==(3072,) and values.dtype==np.float32 and np.isfinite(values).all()
          and values.min()>=0 and values.max()<=1 and np.allclose(values[:3],[1,0,0]))
    calls=[]
    original = lab.infer
    def observed(values, *args, **kwargs):
        scores = original(values, *args, **kwargs)
        calls.append(np.asarray(scores).tolist())
        return scores
    lab.infer = observed
    for name in ['circle-64','square-64','missing','square-64','text-file','circle-64']:
        calls.clear()
        row = app.run_application(name)
        if not isinstance(row,dict): raise ValueError('run_application must return a dictionary.')
        clean = {k:row.get(k) for k in ('input_id','prediction','response','error')}
        result['rows'].append(clean)
        check('Input identity retained: '+name, clean['input_id']==name)
        if name in ('circle-64','square-64'):
            expected = name.split('-')[0]
            check('Inference executed with finite two-class scores: '+name,
                  len(calls)==1 and len(calls[0])==2 and np.isfinite(calls[0]).all())
            check('Prediction and valid response: '+name,
                  clean['prediction']==expected and clean['error'] is None
                  and clean['response'] in (expected+' bin','review'))
        else:
            check('Invalid input stops before inference without stale output: '+name,
                  not calls and clean['prediction'] is None and clean['response']=='input error' and bool(clean['error']))
    check('Fixed model unchanged', hashlib.sha256(Path('model.bin').read_bytes()).hexdigest()==before)
    result['status'] = 'passed' if all(c['passed'] for c in result['checks']) else 'failed'
except Exception:
    result['error'] = traceback.format_exc()[-4000:]
finally:
    Path('worker-result.json').write_text(json.dumps(result,indent=2))
