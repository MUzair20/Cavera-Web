import json, tempfile
from pathlib import Path
from data_io.importer import read_file,sort_recordings
from analysis.normalization import signals
from analysis.population import analyze
from visualization.plots import build_figure
records=[]
results=None
settings=None

def load_files(files):
    global records,results
    records=[]; results=None; warnings=[]
    with tempfile.TemporaryDirectory() as folder:
        for i,(name,data) in enumerate(files):
            p=Path(folder)/str(i)/Path(name).name; p.parent.mkdir(); p.write_bytes(bytes(data))
            try:
                rr,ww=read_file(p); records.extend(rr); warnings.extend(ww)
            except Exception as e: warnings.append(f'{name}: {e}')
    records=sort_recordings(records)
    return json.dumps({'records':[{'label':r.label,'role':r.role,'rois':r.rois,'duration':r.duration} for r in records], 'warnings':warnings})

def calculate(config):
    global results,settings
    results=None; settings=None
    c=json.loads(config); rr=[records[i] for i in c['included']]; ref=records[c['reference']] if c['reference']>=0 else None
    if len(rr)>1 and (c['method']!='Raw' or c['cohort']=='Matched') and not c['confirmed']: raise ValueError('Confirm same-cell ROI identity first.')
    window=c['window']; post=window[1] if window and c['post'] else None
    results=analyze(rr,c['channel'],c['method'],c['rois'],ref,window,c['cohort'],post)
    results[1].attrs['cohort']=c['cohort']; settings=(rr,c,ref,post)
    return json.dumps([json.loads(d.to_json(orient='records')) for d in results])

def figure(kind,error,dark):
    rr,c,ref,post=settings
    idx=next((i for i,r in enumerate(rr) if r is ref),None)
    f=build_figure(rr,results,c['channel'],c['method'],kind,confirmed=c['confirmed'],post_index=idx,post_start=post,error=error,dark=dark)
    return f.to_json()

# Keep independent Python state for each browser workspace.
_workspaces = {}
_active = None

def switch_workspace(key):
    global records, results, settings, _active
    if _active is not None:
        _workspaces[_active] = (records, results, settings)
    records, results, settings = _workspaces.get(key, ([], None, None))
    _active = key

def drop_workspace(key):
    global _active, records, results, settings
    _workspaces.pop(key, None)
    if _active == key:
        _active = None
        records, results, settings = [], None, None

from analysis.batch_stimulus import batch
from visualization.stimulus_plots import build_stimulus
from analysis.normalization import signals

def stimulus_calculate(config):
    global results, settings
    results=None; settings=None
    c=json.loads(config)
    if c['method'] not in ('F/F0','Delta F/F0'): raise ValueError('Choose normalized fluorescence for screening.')
    if not 0<c['threshold'] or not 0<=c['probability']<=100: raise ValueError('Invalid screening criteria.')
    r=records[c['record']]
    threshold=c['threshold']/100+(1 if c['method']=='F/F0' else 0)
    trials,summary=batch(r,c['channel'],c['rois'],c['times'],c['pre'],c['post'],c['baseline'],c['method'],threshold,c['excluded'],c['probability']/100,c['minimum'])
    results=(trials,summary); settings=c
    import pandas as pd
    detail=pd.concat([d.assign(ROI=roi) for roi,(_,_,d) in trials.items()],ignore_index=True)
    return json.dumps([json.loads(detail.to_json(orient='records')),json.loads(summary.to_json(orient='records'))])

def stimulus_figure(kind,error,roi,columns,shared,show_trials):
    return build_stimulus(*results,roi,settings['method'],kind,error,columns,shared,show_trials).to_json()

def stimulus_preview(record,channel,roi):
    r=records[record]
    return json.dumps({'time':r.data.Time.tolist(),'signal':json.loads(signals(r,channel)[roi].to_json(orient='values'))})

from analysis.comparison import compare

def comparison_calculate(config):
    global results,settings
    c=json.loads(config)
    results=compare(records,c['assignments'],c['channel'],c['method'],c['rois'],c['window'],c['paired']); settings=c
    return json.dumps([json.loads(d.to_json(orient='records')) for d in (results[0],results[2])])

def comparison_figure(error):
    import plotly.graph_objects as go
    _,u,s=results
    f=go.Figure()
    if settings['paired']:
        for k,d in u.groupby('unit'):
            f.add_scatter(x=d.condition,y=d['mean'],mode='lines+markers',name=f'ROI {k}')
    else:
        for k,d in u.groupby('condition',sort=False):
            f.add_scatter(x=d.condition,y=d['mean'],text=d.unit,mode='markers',name=k)
    f.add_scatter(x=s.condition,y=s['mean'],mode='markers',name='Mean',error_y=dict(array=s['std' if error=='SD' else 'sem'].tolist(),visible=error!='None'))
    f.update_layout(title='Descriptive condition comparison',yaxis_title=settings['method'],xaxis_title='Condition',height=450)
    return f.to_json()

# Portable project data: JSON only, never executable pickle.
def project_records(key):
    rr = records if key == _active else _workspaces.get(key, ([], None, None))[0]
    return json.dumps([dict(source=Path(r.source.split(' :: ')[0]).name, label=r.label, role=r.role, start_min=r.start_min, data=json.loads(r.data.to_json(orient='split', double_precision=15))) for r in rr], allow_nan=False)

def project_restore(key, payload):
    import pandas as pd
    from data_io.importer import validate
    rr=[]
    for item in json.loads(payload):
        d=item['data']; r=validate(pd.DataFrame(d['data'], columns=d['columns']), item['source'], item['label'])
        r.role=item['role']; r.start_min=item['start_min']; rr.append(r)
    _workspaces[key]=(rr,None,None)
    return len(rr)
