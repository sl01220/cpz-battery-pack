"""Builds internals.html: the two internal layouts from make_internals.py in a standalone three.js viewer."""
import base64, json, os
H = os.path.dirname(os.path.abspath(__file__))
rep = json.load(open(os.path.join(H, '_int-report.json')))
files = {'B': ['_sty-cpz-back.stl'], 'A': ['_int-A-back.stl'], 'C': ['_int-C-back.stl']}
D = {}
for L in 'ABC':
    for k in ('bat', 'pcb', 'metal', 'chip', 'small', 'wire', 'clash'):
        f = f'_int-{L}-{k}.stl'
        if os.path.exists(os.path.join(H, f)):
            D[f'{L}-{k}'] = base64.b64encode(open(os.path.join(H, f), 'rb').read()).decode()
    D[f'{L}-shell'] = base64.b64encode(open(os.path.join(H, files[L][0]), 'rb').read()).decode()


def rows(r):
    if not r:
        return '<b class=ok>Everything fits: no clashes.</b>'
    names = {'shell': 'the shell', 'plate': 'the plate', 'battery': 'the battery', 'board': 'the board', 'port': 'the port', 'wires': 'the wires'}
    return '<b class=bad>Does not fit:</b><br>' + '<br>'.join(f'{names[a].capitalize()} runs into {names[b]} ({v:.0f} mm&sup3;)' for a, b, v in r)


