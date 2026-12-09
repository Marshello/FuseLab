"""Browser-side CAD playback prototype. Run directly for a standalone test."""
import json
from visual_style import CHART_STYLE, CHART_AXIS
from pathlib import Path
import numpy as np
from cad_visualization import create_cad_figure, scaled_geometry, thermal_palette


def build_live_html(times, temperatures, melted=False, result=None, diameter_mm=1.0, length_mm=50.0):
    times = np.asarray(times, dtype=float)
    temperatures = np.asarray(temperatures, dtype=float)
    if (times.ndim != 1 or times.size < 2 or times.shape != temperatures.shape
            or not np.all(np.isfinite(times)) or not np.all(np.isfinite(temperatures))
            or times[0] != 0 or np.any(np.diff(times) <= 0)):
        raise ValueError('Expected finite, strictly increasing time samples starting at zero.')
    props = result["properties"] if result is not None else {}
    material = props.get("material", "Copper")
    melting_temp = float(props.get("melting_temp", 1085))
    ambient = float(temperatures[0])
    fig = create_cad_figure(float(temperatures[0]), separated=False,
                            diameter_mm=diameter_mm, length_mm=length_mm, material=material, melting_temp=melting_temp, ambient=ambient)
    vertices, _ = scaled_geometry('copper_element.stl', diameter_mm, length_mm)
    center = ((vertices.min(axis=0) + vertices.max(axis=0))/2).tolist()
    payload = json.dumps(dict(t=times.tolist(), T=temperatures.tolist(), melted=bool(melted), center=center, material=material, melting_temp=melting_temp, ambient=ambient, palette=thermal_palette(material)), allow_nan=False)
    if result is not None:
        extra = {k: np.asarray(result[k]).tolist() for k in ("analytical_temperature", "electrical_energy", "stored_energy", "heat_loss")}
        extra.update(power=float(result["power"]), resistance=float(result["properties"]["resistance"])*1000, tau=float(result["properties"]["tau"]))
        obj = json.loads(payload)
        obj.update(extra)
        payload = json.dumps(obj, allow_nan=False)
    script = "function initializeFuseLab() {\n" + JS.replace('__PAYLOAD__', payload).replace('__CHART_STYLE__', json.dumps(CHART_STYLE)).replace('__CHART_AXIS__', json.dumps(CHART_AXIS)) + "\n}\nif (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', initializeFuseLab, {once:true}); } else { initializeFuseLab(); }"
    chart = fig.to_html(full_html=False, include_plotlyjs=True, div_id='fuse-cad', post_script=script)
    return '''<!doctype html><html><head><meta charset="utf-8"><title>FuseLab renderer test</title>
<style>body{background:#0F172A;color:#F1F5F9;font:18px system-ui;margin:8px}button{background:#1E293B;color:white;border:1px solid #475569;border-radius:6px;padding:10px 18px;margin-right:8px;cursor:pointer;font:600 16px system-ui}button:hover:not(:disabled){border-color:#38BDF8}#start{background:#075985;border-color:#38BDF8}button:disabled{opacity:.4}progress{width:100%;accent-color:#38BDF8}#fuse-cad{border:1px solid #475569;border-radius:10px;overflow:hidden;box-sizing:border-box;margin:12px 0}.dashboard{display:grid;grid-template-columns:minmax(0, 1fr) minmax(0, 1fr);gap:14px;align-items:stretch;margin-top:12px}#metrics{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;align-content:stretch}.metric{background:#1E293B;border:1px solid #334155;border-radius:8px;padding:12px;min-width:0;display:flex;flex-direction:column;justify-content:center}.metric span{display:block;color:#CBD5E1;font-size:15px}.metric strong{display:block;font-size:clamp(18px,2vw,26px);overflow-wrap:anywhere;margin-top:5px;font-variant-numeric:tabular-nums}.metric:first-child strong{color:#FB923C}.metric:nth-child(2) strong{color:#38BDF8}#fuse-cad{margin:0!important}.charts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin-top:16px}@media(max-width:850px){.charts{grid-template-columns:1fr}}@media(max-width:700px){.dashboard{grid-template-columns:1fr}#metrics{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}}#readout{margin:8px 0;font-variant-numeric:tabular-nums}</style></head><body>
<h2>FuseLab — Live simulation</h2><button id="start">Start</button><button id="pause">Pause</button><button id="reset">Reset</button><button id="skip">Skip to end</button><label for="speed">Playback speed </label><select id="speed" style="background:#1E293B;color:white;padding:8px;border-radius:6px"><option value="0.5">0.5×</option><option value="1" selected>1×</option><option value="2">2×</option><option value="5">5×</option><option value="10">10×</option></select><div id="readout"></div><progress id="progress" max="1" value="0"></progress>''' + '<div class="dashboard"><div id="metrics">' + ''.join(f'<div class="metric"><span>{label}</span><strong id="{key}">—</strong></div>' for key,label in [("m-temp","Element temperature"),("m-time","Elapsed time"),("m-power","Pre-melt heating power"),("m-resistance","Electrical resistance"),("m-tau","Thermal time constant"),("m-stored","Stored thermal energy"),("m-loss","Convective heat loss"),("m-melt","Melting threshold")]) + '</div>' + chart + '</div><div class="charts"><div id="temp-chart"></div><div id="energy-chart"></div></div></body></html>'


