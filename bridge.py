from analysis.native_fluorescence import measure, LABELS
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
    if kind=="Stacked ROI traces":
        from visualization.stacked import stacked
        return stacked(rr[0],c["channel"],c["rois"],[],{},"Raw",0).to_json()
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

def stimulus_timing(record, values, units):
    import numpy as np
    r=records[int(record)]; t=r.data.Time.to_numpy(float)
    v=np.asarray(json.loads(values),float)
    if not len(v) or not np.isfinite(v).all() or np.any(np.diff(v)<=0):
        raise ValueError('Stimulus times must be finite, unique and increasing.')
    if units=='Recording frame numbers':
        cols=[c for c in r.data.columns if c.lower()=='frame']
        if len(cols)!=1: raise ValueError('No reliable Frame column; use seconds.')
        frames=r.data[cols[0]].to_numpy(float)
        if not np.isfinite(frames).all() or np.any(frames!=np.floor(frames)) or np.any(np.diff(frames)<=0): raise ValueError('Invalid frame labels; use seconds.')
        lookup=dict(zip(frames,t))
        if any(x not in lookup for x in v): raise ValueError('Stimulus frame missing or outside recording.')
        v=np.array([lookup[x] for x in v])
    elif units!='Seconds':
        base=1 if units=='Frames (one-based)' else 0
        if np.any(v!=np.floor(v)) or np.any(v<base): raise ValueError('Invalid frame timing: enter whole frame numbers.')
        cols=[c for c in r.data.columns if c.lower()=='frame']
        if cols:
            frames=r.data[cols[0]].to_numpy(float)
            if not np.isfinite(frames).all() or np.any(np.diff(frames)<=0): raise ValueError('Invalid recording frame labels.')
            if frames[0] not in (0,1): raise ValueError('Frame labels do not start at zero or one; use seconds.')
            labels=frames-frames[0]+base
            lookup=dict(zip(labels,t))
            if any(x not in lookup for x in v): raise ValueError('Stimulus frame missing or outside recording.')
            v=np.array([lookup[x] for x in v])
        else:
            idx=v.astype(int)-base
            if np.any(idx>=len(t)): raise ValueError('Stimulus frame outside recording.')
            v=t[idx]
    cols=[c for c in r.data.columns if c.lower()=='frame']
    labels=r.data[cols[0]].tolist() if len(cols)==1 else None
    nearest=[int(np.argmin(np.abs(t-x))) if t[0]<=x<=t[-1] else None for x in v]
    return json.dumps(dict(nearest_frames=[float(labels[i]) if labels is not None and i is not None else None for i in nearest],times=v.tolist(),start=float(t[0]),end=float(t[-1]),fps=float((len(t)-1)/(t[-1]-t[0]))))

def stimulus_calculate(config):
    global results, settings
    results=None; settings=None
    c=json.loads(config)
    if c.get('detection',{}).get('mode')=='Full recording':
        import numpy as np
        r=records[c['record']]; t=r.data.Time.to_numpy(float)
        v=np.asarray(c['times'],float)
        if not len(v) or not np.isfinite(v).all() or np.any(np.diff(v)<=0) or v[0]<t[0] or v[-1]>t[-1]:
            raise ValueError('Stimulus onsets must be increasing and within the recording.')
        c.update(method='Raw'); first=(c.get('phasor') or {}).get('programmed',c['times'])[0]; sig,refs=measure(r,c['channel'],c['rois'],first,c.get('native_baseline')); c['native_reference']=refs
        if not c['rois'] or any(i not in sig.columns for i in c['rois']): raise ValueError('Select available ROIs.')
        detail=[dict(ROI=i,time=float(x),signal=float(y) if np.isfinite(y) else None) for i in c['rois'] for x,y in zip(t,sig[i])]
        summary=[dict(ROI=i,samples=len(t),stimulus_count=len(v),measurement=LABELS[c['channel']],**refs.get(i,{})) for i in c['rois']]
        results=(detail,summary); settings=c
        return json.dumps([detail,summary])
    if c['method'] not in ('F/F0','Delta F/F0','Raw'): raise ValueError('Choose normalized fluorescence for screening.')
    if not 0<c['threshold'] or not 0<=c['probability']<=100: raise ValueError('Invalid screening criteria.')
    r=records[c['record']]
    if c.get('detection',{}).get('mode')=='Standard PSTH':
        c.update(channel='Exported trace',method='Raw',pre=2,post=7,baseline=[-2,0])
    threshold=c['threshold']/100+(1 if c['method']=='F/F0' else 0)
    trials,summary=batch(r,c['channel'],c['rois'],c['times'],c['pre'],c['post'],c['baseline'],c['method'],threshold,c['excluded'],c['probability']/100,c['minimum'],c.get('detection'))
    results=(trials,summary); settings=c
    import pandas as pd
    detail=pd.concat([d.assign(ROI=roi) for roi,(_,_,d) in trials.items()],ignore_index=True)
    return json.dumps([json.loads(detail.to_json(orient='records')),json.loads(summary.to_json(orient='records'))])

