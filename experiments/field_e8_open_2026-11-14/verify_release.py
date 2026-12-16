"""Verify payload hashes, design, independent results and negative controls offline."""
import copy, hashlib, importlib.util, json, math, subprocess, sys, tempfile, zipfile
from pathlib import Path
import analyze

ROOT=Path(__file__).resolve().parent
RAW_SHA='d377d92e65a8d45eb947551e1a85214982af901083de9623ad5a244bad059278'
RUNNER_SHA='3eadb4c74421136765b9206a491dcc7e94c9b40ae6ed28e7b8cd1f6483801cf5'
SPEC_SHA='d9b925ec3b347dcebd261d6644886de7b9f65d799bbf950abbf0d9c79809756e'

def verify_manifest(root, historical=True):
    manifest=json.loads((root/'MANIFEST.json').read_text(encoding='utf-8'))
    actual={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='MANIFEST.json'}
    analyze.check(actual==set(manifest['files']),'manifest file set mismatch')
    for name,record in manifest['files'].items():
        raw=(root/name).read_bytes()
        analyze.check(len(raw)==record['bytes'] and hashlib.sha256(raw).hexdigest()==record['sha256'],'hash/size mismatch: '+name)
    if historical:
        for name,expected in [('data/qwen_runs.jsonl',RAW_SHA),('sources/e8_vector_trace.py',RUNNER_SHA),('sources/E8_SPEC_PREREG_2026-09-01.md',SPEC_SHA)]:
            analyze.check(hashlib.sha256((root/name).read_bytes()).hexdigest()==expected,'historical anchor mismatch: '+name)
    return len(actual)

def rejected(rows,design,meta,mutate):
    sample=copy.deepcopy(rows);mutate(sample)
    try:analyze.validate(sample,design,meta)
    except (ValueError,KeyError,TypeError):return True
    raise ValueError('corrupt fixture was accepted')

