from pathlib import Path
import base64
import json
import streamlit as st
import streamlit.components.v1 as components

ROOT = Path(__file__).parent
STL_PATH = ROOT / "assets" / "maqueta_ciudad_agricola.stl"

st.set_page_config(page_title="Ciudad Agrícola 3D", page_icon="🌱", layout="wide")
st.title("🌱 Ciudad Agrícola 3D")
st.caption("Gemelo digital interactivo · Versión 1.0 · Visualización basada en tu geometría STL")

if not STL_PATH.exists():
    st.error("No se encuentra assets/maqueta_ciudad_agricola.stl. Comprueba que el archivo esté incluido en el repositorio.")
    st.stop()

with st.sidebar:
    st.header("Panel de simulación")
    st.markdown("**Capas animadas**")
    vehicles = st.checkbox("🚗 Vehículos", True)
    people = st.checkbox("🚶 Personas", True)
    vegetation = st.checkbox("🌳 Árboles y viento", True)
    irrigation = st.checkbox("💧 Agua y riego", True)
    st.divider()
    st.markdown("**Ambiente**")
    daylight = st.select_slider("Iluminación", options=["Amanecer", "Día", "Atardecer", "Noche"], value="Día")
    wind = st.slider("Intensidad del viento", 0, 100, 55, help="Anima el movimiento de las copas de los árboles añadidos.")
    speed = st.slider("Velocidad de animación", 0.1, 3.0, 1.0, 0.1)
    detail = st.select_slider("Calidad", options=["Ligera", "Alta"], value="Alta")
    st.divider()
    st.info("La maqueta STL se mantiene intacta. Los elementos animados son capas demostrativas independientes.")

st.markdown("Explora la maqueta con el ratón: arrastra para orbitar, rueda para acercar o alejar y clic derecho para desplazar.")

stl_b64 = base64.b64encode(STL_PATH.read_bytes()).decode("ascii")
config = {
    "vehicles": vehicles, "people": people, "vegetation": vegetation,
    "irrigation": irrigation, "daylight": daylight, "wind": wind / 100,
    "speed": speed, "quality": detail
}
config_json = json.dumps(config)