def full_figure_json(f, record):
    import numpy as np
    t=record.data.Time.to_numpy(float)
    cols=[c for c in record.data.columns if c.lower()=='frame']
    frames=None
    if len(cols)==1:
        a=record.data[cols[0]].to_numpy(float)
        if np.isfinite(a).all() and np.all(a==np.floor(a)) and np.all(np.diff(a)>0): frames=a.tolist()
    f.update_layout(meta={**(f.layout.meta or {}), 'full_recording':True,'sample_times':t.tolist(),'sample_frames':frames})
    return f.to_json()

def stimulus_figure(kind,error,roi,columns,shared,show_trials):
    if settings.get('detection',{}).get('mode')=='Full recording':
        import plotly.graph_objects as go
        r=records[settings['record']]; sig,_=measure(r,settings['channel'],settings['rois'],(settings.get('phasor') or {}).get('programmed',settings['times'])[0]); t=r.data.Time.tolist(); label=LABELS[settings['channel']]
        if kind=='Stacked ROI traces':
            from visualization.stacked import stacked
            f=stacked(r,settings['channel'],settings['rois'],settings['times'],{},'Raw',0,signal_data=sig); f.update_yaxes(title_text=label+' + display offset'); return full_figure_json(f,r)
        if kind=='Combined traces':
            f=go.Figure()
            for i in settings['rois']: f.add_scatter(x=t,y=sig[i].tolist(),mode='lines',name=f'ROI {i}')
            for onset in settings['times']: f.add_vline(x=onset,line_color='red',name='Stimulus onset')
            f.update_layout(title='Full recording with stimulus markers',xaxis_title='Time (s)',yaxis_title=label)
            return full_figure_json(f,r)
        if kind=='ROI heatmap':
            ids=settings['rois']
            f=go.Figure(go.Heatmap(x=t,y=[f'ROI {i}' for i in ids],z=[sig[i].tolist() for i in ids],colorscale='Viridis',colorbar=dict(title=label),connectgaps=False,zsmooth=False))
            for onset in settings['times']: f.add_vline(x=onset,line_color='red',name='Stimulus onset')
            f.update_layout(title='Full recording ROI heatmap',xaxis_title='Time (s)',yaxis_title='ROI',yaxis=dict(autorange='reversed',type='category'))
            return full_figure_json(f,r)
        if kind!='Full-length ROI panels': raise ValueError('Choose a full-recording graph.')
    if kind=='Stacked ROI traces':
        from visualization.stacked import stacked
        r=records[settings['record']]
        return stacked(r,settings['channel'],settings['rois'],settings['times'],results[0],settings['method'],settings['post']).to_json()
    if kind=='Full-length ROI panels':
        from plotly.subplots import make_subplots
        import numpy as np
        rr=records[settings['record']]; t=rr.data.Time.to_numpy(float); full=settings.get('detection',{}).get('mode')=='Full recording'; sig=measure(rr,settings['channel'],settings['rois'],(settings.get('phasor') or {}).get('programmed',settings['times'])[0])[0] if full else signals(rr,settings['channel']); ids=settings['rois']; cols=min(max(1,columns),len(ids)); nr=(len(ids)+cols-1)//cols
        f=make_subplots(rows=nr,cols=cols,subplot_titles=[f'ROI {r}' for r in ids],vertical_spacing=min(.12,.5/nr))
        for i,r in enumerate(ids):
            kw=dict(row=i//cols+1,col=i%cols+1); f.add_scatter(x=t,y=sig[r].to_numpy(float),name=f'ROI {r}',showlegend=False,**kw)
            for onset in settings['times']: f.add_vline(x=onset,line_color='red',**kw)
            f.update_xaxes(title_text='Time (s)' if i+cols>=len(ids) else '',**kw); f.update_yaxes(title_text=(LABELS[settings['channel']] if full else 'Imported signal') if i%cols==0 else '',**kw)
        f.update_layout(title='Full-length imported ROI traces',meta={'cavera_multi_panels':True,'rows':nr}); return full_figure_json(f,rr) if settings.get('detection',{}).get('mode')=='Full recording' else f.to_json()
    standard=settings.get('detection',{}).get('mode')=='Standard PSTH'
    f=build_stimulus(*results,roi,settings['method'],kind,'None' if standard else error,columns,shared,show_trials)
    if standard and kind=='ROI mean panels':
        f.update_layout(showlegend=False,meta={'reference_psth':True})
        f.update_yaxes(title_text='Imported trace')
        for i in range(len([v for v in results[0].values() if len(v[1])])):
            if i%columns: f.update_yaxes(title_text='',row=i//columns+1,col=i%columns+1)
            if i+columns<len([v for v in results[0].values() if len(v[1])]): f.update_xaxes(title_text='',row=i//columns+1,col=i%columns+1)
        for tr in f.data:
            tr.showlegend=False
            if tr.meta=='trial': tr.line.color='#8cbfff'; tr.opacity=.8
            else: tr.line.color='black'; tr.meta='psth_mean'
    if settings.get('detection',{}).get('mode')in ('Automatic','Standard PSTH') and kind in ('ROI mean panels','Trial overlay'):
        import numpy as np
        valid={r:v for r,v in results[0].items() if len(v[1])}
        chosen=list(valid) if kind=='ROI mean panels' else [roi if roi in valid else next(iter(valid))]
        cols=min(max(1,columns),len(valid))
        for i,r in enumerate(chosen):
            g,a,d=valid[r]; thr=d.loc[d.status=='Included','threshold'].mean(); m=np.nanmean(a,axis=0); hit=(g>0)&(m>thr)
            kw=dict(row=i//cols+1,col=i%cols+1) if kind=='ROI mean panels' else {}
            f.add_scatter(x=g[hit],y=m[hit],mode='markers',marker=dict(color='red',size=6),name='Above threshold',meta='response_marker',showlegend=False,**kw)
            f.add_hline(y=thr,line_color='red',line_dash='dash',name='threshold',**kw)
    return f.to_json()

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
    if c.get('detection',{}).get('mode')=='Full recording':
        import numpy as np
        r=records[c['record']]; t=r.data.Time.to_numpy(float)
        v=np.asarray(c['times'],float)
        if not len(v) or not np.isfinite(v).all() or np.any(np.diff(v)<=0) or v[0]<t[0] or v[-1]>t[-1]:
            raise ValueError('Stimulus onsets must be increasing and within the recording.')
        c.update(method='Raw'); first=(c.get('phasor') or {}).get('programmed',c['times'])[0]; sig,refs=measure(r,c['channel'],c['rois'],first,c.get('native_baseline')); c['native_reference']=refs
        if not c['rois'] or any(i not in sig.columns for i in c['rois']): raise ValueError('Select available ROIs.')
        detail=[dict(ROI=i,time=float(x),signal=float(y) if np.isfinite(y) else None) for i in c['rois'] for x,y in zip(t,sig[i])]
        summary=[dict(ROI=i,samples=len(t),stimulus_count=len(v),measurement=LABELS[c['channel']],**refs.get(i,{})) for i in c['rois']]
        results=(detail,summary); settings=c
        return json.dumps([detail,summary])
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

# Activity is a separate calculation mode within continuous recording.
def activity_calculate(config):
    global results,settings
    import pandas as pd
    from analysis.activity import quantify
    c=json.loads(config); results=None; settings=None; detail=[]; traces={}
    if not c['included'] or not c['rois']: raise ValueError('Select recordings and ROIs.')
    for idx in c['included']:
        r=records[idx]; sig=signals(r,c['channel'])
        for roi in c['rois']:
            if roi not in sig: continue
            q=quantify(r.data.Time,sig[roi],**c['activity']); traces[(idx,roi)]=q
            detail.append(dict(recording=idx,label=r.label,ROI=roi,**q['metrics']))
    if not detail: raise ValueError('No selected ROI measurements.')
    df=pd.DataFrame(detail); metrics=['time_above_s','percent_above','auc_above','maximum','mean']
    pop=df.melt(id_vars=['recording','label','ROI'],value_vars=metrics,var_name='metric',value_name='value').groupby(['recording','label','metric'],sort=False).value.agg(['count','mean','std','sem']).reset_index()
    results=(df,pop,traces); settings=c
    return json.dumps([json.loads(d.to_json(orient='records')) for d in (df,pop)])

def activity_figure(kind,error,record,roi):
    import plotly.graph_objects as go
    import numpy as np
    df,pop,traces=results
    f=go.Figure()
    if kind=='Activity trace':
        q=traces.get((record,roi))
        if q is None: raise ValueError('Select a recording and ROI with activity results.')
        x=q['time']; y=q['filtered']; th=q['threshold']; active=q['active']
        f.add_scatter(x=x.tolist(),y=(th+q['above']).tolist(),mode='lines',line=dict(width=0),showlegend=False,hoverinfo='skip',meta='activityShadeBase')
        f.add_scatter(x=x.tolist(),y=[float(th)]*len(x),mode='lines',line=dict(width=0),fill='tonexty',fillcolor='rgba(100,185,240,0.45)',name='Area above threshold',meta='activityShade')
        f.add_scatter(x=x.tolist(),y=y.tolist(),mode='lines',line=dict(color='#d94848'),name='Filtered signal' if settings['activity'].get('cutoff') is not None else 'Imported signal',meta='activityTrace')
        f.add_scatter(x=x.tolist(),y=[float(v) if a else None for v,a in zip(y,active)],mode='lines+markers',marker=dict(size=3),line=dict(color='#245edb'),name='Above threshold',meta='activityActive')
        f.add_hline(y=th,line_dash='dash',name='threshold'); f.update_layout(xaxis_title='Time (s)',yaxis_title='Imported fluorescence units',meta={'cavera_activity':True})
    else:
        metric={'Activity AUC':'auc_above','Time above threshold':'time_above_s','Active percentage':'percent_above','Maximum amplitude':'maximum','Mean amplitude':'mean'}[kind]
        for idx,d in df.groupby('recording',sort=False):
            label=f'{d.label.iloc[0]} ({idx+1})'; p=pop[(pop.recording==idx)&(pop.metric==metric)].iloc[0]
            val=p['std' if error=='SD' else 'sem']; f.add_bar(x=[label],y=[p['mean']],name='Mean '+label,error_y=dict(array=[float(val) if np.isfinite(val) else None],visible=error!='None'))
            f.add_scatter(x=[label]*len(d),y=d[metric].tolist(),text=['ROI '+str(r) for r in d.ROI],mode='markers',name='ROI values',showlegend=False)
        f.update_layout(xaxis_title='Recording',yaxis_title={'auc_above':'Fluorescence × s','time_above_s':'Seconds','percent_above':'%','maximum':'Imported fluorescence units','mean':'Imported fluorescence units'}[metric])
    f.update_layout(title=kind); return f.to_json()

def longitudinal_calculate(config):
    global results,settings
    from analysis.longitudinal import longitudinal
    c=json.loads(config); results=None; settings=None
    results=longitudinal(records,c); settings=c
    return json.dumps([json.loads(d.to_json(orient='records')) for d in results])

def longitudinal_figure(kind,error,metric):
    from analysis.longitudinal import progression,daily_classes
    import plotly.graph_objects as go
    import numpy as np
    d=results[1]; f=go.Figure()
    if kind=='Daily sensory classification':
        if not settings['sameStim']: raise ValueError('Confirm same cells across stimuli first.')
        import pandas as pd
        a=pd.DataFrame(daily_classes(d,settings['method'],settings.get('amplitude',.1)))
        for (animal,fov,cat),g in a.groupby(['animal','fov','category']):
            n=g.groupby('day').size(); f.add_scatter(x=n.index.tolist(),y=n.tolist(),mode='lines+markers',name=f'{animal}/{fov}: {cat}')
        f.update_layout(yaxis_title='ROI count')
    elif kind=='Daily response heatmap':
        for (animal,fov),g in d.groupby(['animal','fov']):
            p=g.pivot_table(index='condition',columns='day',values=metric); f.add_heatmap(x=p.columns.tolist(),y=p.index.tolist(),z=p.values.tolist(),name=f'{animal}/{fov}',visible=len(f.data)==0)
        if len(f.data)>1: f.update_layout(updatemenus=[dict(buttons=[dict(label=t.name,method='update',args=[{'visible':[i==j for j in range(len(f.data))]}]) for i,t in enumerate(f.data)])])
    else:
        matched=kind=='Matched neuron progression'
        if matched and not settings['sameDay']: raise ValueError('Confirm same cells across days first.')
        keys=['animal','fov','condition']+(['cell'] if matched else [])
        for key,g in d.groupby(keys):
            if matched: s=g.set_index('day')[metric].sort_index(); e=None
            else:
                a=g.groupby('day')[metric].agg(['mean','std','count']); s=a['mean']; e=a['std'] if error=='SD' else a['std']/np.sqrt(a['count']) if error=='SEM' else None
            days=sorted(d[(d.animal==key[0])&(d.fov==key[1])].day.unique()); s=s.reindex(days)
            f.add_scatter(x=days,y=s.tolist(),mode='lines+markers',connectgaps=False,name=' / '.join(map(str,key)),error_y=dict(array=e.reindex(days).tolist(),visible=True) if e is not None else None)
        f.update_layout(yaxis_title=metric)
    f.update_layout(title=kind,xaxis_title='Experimental day'); return f.to_json()

def phasor_metadata(record, payload):
    from analysis.phasor_metadata import validate_phasor
    r=records[int(record)]
    cols=[c for c in r.data.columns if c.lower()=='frame']
    if len(cols)!=1: raise ValueError('Metadata requires explicit Frame labels.')
    return json.dumps(validate_phasor(json.loads(payload),r.data.Time.tolist(),r.data[cols[0]].tolist()))
