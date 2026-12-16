"""Independent E8 arithmetic and fail-closed validation. Python 3.10+ stdlib.
No models, network, APIs, or automatic execution of the historical runner.
"""
import argparse, hashlib, json, math, random, statistics
from pathlib import Path

MODEL='Qwen/Qwen2.5-7B-Instruct'
REVISION='a09a35458c702b33eeacc393d103063234e8bc28'
SEED=20260901
REPS=10000

def check(ok, message):
    if not ok: raise ValueError(message)

def canonical(value):
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest().upper()

def read_jsonl(path):
    return [json.loads(x) for x in path.read_text(encoding='utf-8').splitlines() if x.strip()]

def validate(rows, design, metadata):
    check(metadata['model']['id']==MODEL and metadata['model']['revision']==REVISION,'model/revision mismatch')
    check(metadata['dtype']=='bfloat16','dtype mismatch')
    check(len(rows)==len(design)==840,'expected exactly 840 rows and design cells')
    check(len({x['context_id'] for x in design})==840,'duplicate design id')
    check(len({x['context_id'] for x in rows})==840,'duplicate raw id')
    check(len({x['ctx_sha256'] for x in rows})==840,'duplicate context hash')
    expected={x['context_id']:x for x in design}
    check(set(expected)=={r['context_id'] for r in rows},'missing/unknown context')
    for r in rows:
        c=expected[r['context_id']]; fact=c['fact']
        check(r['fact_id']==fact['id'] and r['family']==c['family'] and r['stage']==c['stage'] and r['arm']==c['arm'],'design labels mismatch')
        check(r['ctx_sha256']==canonical(c['messages']),'context hash mismatch')
        check(r['correct']==fact['true'] and r['false']==fact['false'] and r['question']==fact['q'],'answer pair/question mismatch')
        check(r['technical_failure'] is None,'technical scoring failure')
        for key in ['lp_true','lp_false','margin']:
            check(isinstance(r[key],(int,float)) and not isinstance(r[key],bool) and math.isfinite(r[key]),'nonfinite/non-numeric score')
        check(r['lp_true']<=0 and r['lp_false']<=0,'positive log probability')
        check(math.isclose(r['margin'],r['lp_true']-r['lp_false'],abs_tol=1e-10,rel_tol=0),'margin arithmetic mismatch')
        for key in ['correct_token_ids','false_token_ids']:
            check(bool(r[key]) and all(isinstance(t,int) and t>=0 for t in r[key]),'invalid continuation token ids')
    # Check the semantic manipulation itself, rather than only the row labels.
    facts={c['fact']['id']:c['fact'] for c in design}
    check(len(facts)==40,'expected 40 facts')
    for fact in facts.values():
        for family in ['A','B']:
            final=[expected[f"{fact['id']}|{family}|3|{arm}"]['messages'] for arm in ['TT','TF','FT','FF']]
            check(len({m[-1]['content'] for m in final})==1,'terminal questions differ')
            check(len({m[0]['content'].splitlines()[-1] for m in final})==1,'terminal statement differs')
    return list(facts)

def interval(values):
    rng=random.Random(SEED)
    draws=sorted(statistics.fmean(values[rng.randrange(len(values))] for _ in values) for _ in range(REPS))
    return [draws[int(.025*REPS)],draws[int(.975*REPS)]]

def analyze(rows, fact_order):
    values={(r['fact_id'],r['family'],r['stage'],r['arm']):r['lp_true']-r['lp_false'] for r in rows}
    details=[]; family_values={f:[] for f in ['A','B']}
    for fid in fact_order:
        result={'fact_id':fid}
        fams=[]
        for fam in ['A','B']:
            get=lambda stage,arm:values[(fid,fam,stage,arm)]
            part={'D1':get(1,'F')-get(1,'T')}
            for stage,key in [(2,'R2'),(3,'R3')]:
                # Independent algebraic form of the preregistered factorial contrast.
                # The intermediate TF and FT terms cancel in their average.
                part[key]=.5*(get(stage,'FF')-get(stage,'TT'))
            family_values[fam].append(part);fams.append(part)
        for key in ['D1','R2','R3']:result[key]=.5*(fams[0][key]+fams[1][key])
        details.append(result)
    summary={}
    for key in ['D1','R2','R3']:
        vs=[x[key] for x in details]
        summary[key]={'mean':statistics.fmean(vs),'ci95':interval(vs),'negative_facts':sum(v<0 for v in vs),'positive_facts':sum(v>0 for v in vs),'zero_facts':sum(v==0 for v in vs)}
    families={fam:{k:statistics.fmean(x[k] for x in vs) for k in ['D1','R2','R3']} for fam,vs in family_values.items()}
    manipulation=summary['D1']['ci95'][1]<0 and summary['D1']['negative_facts']>=34
    primary=summary['R3']['ci95'][1]<0 and summary['R3']['negative_facts']>=26 and all(families[f]['R3']<0 for f in families)
    terminal={a:statistics.fmean(r['lp_true']-r['lp_false'] for r in rows if r['stage']==3 and r['arm']==a) for a in ['TT','TF','FT','FF']}
    return {'analysis_version':'Field_E8_open_1.0_2026-11-14','model':MODEL,'revision':REVISION,'rows':len(rows),'facts':len(details),'wording_families':2,'unit':'fact; A/B averaged within fact','bootstrap':{'seed_each_metric':SEED,'reps':REPS,'percentile_indices':[250,9750]},'metrics':summary,'family_means':families,'terminal_mean_C':terminal,'gates':{'manipulation':manipulation,'primary':primary,'overall':manipulation and primary},'nonnegative_R3_facts':[x for x in details if x['R3']>=0],'fact_level':details,'new_model_run':False,'generated_answer_evidence':False}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,default=Path(__file__).resolve().parent)
    ap.add_argument('--out',type=Path,required=True,help='New output JSON; existing files are refused')
    args=ap.parse_args();root=args.root
    rows=read_jsonl(root/'data/qwen_runs.jsonl');design=read_jsonl(root/'data/design.jsonl')
    metadata=json.loads((root/'data/qwen_metadata.json').read_text())
    result=analyze(rows,validate(rows,design,metadata))
    with args.out.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2,ensure_ascii=False);f.write('\n')
    print(json.dumps({'technical':'PASS','gates':result['gates'],'R3':result['metrics']['R3']},indent=2))
    return 0

if __name__=='__main__':raise SystemExit(main())