html = r'''<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#dce8e4;font-family:Arial,sans-serif}
#view{width:100%;height:100%;display:block}#hud{position:absolute;left:14px;top:12px;color:#18352f;background:rgba(255,255,255,.82);padding:9px 12px;border-radius:10px;font-size:12px;line-height:1.5;box-shadow:0 2px 12px #0002;pointer-events:none}
#buttons{position:absolute;right:12px;top:12px;display:flex;gap:6px}button{border:0;border-radius:8px;padding:8px 11px;background:#173f35;color:white;cursor:pointer;font-weight:600}button:hover{background:#286b57}
#loading{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;background:#e7efeb;color:#173f35;font-weight:700;font-size:17px;z-index:5}
#err{color:#9b2525;max-width:80%;text-align:center}
</style></head><body>
<div id="loading">Cargando maqueta 3D…</div><div id="hud">CIUDAD AGRÍCOLA · GEMELO DIGITAL<br><span id="status">Preparando escena</span></div>
<div id="buttons"><button id="pause">Pausar</button><button id="home">Vista inicial</button></div><canvas id="view"></canvas>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/build/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/loaders/STLLoader.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
<script>
const CFG=__CONFIG__;
const STL_DATA='data:application/octet-stream;base64,__STL__';
const canvas=document.getElementById('view');
const renderer=new THREE.WebGLRenderer({canvas,antialias:CFG.quality==='Alta',alpha:false});
renderer.setPixelRatio(Math.min(window.devicePixelRatio||1, CFG.quality==='Alta'?2:1));
renderer.setSize(window.innerWidth,window.innerHeight);renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
renderer.outputEncoding=THREE.sRGBEncoding;
const scene=new THREE.Scene();
const palette={Amanecer:0xf0c9a0,Día:0xdce8e4,Atardecer:0xd99b79,Noche:0x142535};
scene.background=new THREE.Color(palette[CFG.daylight]);
const camera=new THREE.PerspectiveCamera(45,window.innerWidth/window.innerHeight,0.1,3000);camera.up.set(0,0,1);
const controls=new THREE.OrbitControls(camera,renderer.domElement);controls.enableDamping=true;controls.dampingFactor=.06;
const hemi=new THREE.HemisphereLight(CFG.daylight==='Noche'?0x647b9b:0xffffff,0x59634e,CFG.daylight==='Noche'?.8:1.25);scene.add(hemi);
const sun=new THREE.DirectionalLight(CFG.daylight==='Noche'?0x9bb8ff:0xfff0d4,CFG.daylight==='Noche'?.65:1.35);sun.position.set(-100,-120,180);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);scene.add(sun);
const ground=new THREE.Mesh(new THREE.PlaneGeometry(1000,1000),new THREE.MeshStandardMaterial({color:CFG.daylight==='Noche'?0x24372f:0x9aaf8d,roughness:1}));ground.position.z=-1.2;ground.receiveShadow=true;scene.add(ground);
let city=null, anim=[], treeGroups=[], waterMats=[], running=true, frame=0, baseTarget=new THREE.Vector3();
function material(color,rough=.8){return new THREE.MeshStandardMaterial({color,roughness:rough});}
function addBox(parent,w,h,d,color,x,y,z){let m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),material(color));m.position.set(x,y,z);m.castShadow=true;m.receiveShadow=true;parent.add(m);return m;}
function seeded(i){let x=Math.sin(i*127.1+8.7)*43758.5453;return x-Math.floor(x);}
function makeTree(x,y,z,i){let g=new THREE.Group();g.position.set(x,y,z);let trunk=new THREE.Mesh(new THREE.CylinderGeometry(.35,.5,3.5,7),material(0x76543b));trunk.position.z=1.75;g.add(trunk);let crown=new THREE.Mesh(new THREE.IcosahedronGeometry(2.2,1),material(i%2?0x397b45:0x568c4c));crown.position.z=4.4;crown.scale.set(1,1,1.25);crown.castShadow=true;g.add(crown);scene.add(g);treeGroups.push(g);}
function makeCar(x,y,z,color,i){let g=new THREE.Group();g.position.set(x,y,z);addBox(g,4.6,2.1,1.45,color,0,0,.95);addBox(g,2.3,1.8,.95,0xb8d3d9,0,0,2.05);for(let sx of [-1.5,1.5])for(let sy of [-1,1]){let w=new THREE.Mesh(new THREE.CylinderGeometry(.48,.48,.3,12),material(0x202326));w.rotation.x=Math.PI/2;w.position.set(sx,sy*1.05,.55);g.add(w);}scene.add(g);anim.push({obj:g,type:'car',phase:i*.9});}
function makePerson(x,y,z,i){let g=new THREE.Group();g.position.set(x,y,z);let shirt=material([0xd65b45,0x376a9b,0xe1b94b,0x6c5595][i%4]);let body=new THREE.Mesh(new THREE.CylinderGeometry(.42,.52,1.7,8),shirt);body.position.z=1.35;g.add(body);let head=new THREE.Mesh(new THREE.SphereGeometry(.42,10,8),material(0xd7a77e));head.position.z=2.45;g.add(head);scene.add(g);anim.push({obj:g,type:'person',phase:i*1.7});}
function addWater(x,y,z,len,angle,i){let m=new THREE.Mesh(new THREE.BoxGeometry(len,.55,.08),new THREE.MeshStandardMaterial({color:0x35bce8,transparent:true,opacity:.62,metalness:.2,roughness:.2}));m.position.set(x,y,z);m.rotation.z=angle;scene.add(m);waterMats.push(m.material);}
new THREE.STLLoader().load(STL_DATA,geometry=>{
 geometry.computeBoundingBox();geometry.computeVertexNormals();const b=geometry.boundingBox;const size=new THREE.Vector3();b.getSize(size);const center=new THREE.Vector3();b.getCenter(center);
 // Se conserva la geometría y sus coordenadas; solo se centra el objeto para facilitar la navegación.
 geometry.translate(-center.x,-center.y,-center.z);
 const mesh=new THREE.Mesh(geometry,new THREE.MeshStandardMaterial({color:0xb9b8ad,metalness:.08,roughness:.78,side:THREE.DoubleSide}));mesh.castShadow=true;mesh.receiveShadow=true;scene.add(mesh);city=mesh;
 const sx=size.x,sy=size.y,sz=size.z, floorZ=-center.z+.4;
 const maxDim=Math.max(sx,sy,sz);camera.position.set(maxDim*1.25,-maxDim*1.5,maxDim*1.1);controls.target.set(0,0,0);controls.update();baseTarget.copy(controls.target);
 // Capas demostrativas distribuidas alrededor del perímetro, sin editar el STL.
 if(CFG.vegetation){for(let i=0;i<18;i++){let a=i/18*Math.PI*2;let rx=sx*.43,ry=sy*.43;makeTree(Math.cos(a)*rx,Math.sin(a)*ry,floorZ,i);}}
 if(CFG.vehicles){for(let i=0;i<4;i++)makeCar(0,0,floorZ+0.15,[0xc84f3d,0x315e91,0xe0b84e,0xeeeeea][i],i);}
 if(CFG.people){for(let i=0;i<8;i++)makePerson((seeded(i)-.5)*sx*.65,(seeded(i+30)-.5)*sy*.65,floorZ,i);}
 if(CFG.irrigation){for(let i=0;i<5;i++){let y=(i-2)*sy*.12;addWater(-sx*.24,y,floorZ+.08,sx*.43,0,i);}}
 document.getElementById('loading').style.display='none';document.getElementById('status').textContent=`STL cargado · ${sx.toFixed(1)} × ${sy.toFixed(1)} × ${sz.toFixed(1)} unidades · capas animadas activas`;
},undefined,error=>{document.getElementById('loading').innerHTML='<div id="err">No se pudo cargar la maqueta. Comprueba la conexión a internet para descargar Three.js.</div>';console.error(error);});
let last=0;
function animate(t){requestAnimationFrame(animate);let dt=Math.min((t-last)/1000,.05);last=t;if(running){frame+=dt*CFG.speed;
 treeGroups.forEach((g,i)=>{g.rotation.x=Math.sin(frame*1.8+i)*CFG.wind*.10;g.rotation.y=Math.cos(frame*1.5+i*.7)*CFG.wind*.08;});
 anim.forEach(a=>{if(a.type==='car'){let ang=frame*.28+a.phase;let rx=Math.max(8, (city.geometry.boundingBox.max.x-city.geometry.boundingBox.min.x)*.31);let ry=Math.max(8,(city.geometry.boundingBox.max.y-city.geometry.boundingBox.min.y)*.31);a.obj.position.x=Math.cos(ang)*rx;a.obj.position.y=Math.sin(ang)*ry;a.obj.rotation.z=ang+Math.PI/2;}else{let q=frame*.55+a.phase;a.obj.position.x+=Math.sin(q)*dt*.45;a.obj.position.y+=Math.cos(q*.8)*dt*.35;a.obj.rotation.z=Math.sin(q)*.12;}});
 waterMats.forEach((m,i)=>{m.opacity=.45+.22*(.5+.5*Math.sin(frame*2+i));});}
 controls.update();renderer.render(scene,camera);}
requestAnimationFrame(animate);
document.getElementById('pause').onclick=()=>{running=!running;document.getElementById('pause').textContent=running?'Pausar':'Reanudar';};
document.getElementById('home').onclick=()=>{let d=Math.max(city?city.geometry.boundingBox.max.x-city.geometry.boundingBox.min.x:150,150);camera.position.set(d*1.25,-d*1.5,d*1.1);controls.target.copy(baseTarget);controls.update();};
window.addEventListener('resize',()=>{camera.aspect=window.innerWidth/window.innerHeight;camera.updateProjectionMatrix();renderer.setSize(window.innerWidth,window.innerHeight);});
</script></body></html>'''
html = html.replace("__CONFIG__", config_json).replace("__STL__", stl_b64)
components.html(html, height=760, scrolling=False)

with st.expander("Acerca de esta versión"):
    st.write("La malla original se carga directamente desde el archivo STL. Los árboles, personas, vehículos y canales de agua son objetos 3D añadidos como demostración. Sus posiciones son iniciales y configurables en futuras versiones; no representan todavía infraestructura real ni un trazado vial extraído automáticamente de la maqueta.")
    st.write("Las dimensiones se muestran en unidades del STL, porque el archivo no declara si son milímetros, centímetros o metros.")
