// Figure-only transformations; never mutate calculated data.
const fields={title:['Graph title','text',''],subtitle:['Subtitle','text',''],xlabel:['X-axis title','text',''],ylabel:['Y-axis title','text',''],font:['Font','select','Arial',['Arial','Georgia','Times New Roman','Verdana']],size:['Font size','number',14,8,40],line:['Line width','number',2,.5,10],dash:['Line style','select','solid',['solid','dash','dot','dashdot']],marker:['Marker size','number',8,2,30],symbol:['Marker shape','select','circle',['circle','square','diamond','cross','x']],opacity:['Opacity','number',1,.1,1],palette:['Palette','select','ROI colors',['ROI colors','Monochromatic','Uniform','Grayscale']],color:['Base color','color','#158e91'],background:['Background','select','White',['White','Dark','Transparent','Application']],grid:['Grid lines','checkbox',false],reference:['Baseline reference','checkbox',true],legend:['Legend','checkbox',true],orientation:['Legend orientation','select','v',['v','h']],dots:['Individual ROI dots','checkbox',true],population:['Population style','select','Scatter',['Scatter','Bar','Line']],heatmap:['Heatmap palette','select','Viridis',['Viridis','Cividis','Greys','RdBu','Plasma']],xmin:['X minimum','number',''],xmax:['X maximum','number',''],ymin:['Y minimum','number',''],ymax:['Y maximum','number',''],xtick:['X tick spacing','number',''],ytick:['Y tick spacing','number',''],zmin:['Heatmap minimum','number',''],zmax:['Heatmap maximum','number',''],ratio:['Aspect ratio','select','Auto',['Auto','16:9','4:3','3:2','1:1','Custom']],width:['Export width (px)','number',1200,300,4000],height:['Export height (px)','number',700,300,4000],scale:['PNG scale','select','2',['1','2','3','4']]};
const defaultsStyle=()=>Object.fromEntries(Object.entries(fields).map(([k,v])=>[k,v[2]]));
let baseFigure=null,figureKey='',timer=null,view={};
function style(){let w=workspaces.get(active);return w?(w.style??=defaultsStyle()):defaultsStyle();}
function sync(){let s=style();for(let k in fields){let e=$('fs_'+k);if(e.type==='checkbox')e.checked=s[k];else e.value=s[k];}}
for(const [k,[label,type,val,opts,max]] of Object.entries(fields)){let l=document.createElement('label');l.textContent=label;let e=document.createElement(type==='select'?'select':'input');e.id='fs_'+k;if(type==='select')opts.forEach(v=>e.add(new Option(v,v)));else{e.type=type;if(type==='number'){e.step='any';if(typeof opts==='number')e.min=opts;if(max)e.max=max;}}l.append(e);$('styleFields').append(l);e.oninput=()=>{if(active===null)return;if(!e.checkValidity())return;style()[k]=type==='checkbox'?e.checked:type==='number'&&e.value!==''?Number(e.value):e.value;clearTimeout(timer);timer=setTimeout(()=>paint(),100);};}
function tint(hex,i,n){let a=n<2?0:(i/(n-1)-.5)*1.1;return '#'+[1,3,5].map(k=>{let v=parseInt(hex.slice(k,k+2),16);return Math.round(a<0?v*(1+a):v+(255-v)*a).toString(16).padStart(2,'0');}).join('');}
function styled(f,s,kind,dark){let g=structuredClone(f),l=g.layout;let bg=s.background==='Application'?(dark?'Dark':'White'):s.background;let fg=bg==='Dark'?'#e6eef5':'#222222';l.template={};l.paper_bgcolor=bg==='Transparent'?'rgba(0,0,0,0)':bg==='Dark'?'#10151c':'#ffffff';l.plot_bgcolor=l.paper_bgcolor;l.font={family:s.font,size:s.size,color:fg};l.title={text:(s.title||l.title?.text||kind)+(s.subtitle?'<br><sup>'+s.subtitle+'</sup>':'')};l.showlegend=s.legend;l.legend={...l.legend,orientation:s.orientation};for(let key of Object.keys(l).filter(k=>/^[xy]axis\d*$/.test(k))){let axis=key[0],a=l[key];a.showgrid=s.grid;a.gridcolor=bg==='Dark'?'#34404c':'#dddddd';a.zeroline=false;a.linecolor=fg;a.showline=true;if(s[axis+'label']&&(!l.meta?.cavera_multi_panels||a.title?.text))a.title={text:s[axis+'label']};let lo=s[axis+'min'],hi=s[axis+'max'];if(lo!==''&&hi!==''){if(!(Number(lo)<Number(hi)))throw Error('Axis minimum must be below maximum');a.range=[Number(lo),Number(hi)];a.autorange=false;}if(Number(s[axis+'tick'])>0){a.dtick=Number(s[axis+'tick']);a.tickmode='linear';}}if(!s.reference)l.shapes=(l.shapes||[]).filter(x=>!(x.y0===x.y1&&x.xref==='x domain'));let names=[...new Set(g.data.filter(t=>!t.name?.startsWith('Mean')).map(t=>t.legendgroup||t.name))];for(let t of g.data){if(t.meta==='uncertainty'){let i=names.indexOf(t.legendgroup);if(i>=0)t.fillcolor=s.palette==='Uniform'?s.color:s.palette==='Monochromatic'?tint(s.color,i,names.length):s.palette==='Grayscale'?tint('#777777',i,names.length):t.fillcolor;continue;}if(t.type==='bar'&&kind==='Response probability'){t.marker={...t.marker,color:s.color};continue;}if(t.type==='heatmap'){t.colorscale=s.heatmap;if(s.zmin!==''&&s.zmax!==''){if(Number(s.zmin)>=Number(s.zmax))throw Error('Heatmap minimum must be below maximum');t.zmin=Number(s.zmin);t.zmax=Number(s.zmax);}continue;}let mean=t.name?.startsWith('Mean'),i=names.indexOf(t.legendgroup||t.name),c=mean?fg:s.palette==='Uniform'?s.color:s.palette==='Monochromatic'?tint(s.color,i,names.length):s.palette==='Grayscale'?tint('#777777',i,names.length):t.line?.color||t.marker?.color||'#158e91';t.line={...t.line,color:c,width:s.line,dash:s.palette==='Grayscale'?['solid','dash','dot','dashdot'][Math.max(0,i)%4]:s.dash};t.marker={...t.marker,color:c,size:mean?20:s.marker,symbol:mean?'line-ew':s.symbol};if(mean){t.marker.line={color:fg,width:s.line};if(t.error_y)t.error_y.color=fg;if(kind==='Population summary'&&s.population==='Bar'){t.type='bar';delete t.mode;delete t.line;t.marker={color:s.palette==='Grayscale'?'#777777':s.color,opacity:.35};}else if(kind==='Population summary'&&s.population==='Line'){t.mode='lines+markers';}}else{t.opacity=s.opacity;if(kind==='Population summary'&&!s.dots)t.visible=false;}}if(kind==='Population summary'&&s.population==='Bar'){l.yaxis.range=undefined;l.yaxis.autorange=true;l.yaxis.rangemode='tozero';}return g;}
function clearStudio(){baseFigure=null;figureKey='';view={};clearTimeout(timer);$('studioToggle').disabled=true;$('figureExport').disabled=true;}
window.clearStudio=clearStudio;
window.renderStyledFigure=async f=>{let key=active+':'+$('kind').value;if(key!==figureKey){view={};figureKey=key;}baseFigure=f;sync();$('studioToggle').disabled=false;$('figureExport').disabled=false;await paint();};

