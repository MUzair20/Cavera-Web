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

# Multi-stimulus: same-cell descriptive comparisons, using the existing batch engine.
def multi_calculate(config):
    global results, settings
    import pandas as pd
    import numpy as np
    c=json.loads(config); results=None; settings=None
    conditions=c['conditions']; rois=c['rois']
    if not c['confirmed'] or len(conditions)<2 or not rois: raise ValueError('Select at least two conditions and confirm matched cells.')
    if c['method'] not in ('F/F0','Delta F/F0'): raise ValueError('Select normalized fluorescence.')
    names=[a['name'].strip() for a in conditions]
    if any(not n for n in names) or len(set(names))!=len(names): raise ValueError('Use unique condition names.')
    indices=[a['record'] for a in conditions]
    if len(set(indices))!=len(indices) or any(not isinstance(i,int) or i<0 or i>=len(records) for i in indices): raise ValueError('Use distinct valid recordings.')
    summaries=[]; details=[]; traces={}
    for name,a in zip(names,conditions):
        r=records[a['record']]; available=signals(r,c['channel']).columns
        times=np.asarray(a['times'],float)
        if not len(times) or not np.isfinite(times).all() or np.any(np.diff(times)<=0): raise ValueError('Invalid onsets: '+name)
        if not np.isfinite([a['pre'],a['post'],*a['baseline'],a['threshold'],a['probability']]).all() or not (0<a['pre'] and 0<a['post'] and -a['pre']<=a['baseline'][0]<a['baseline'][1]<=0 and a['threshold']>0 and 0<=a['probability']<=100) or not isinstance(a['minimum'],int) or a['minimum']<1: raise ValueError('Invalid settings: '+name)
        if any(not isinstance(i,int) or i<1 or i>len(times) for i in a['excluded']) or len(set(a['excluded']))>=len(times): raise ValueError('Invalid exclusions: '+name)
        selected=[i for i in rois if i in available]; traces[name]={}
        if selected:
            tr,s=batch(r,c['channel'],selected,times,a['pre'],a['post'],a['baseline'],c['method'],a['threshold']/100+(c['method']=='F/F0'),a['excluded'],a['probability']/100,a['minimum'])
            traces[name]=tr
            for roi,(_,_,d) in tr.items(): details.append(d.assign(condition=name,ROI=roi))
            lookup={v['ROI']:v for v in s.to_dict('records')}
        else: lookup={}
        for roi in rois:
            row=lookup.get(roi,dict(ROI=roi,valid_trials=0,total_trials=len(times),hits=None,response_probability=None,mean_peak=None,mean_time_to_peak=None,mean_latency=None,mean_AUC=None,suggestion='Missing ROI',review='Pending'))
            summaries.append(dict(condition=name,**row))
    summary=pd.DataFrame(summaries); detail=pd.concat(details,ignore_index=True) if details else pd.DataFrame()
    results=(traces,summary); settings=c
    return json.dumps([json.loads(detail.to_json(orient='records')),json.loads(summary.to_json(orient='records'))])