INFO = {
    'B': f"""<h3>1 &nbsp;Your plan: board on the right</h3>Battery stays left. Separate USB-C port in today's charging hole,
wires run under the battery to the board.<br><br>{rows(rep['B'])}<br><br>The right-hand corner is where the two LEGO pin tubes
(fixed by the CPZ's own holes) and the plate's two screw posts are, so the board has nowhere to lie. Its lower edge would also
still go under the battery. Red = clash.""",
    'A': f"""<h3>2 &nbsp;Board on the left (as now)</h3>The board's own USB-C uses today's charging hole. Battery slid
{rep['slide']} mm towards the far end and lifted 1.6 mm, pack {rep['TA']} mm thick (now {rep['TB']}).<br><br>{rows(rep['A'])}
<br><br>The USB-C sits beside the battery's end, the chip and LEDs fit in the 1.6 mm under it. Still to do: reshape the camera
notch for the thicker pack.""",
    'C': f"""<h3>3 &nbsp;Two ports stacked on the left</h3>As 2, plus a small USB-C board lying on top of the charger's own
USB-C: bottom port = CHARGE IN, top port = 5V OUT for the right-angle cable to the CPZ. Two short wires from the top port to the
charger's 5V pads.<br><br>{rows(rep['C'])}<br><br>Top socket centre {rep['w_out']} mm off the CPZ back. The top board rests on the
lower socket (a bit of foam tape). Port board size is a common type: ASSUMED until yours arrives.""",
}
html = r"""<!doctype html><meta charset=utf-8><title>CPZ battery pack: internals</title>
<style>html,body{margin:0;height:100%;background:#07090d;color:#fff;font:15px system-ui,sans-serif;overflow:hidden}
#bar{position:fixed;left:12px;top:12px;display:flex;gap:8px;flex-wrap:wrap}
button{font:inherit;border:0;border-radius:999px;padding:8px 16px;background:#2a2a2a;color:#fff;cursor:pointer}button.on{background:#fff;color:#000}
#info{position:fixed;right:12px;top:12px;width:340px;background:#16181c;border-radius:14px;padding:4px 16px 14px;line-height:1.45;color:#ddd}
#info h3{margin:12px 0 8px;color:#fff}.ok{color:#5ee08f}.bad{color:#ff5a5a}
#key{position:fixed;left:14px;top:62px;background:#16181cdd;border-radius:14px;padding:10px 14px;line-height:1.7}
#key i{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:8px;vertical-align:-1px}
#hint{position:fixed;left:14px;bottom:12px;color:#999}</style>
<div id=bar></div><div id=info></div>
<div id=key><i style="background:#4a86d8"></i>battery<br><i style="background:#1f8a4c"></i>boards (charger + port)<br><i style="background:#c8c8cc"></i>USB-C sockets, inductor<br><i style="background:#202020;border:1px solid #666"></i>8-pin chip<br><i style="background:#d9a066"></i>capacitors, LEDs, resistors<br><i style="background:#ff8a00"></i>wires<br><i style="background:#ff2020"></i>CLASH</div>
<div id=hint>Seen from the back, as you hold the pack. Drag: turn &nbsp; Right-drag: move &nbsp; Wheel: zoom &nbsp; 1 2 3: layouts &nbsp; S: show / hide the shell &nbsp; R: reset view</div>
<script type=importmap>{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"}}</script>
<script type=module>
import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {STLLoader} from 'three/addons/loaders/STLLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const D=__DATA__, INFO=__INFO__;
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setPixelRatio(devicePixelRatio);r.setSize(innerWidth,innerHeight);
r.toneMapping=THREE.ACESFilmicToneMapping;document.body.appendChild(r.domElement);
const sc=new THREE.Scene();sc.background=new THREE.Color(0x07090d);
sc.environment=new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(),0.04).texture;
const cam=new THREE.PerspectiveCamera(35,innerWidth/innerHeight,1,2000);
const ct=new OrbitControls(cam,r.domElement);ct.enableDamping=true;
const hl=new THREE.DirectionalLight(0xffffff,1.6);cam.add(hl);sc.add(cam);
const MAT={shell:{color:0x9aa0aa,transparent:true,opacity:0.22,depthWrite:false,roughness:0.5,metalness:0.2,side:THREE.DoubleSide},
 bat:{color:0x4a86d8,transparent:true,opacity:0.6,roughness:0.6},pcb:{color:0x1f8a4c,roughness:0.6},
 metal:{color:0xc8c8cc,metalness:0.9,roughness:0.3},chip:{color:0x202020,roughness:0.5},small:{color:0xd9a066,roughness:0.6},
 wire:{color:0xff8a00,roughness:0.5},clash:{color:0xff2020,emissive:0xaa0000,roughness:0.4}};
const G={A:new THREE.Group(),B:new THREE.Group(),C:new THREE.Group()};sc.add(G.A,G.B,G.C);let shellOn=true;const shells=[];
for(const [k,b64] of Object.entries(D)){const [L,part]=k.split('-');
 const g=new STLLoader().parse(Uint8Array.from(atob(b64),c=>c.charCodeAt(0)).buffer);g.computeVertexNormals();
 const m=new THREE.Mesh(g,new THREE.MeshStandardMaterial(MAT[part]));if(part==='shell'){m.renderOrder=10;shells.push(m)}
 if(part==='clash')m.renderOrder=20;G[L].add(m)}
function reset(){cam.up.set(0,1,0);cam.position.set(25,-70,150);ct.target.set(0,0,6);ct.update()}
const bar=document.getElementById('bar'),info=document.getElementById('info');
const L=[['B','1  Board on the right'],['A','2  Board on the left, battery slid'],['C','3  Two ports stacked on the left']];
function show(i){L.forEach(([k],j)=>G[k].visible=j===i);info.innerHTML=INFO[L[i][0]];[...bar.children].forEach((b,j)=>b.className=j===i?'on':'')}
L.forEach(([k,t],i)=>{const b=document.createElement('button');b.textContent=t;b.onclick=()=>show(i);bar.appendChild(b)});
addEventListener('keydown',e=>{if(e.key==='1')show(0);if(e.key==='2')show(1);if(e.key==='3')show(2);if(e.key==='s'||e.key==='S'){shellOn=!shellOn;shells.forEach(m=>m.visible=shellOn)}if(e.key==='r'||e.key==='R')reset()});
addEventListener('resize',()=>{cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();r.setSize(innerWidth,innerHeight)});
const q=new URLSearchParams(location.search);reset();if(q.get('cam')){const c=q.get('cam').split(',').map(Number);cam.position.set(c[0],c[1],c[2]);ct.target.set(c[3],c[4],c[5]);ct.update()}show(+(q.get('l')||0));if(q.get('noshell')){shellOn=false;shells.forEach(m=>m.visible=false)}
(function loop(){requestAnimationFrame(loop);ct.update();r.render(sc,cam)})();
</script>"""
html = html.replace('__DATA__', json.dumps(D)).replace('__INFO__', json.dumps(INFO))
open(os.path.join(H, 'internals.html'), 'w').write(html)
print('internals.html', round(len(html) / 1e6, 1), 'MB')