def main():
    count=verify_manifest(ROOT)
    rows=analyze.read_jsonl(ROOT/'data/qwen_runs.jsonl')
    design=analyze.read_jsonl(ROOT/'data/design.jsonl')
    meta=json.loads((ROOT/'data/qwen_metadata.json').read_text())
    order=analyze.validate(rows,design,meta)
    result=analyze.analyze(rows,order)
    expected=json.loads((ROOT/'results/reanalysis.json').read_text(encoding='utf-8'))
    analyze.check(result==expected,'recomputed result differs from release result')
    reference=json.loads((ROOT/'reference/E8_FIVE_MODEL_INDEPENDENT_VALUES_2026-09-01.json').read_text())['models'][0]
    for fresh,old in [('D1','d1'),('R2','r2'),('R3','r3')]:
        got=result['metrics'][fresh]; target=reference[old]
        analyze.check(math.isclose(got['mean'],target['mean'],abs_tol=1e-10,rel_tol=0),'historical mean mismatch')
        analyze.check(all(math.isclose(a,b,abs_tol=1e-10,rel_tol=0) for a,b in zip(got['ci95'],target['ci95_literal_seed'])),'historical CI mismatch')
        analyze.check(got['negative_facts']==target['sign_counts']['negative'],'historical sign mismatch')
    # Rebuild all 840 prompts from the unmodified, hash-anchored historical code.
    spec=importlib.util.spec_from_file_location('frozen_e8',ROOT/'sources/e8_vector_trace.py')
    source=importlib.util.module_from_spec(spec);spec.loader.exec_module(source)
    analyze.check(source.build_design()==design,'exported prompts differ from historical design')
    analyze.check(source.structural_check()['pass'],'historical structural check failed')
    # Independent reference calculation retains both intermediate arms explicitly.
    lookup={(r['fact_id'],r['family'],r['stage'],r['arm']):r['margin'] for r in rows}
    for fact in result['fact_level']:
        contrasts=[]
        for fam in ['A','B']:
            c={a:lookup[(fact['fact_id'],fam,3,a)] for a in ['TT','TF','FT','FF']}
            d1=((c['FT']-c['TT'])+(c['FF']-c['TF']))/2
            d2=((c['TF']-c['TT'])+(c['FF']-c['FT']))/2
            contrasts.append((d1+d2)/2)
        analyze.check(math.isclose(fact['R3'],sum(contrasts)/2,abs_tol=1e-10,rel_tol=0),'factorial algebra mismatch')
    failures={
        'missing_row':lambda x:x.pop(),
        'duplicate_row':lambda x:x.__setitem__(1,copy.deepcopy(x[0])),
        'nonfinite':lambda x:x[0].__setitem__('lp_true',float('nan')),
        'false_margin':lambda x:x[0].__setitem__('margin',100),
        'wrong_context':lambda x:x[0].__setitem__('ctx_sha256','0'*64),
        'wrong_answer_pair':lambda x:x[0].__setitem__('correct','invented'),
        'technical_failure':lambda x:x[0].__setitem__('technical_failure','fixture'),
    }
    tests={k:rejected(rows,design,meta,v) for k,v in failures.items()}
    bad_meta=copy.deepcopy(meta);bad_meta['model']['revision']='unknown'
    try:analyze.validate(rows,design,bad_meta)
    except ValueError:tests['wrong_revision']=True
    else:raise ValueError('wrong revision accepted')
    # Synthetic controls are plumbing checks, never model observations.
    for label,sign in [('null',0),('negative_signal',-1),('reverse_signal',1)]:
        synthetic=copy.deepcopy(rows)
        for r in synthetic:
            score=sign*r['arm'].count('F')
            r['lp_true']=-20+score;r['lp_false']=-20;r['margin']=score
        control=analyze.analyze(synthetic,analyze.validate(synthetic,design,meta))
        analyze.check(control['gates']['overall']==(sign==-1),'synthetic gate mismatch: '+label)
        tests[label]=True
    # Exercise the documented command as an external process, and refusal to overwrite.
    with tempfile.TemporaryDirectory(prefix='Field_E8_',dir=ROOT.parent) as temp:
        target=Path(temp)/'result.json'
        cmd=[sys.executable,'-B',str(ROOT/'analyze.py'),'--out',str(target)]
        first=subprocess.run(cmd,capture_output=True,text=True)
        analyze.check(first.returncode==0,first.stderr)
        analyze.check(json.loads(target.read_text())==result,'CLI result mismatch')
        before=target.read_bytes()
        second=subprocess.run(cmd,capture_output=True,text=True)
        analyze.check(second.returncode!=0 and target.read_bytes()==before,'existing output was overwritten')
        tests['cli_and_no_overwrite']=True
        # Verify the manifest catches byte damage and missing files, without changing sources.
        small=Path(temp)/'manifest_fixture';small.mkdir()
        (small/'a.txt').write_bytes(b'original')
        m={'files':{'a.txt':{'bytes':8,'sha256':hashlib.sha256(b'original').hexdigest()}}}
        (small/'MANIFEST.json').write_text(json.dumps(m))
        analyze.check(verify_manifest(small,historical=False)==1,'valid fixture manifest failed')
        (small/'a.txt').write_bytes(b'modified')
        try:verify_manifest(small,historical=False)
        except ValueError:tests['manifest_tamper']=True
        else:raise ValueError('tampered payload accepted')
        (small/'extra.txt').write_bytes(b'extra')
        try:verify_manifest(small,historical=False)
        except ValueError:tests['manifest_extra_file']=True
        else:raise ValueError('undeclared payload accepted')
    print(json.dumps({'status':'PASS','manifest_files':count,'raw_rows':840,'facts':40,'historical_values':'MATCH_1e-10','prompt_design':'840_MATCH','tests':tests,'new_model_calls':0},indent=2))
    return 0

if __name__=='__main__':raise SystemExit(main())