def multi_figure(kind,error,roi,shared=True):
    import numpy as np
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    traces,s=results; names=list(traces); rois=settings['rois']; method=settings['method']
    metrics={'Response probability':'response_probability','Peak amplitude':'mean_peak','AUC comparison':'mean_AUC','Latency comparison':'mean_latency'}
    if kind in metrics:
        key=metrics[kind]; z=[[s.loc[(s.condition==n)&(s.ROI==r),key].iloc[0] for n in names] for r in rois]
        f=go.Figure(go.Heatmap(x=names,y=[str(r) for r in rois],z=z,colorscale='Viridis',hoverongaps=False,zmin=0 if key=='response_probability' else None,zmax=1 if key=='response_probability' else None)); f.update_layout(yaxis_title='ROI ID',height=max(380,min(1000,25*len(rois)+160)))
    else:
        panels=kind=='Individual ROI response panels'
        cols=min(2,len(names)); nr=(len(names)+cols-1)//cols
        f=make_subplots(rows=nr,cols=cols,subplot_titles=names,vertical_spacing=min(.14,.35/max(1,nr-1)),horizontal_spacing=.13,shared_yaxes='all' if shared else False) if panels else go.Figure()
        from plotly.colors import qualitative
        colors=qualitative.Safe
        for i,n in enumerate(names):
            if roi not in traces[n]: continue
            g,a,_=traces[n][roi]
            if not len(a): continue
            m=a.mean(axis=0); sd=a.std(axis=0,ddof=1) if len(a)>1 else None
            if sd is not None and error=='SEM': sd=sd/np.sqrt(len(a))
            kw=dict(row=i//cols+1,col=i%cols+1) if panels else {}
            color=colors[i%len(colors)]
            if sd is not None and error!='None':
                f.add_scatter(x=g.tolist()+g[::-1].tolist(),y=(m+sd).tolist()+(m-sd)[::-1].tolist(),fill='toself',fillcolor=color,line=dict(width=0),opacity=.18,showlegend=False,hoverinfo='skip',meta='uncertainty',legendgroup=n,**kw)
            f.add_scatter(x=g.tolist(),y=m.tolist(),name=n,mode='lines',line=dict(color=color),legendgroup=n,showlegend=not panels,**kw)
        f.add_vline(x=0,line_dash='dash',exclude_empty_subplots=False)
        if panels:
            f.update_layout(height=nr*300+100,margin=dict(l=80,r=35,t=90,b=85),meta={'cavera_multi_panels':True,'rows':nr})
            for i,n in enumerate(names):
                r,c=divmod(i,cols)
                f.update_xaxes(title_text='Time relative to stimulus (s)' if i+cols>=len(names) else '',row=r+1,col=c+1)
                f.update_yaxes(title_text=method if c==0 else '',showticklabels=True,row=r+1,col=c+1)
                if roi not in traces[n] or not len(traces[n][roi][1]):
                    f.add_annotation(text='No valid trials',showarrow=False,row=r+1,col=c+1,xref='x domain',yref='y domain',x=.5,y=.5)
        else:
            f.update_xaxes(title_text='Time relative to stimulus (s)'); f.update_yaxes(title_text=method); f.update_layout(height=450)
    f.update_layout(title=kind+(' | ROI '+str(roi) if kind not in metrics else ''),template='plotly_white')
    return f.to_json()

from analysis.selectivity import classify

def multi_classification(amplitude):
    traces, summary=results
    return json.dumps(classify(json.loads(summary.to_json(orient='records')),list(traces),settings['rois'],settings['method'],float(amplitude)))

def multi_classification_figure(kind, amplitude):
    from collections import Counter
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    data=json.loads(multi_classification(amplitude)); names=list(results[0])
    if kind=='Population classification':
        counts=Counter(r['category'] for r in data)
        f=go.Figure(go.Bar(x=list(counts),y=[100*n/len(data) for n in counts.values()],customdata=list(counts.values()),hovertemplate='%{x}: %{y:.1f}% (%{customdata} ROIs)<extra></extra>'))
        f.update_yaxes(title='Percent of selected ROIs')
    elif kind=='Classification heatmap':
        f=go.Figure(go.Heatmap(x=names,y=[str(r['ROI']) for r in data],z=[[{'Below criterion':0,'Detected':1,'Insufficient data':None}[r['states'][n]] for n in names] for r in data],zmin=0,zmax=1,colorscale=[[0,'#b8c5ce'],[.49,'#b8c5ce'],[.5,'#158e91'],[1,'#158e91']],colorbar=dict(tickvals=[0,1],ticktext=['Below criterion','Detected']),hoverongaps=False))
    else:
        counts=Counter(tuple(n for n in names if r['states'][n]=='Detected') for r in data if not r['missing'])
        combos=list(counts); x=list(range(len(combos)))
        f=make_subplots(rows=2,cols=1,shared_xaxes=True,row_heights=[.6,.4])
        f.add_bar(x=x,y=list(counts.values()),row=1,col=1,showlegend=False)
        for i,c in enumerate(combos):
            f.add_scatter(x=[i]*len(names),y=names,mode='markers',marker=dict(color=['#158e91' if n in c else '#c5cbd0' for n in names]),showlegend=False,row=2,col=1)
            if len(c)>1: f.add_scatter(x=[i]*len(c),y=list(c),mode='lines',line=dict(color='#158e91'),showlegend=False,row=2,col=1)
        f.update_xaxes(showticklabels=False); f.update_yaxes(title='ROI count',row=1,col=1)
        f.add_annotation(text=f'Incomplete ROIs excluded: {sum(bool(r["missing"]) for r in data)}',xref='paper',yref='paper',x=0,y=1.12,showarrow=False)
    f.update_layout(title=kind+' (automatic candidates)',height=500,template='plotly_white')
    return f.to_json()