async function paint() {
    if (!baseFigure || !rows) return;

    try {
        let g = styled(
            baseFigure,
            style(),
            $('kind').value,
            !document.body.classList.contains('light')
        );

        let s = style();
        let k = $('kind').value;
        let w = $('plot').clientWidth || 900;

        g.layout ??= {};

        let gallery = k === 'ROI mean panels';

        let n = gallery
            ? Math.max(
                1,
                Object.keys(g.layout)
                    .filter(x => /^xaxis\d*$/.test(x)).length
            )
            : 1;

        let cols = gallery
            ? Math.min(Number($('scols')?.value) || 3, n)
            : 1;

        let h = gallery
            ? Math.ceil(n / cols) *
                Math.max(220, Math.min(300, w / cols * 0.7))
            : k.toLowerCase().includes('heatmap')
                ? Math.max(
                    320,
                    Math.min(
                        1200,
                        (g.data[0]?.y?.length || 10) * 22 + 150
                    )
                )
                : Math.max(320, Math.min(500, w * 0.48));

        // Apply custom figure proportions.
        if (s.ratio === 'Custom') {
            h = w * Number(s.height) / Number(s.width);
        } else if (s.ratio && s.ratio !== 'Auto') {
            let [a, b] = s.ratio.split(':').map(Number);

            if (a > 0 && b > 0) {
                h = w * b / a;
            }
        }

        // Preserve adequate space for multi-stimulus panels.
        if (g.layout.meta?.cavera_multi_panels) {
            let panelRows = Number(g.layout.meta.rows) || 1;
            let fontSize = Number(s.size) || 14;

            h = Math.max(
                h,
                panelRows * (240 + 4 * fontSize) + 120
            );

            for (let a of g.layout.annotations || []) {
                a.font = {
                    ...a.font,
                    size: fontSize
                };
            }
        }

        // Ensure valid figure dimensions.
        if (!Number.isFinite(h) || h <= 0) {
            h = 500;
        }

        g.layout.height = Math.round(h);

        delete g.layout.width;

        g.layout.autosize = true;
        g.layout.uirevision = figureKey;

        // Apply revision settings only to existing axes.
        for (const key of Object.keys(g.layout)) {
            if (/^[xy]axis\d*$/.test(key)) {
                let axis = key[0];

                if (g.layout[key]) {
                    g.layout[key].uirevision =
                        figureKey + ':' +
                        s[axis + 'min'] + ':' +
                        s[axis + 'max'];
                }
            }
        }

        await Plotly.react(
            'plot',
            g.data,
            g.layout,
            { responsive: true }
        );

        $('styleStatus').textContent = 'Preview updated';

    } catch (e) {
        console.error('Cavera figure rendering failed:', e);

        $('styleStatus').textContent = String(e);

        status('Figure rendering failed: ' + e.message);
    }
}
$('studioToggle').onclick=()=>{$('studio').hidden=!$('studio').hidden;sync();if(window.Plotly)Plotly.Plots.resize($('plot'));};
$('styleReset').onclick=()=>{if(active===null)return;workspaces.get(active).style=defaultsStyle();sync();paint();};
function download(content,name,type){let url=URL.createObjectURL(new Blob([content],{type}));let a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
$('presetSave').onclick=()=>download(JSON.stringify(style(),null,2),'cavera_style.json','application/json');
$('presetLoad').onchange=async()=>{let id=active;try{let p=JSON.parse(await $('presetLoad').files[0].text());if(id!==active)return;let s=defaultsStyle();for(let k in fields){let [,type,,opts,max]=fields[k],v=p[k];if(type==='checkbox'&&typeof v==='boolean'||type==='select'&&opts.includes(v)||type==='text'&&typeof v==='string'||type==='color'&&/^#[0-9a-f]{6}$/i.test(v)||type==='number'&&(v===''&&s[k]===''||typeof v==='number'&&Number.isFinite(v)&&(opts===undefined||v>=opts)&&(max===undefined||v<=max)))s[k]=v;}workspaces.get(id).style=s;sync();paint();}catch(e){$('styleStatus').textContent='Invalid preset: '+e;}finally{$('presetLoad').value='';}};
$('figureExport').onclick=async()=>{if(!baseFigure)return;try{let s=style(),format=$('figureFormat').value,p=$('plot');if(format==='HTML'){let layout=structuredClone(p.layout);for(const a of ['xaxis','yaxis']){if(p._fullLayout[a]?.range){layout[a]={...layout[a],range:p._fullLayout[a].range,autorange:false};}}let safe=JSON.stringify({data:p.data,layout}).replace(/</g,'\\u003c');download('<!doctype html><meta charset="utf-8"><title>Cavera figure</title><script src="https://cdn.plot.ly/plotly-3.1.0.min.js"></script><div id="plot" style="width:100%;height:95vh"></div><script>const f='+safe+';Plotly.newPlot("plot",f.data,f.layout,{responsive:true});</script>','cavera_figure.html','text/html');}else await Plotly.downloadImage(p,{format:format.toLowerCase(),filename:'cavera_figure',width:Number(s.width),height:p.layout.meta?.cavera_multi_panels?Math.max(Math.round(Number(s.width)*p._fullLayout.height/p._fullLayout.width),p.layout.meta.rows*(240+4*Number(s.size))+120):s.ratio==='Auto'?Math.round(Number(s.width)*p._fullLayout.height/p._fullLayout.width):s.ratio==='Custom'?Number(s.height):Math.round(Number(s.width)*Number(s.ratio.split(':')[1])/Number(s.ratio.split(':')[0])),scale:format==='PNG'?Number(s.scale):1});}catch(e){status('Figure export failed: '+e);}};