JS = r'''
const data = __PAYLOAD__;
const gd = document.getElementById('fuse-cad');
const end = data.t[data.t.length-1], finish = end + (data.melted ? .9 : 0);
let elapsed=0, running=false, previous=0, busy=false, lastDraw=0, dirty=true;
const start=document.getElementById('start'), pause=document.getElementById('pause'), reset=document.getElementById('reset');
const skip=document.getElementById('skip'), speed=document.getElementById('speed');
let playbackRate=1;
speed.onchange=()=>{playbackRate=Number(speed.value);};
const palette=data.palette;
function color(T){const u=Math.max(0,Math.min(4,4*(T-data.ambient)/Math.max(data.melting_temp-data.ambient,1e-9))), i=Math.min(3,Math.floor(u));return 'rgb('+palette[i].map((v,j)=>Math.round(v+(palette[i+1][j]-v)*(u-i))).join(',')+')';}
function temperature(t){let a=0,b=data.t.length-1;while(b-a>1){let m=(a+b)>>1;if(data.t[m]<=t)a=m;else b=m;}return data.T[a]+(data.T[b]-data.T[a])*(t-data.t[a])/(data.t[b]-data.t[a]);}
function controls(){start.disabled=running||elapsed>=finish;start.textContent=elapsed>0?'Resume':'Start';pause.disabled=!running;skip.disabled=elapsed>=finish;}
start.onclick=()=>{running=true;previous=performance.now();controls();};
pause.onclick=()=>{running=false;dirty=true;controls();};
skip.onclick=()=>{running=false;elapsed=finish;dirty=true;controls();};
reset.onclick=()=>{running=false;elapsed=0;dirty=true;controls();};
const directions=Array.from({length:18},(_,i)=>{let z=1-2*(i+.5)/18,a=i*2.399963;return [Math.sqrt(1-z*z)*Math.cos(a),Math.sqrt(1-z*z)*Math.sin(a),z];});
let chartsReady=false, lastChart=-1;
function formatTime(t){
 if(t===0)return '0 s';
 if(t>=1)return t.toFixed(2)+' s';
 if(t>=1e-3)return (t*1e3).toFixed(2)+' ms';
 if(t>=1e-6)return (t*1e6).toFixed(2)+' µs';
 return (t*1e9).toPrecision(3)+' ns';
}
const timeScale=end>=1?1:end>=1e-3?1e3:end>=1e-6?1e6:1e9;
const timeUnit=timeScale===1?'s':timeScale===1e3?'ms':timeScale===1e6?'µs':'ns';
const chartStyle=__CHART_STYLE__, chartAxis=__CHART_AXIS__;
const layout=(title,y)=>({...chartStyle,title:{text:title,x:.5,font:{size:20}},xaxis:{...chartAxis,title:{...chartAxis.title,text:'Time ('+timeUnit+')'},range:[0,end*timeScale]},yaxis:{...chartAxis,title:{...chartAxis.title,text:y}},height:400,uirevision:'live'});
async function updateResults(t,T){
 if(data.power===undefined)return;
 const set=(id,value)=>{document.getElementById(id).textContent=value;};
 const sample=(key)=>{let a=0,b=data.t.length-1;while(b-a>1){let m=(a+b)>>1;if(data.t[m]<=t)a=m;else b=m;}return data[key][a]+(data[key][b]-data[key][a])*(t-data.t[a])/(data.t[b]-data.t[a]);};
 set('m-temp',T.toFixed(1)+' °C');set('m-time',formatTime(t));set('m-power',data.power.toFixed(2)+' W');set('m-resistance',data.resistance.toFixed(3)+' mΩ');set('m-tau',data.tau.toFixed(2)+' s');set('m-stored',sample('stored_energy').toPrecision(4)+' J');set('m-loss',sample('heat_loss').toPrecision(4)+' J');set('m-melt',data.melting_temp.toFixed(2)+' °C');
 if(chartsReady && Math.abs(t-lastChart)<.2 && t!==0 && t!==end)return;
 lastChart=t;
 let n=0;while(n+1<data.t.length && data.t[n+1]<=t)n++;
 const x=data.t.slice(0,n+1);if(t>x[x.length-1])x.push(t);
 const trace=(key,name)=>{let y=data[key].slice(0,n+1);if(x.length>y.length)y.push(data[key][n]+(data[key][n+1]-data[key][n])*(t-data.t[n])/(data.t[n+1]-data.t[n]));return {x:x.map(v=>v*timeScale),y,name,mode:'lines',line:{width:3}};};
 const temp=[trace('T','Numerical'),trace('analytical_temperature','Analytical')];temp[1].line={width:3,dash:'dash'};
 const energy=[trace('electrical_energy','Electrical input'),trace('stored_energy','Stored energy'),trace('heat_loss','Heat lost')];
 const tl=layout('Transient temperature response','Temperature (°C)');tl.shapes=[{type:'line',x0:0,x1:end*timeScale,y0:data.melting_temp,y1:data.melting_temp,line:{color:'#EF6464',dash:'dot',width:2}}];tl.annotations=[{xref:'paper',yref:'y',x:1,y:data.melting_temp,text:'Melting threshold',showarrow:false,xanchor:'right',yanchor:'bottom',font:{size:13,color:'#FCA5A5'}}];tl.yaxis.range=[Math.min(0,data.ambient),Math.max(data.melting_temp,...data.T)+Math.max(30,.08*(data.melting_temp-Math.min(0,data.ambient)))];
 if(!chartsReady){await Plotly.newPlot('temp-chart',temp,tl,{responsive:true});await Plotly.newPlot('energy-chart',energy,layout('Transient energy balance','Energy (J)'),{responsive:true});chartsReady=true;}
 else {await Plotly.restyle('temp-chart',{x:temp.map(v=>v.x),y:temp.map(v=>v.y)});await Plotly.restyle('energy-chart',{x:energy.map(v=>v.x),y:energy.map(v=>v.y)});}
}
async function draw(){
 const t=Math.min(elapsed,end), T=temperature(t), c=color(T), split=data.melted&&elapsed>=end, p=(elapsed-end)/.9, spark=split&&p<1;
 document.getElementById('readout').textContent=`${T.toFixed(1)} °C | ${formatTime(t)} / ${formatTime(end)} | ${split?'Melting onset':running?'Running':elapsed===0?'Ready':elapsed>=finish?'Complete':'Paused'}`;
 document.getElementById('progress').value=t/end;
 const intensity=Math.max(0,Math.min(1,((T-data.ambient)/Math.max(data.melting_temp-data.ambient,1e-9)-.35)/.65));
 await Plotly.restyle(gd,{color:c,visible:!split},[3]);
 await Plotly.restyle(gd,{visible:split,colorscale:[[[0,c],[1,c]],[[0,c],[1,c]]]},[4,5]);
 await Plotly.restyle(gd,{'line.color':c,opacity:[.08*intensity,.15*intensity,.35*intensity],visible:!split},[6,7,8]);
 if(spark){const xyz=[[],[],[]];for(const d of directions){for(let j=0;j<3;j++)xyz[j].push(data.center[j]+d[j]*(.3+3*p),data.center[j]+d[j]*(1+5*p),null);}
 await Plotly.restyle(gd,{x:[xyz[0]],y:[xyz[1]],z:[xyz[2]],opacity:1-p,visible:true},[9]);}
 else if(gd.data[9].visible)await Plotly.restyle(gd,{visible:false},[9]);
 await updateResults(t,T);
}
// Static title avoids a full layout update on each frame.
Plotly.relayout(gd,{'title.text':'FuseLab — '+data.material+' Thermal CAD Model'});
function frame(now){if(running){elapsed=Math.min(finish,elapsed+Math.max(0,now-previous)/1000*playbackRate);previous=now;dirty=true;if(elapsed>=finish){running=false;controls();}}
 if(dirty&&!busy&&now-lastDraw>=33){busy=true;dirty=false;lastDraw=now;draw().catch(e=>{running=false;controls();document.getElementById('readout').textContent='Rendering error: '+e.message;}).finally(()=>busy=false);}
 requestAnimationFrame(frame);}
controls();requestAnimationFrame(frame);
'''


if __name__ == '__main__':
    import webbrowser
    # Synthetic playback ONLY: not a thermodynamic calculation.
    t = np.linspace(0, 8, 241)
    T = 25 + 1060 * (t / t[-1])**1.25
    path = Path(__file__).resolve().with_name('renderer_test.html')
    path.write_text(build_live_html(t, T, melted=True), encoding='utf-8')
    print('Synthetic renderer test:', path)
    webbrowser.open(path.as_uri())
