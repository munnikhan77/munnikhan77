// Paints the background of the whole page once: node tools/nebula.mjs out.ppm
// Page units: x from -90 to 1090 (the panel is 0 to 1000), y from 0 to 5090.
import fs from 'fs';
const [,,out]=process.argv,Z=.5,W=590,H=2545;let s=20261;const R=()=>(s=(s*1664525+1013904223)%4294967296)/4294967296;
const A=Array.from({length:4096},()=>{const a=R()*6.283;return[Math.cos(a),Math.sin(a)]}),f=t=>t*t*t*(t*(t*6-15)+10);
const g=(x,y,o)=>{const X=Math.floor(x),Y=Math.floor(y),u=x-X,v=y-Y,d=(i,j)=>{const q=A[(((X+i)*131+(Y+j)*57+o*977)%4096+4096)%4096];return q[0]*(u-i)+q[1]*(v-j)},a=f(u),b=f(v);return(d(0,0)*(1-a)+d(1,0)*a)*(1-b)+(d(0,1)*(1-a)+d(1,1)*a)*b};
const F=(x,y,o,n=6)=>{let r=0,a=.5;for(let i=0;i<n;i++){r+=a*g(x,y,o+i);a*=.5;x*=2.03;y*=2.03}return r};
const sm=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};
// clouds in the open sky: x, y, radius x, radius y, colour, strength
const M=[150,44,132],P=[88,48,158],B=[44,92,168],K=[196,74,140];
const sky=[[-150,330,190,300,P,.9],[-90,470,110,150,K,.75],[1130,300,170,260,P,.8],[1180,420,120,200,B,.8],[-190,1250,150,260,P,.35],[1160,1750,150,330,P,.7],[1100,2020,120,230,B,.95],[1190,2150,100,160,M,.6],[-120,2560,170,280,M,.85],[-60,2900,120,300,B,.8],[-200,3080,130,240,P,.6],[1150,3050,150,260,P,.5],[1130,3330,100,160,M,.5],[-150,4050,160,260,B,.4],[1160,4600,190,420,P,.75],[-160,4800,150,240,P,.45]];
for(const c of sky){c[0]=c[0]<0?c[0]*.3-20:1020+(c[0]-1000)*.3;c[2]*=.8}
// mist inside the panel: behind the head and along the stairs
const mist=[[820,90,330,260,P,.75],[200,650,260,170,M,.6],[780,700,270,170,M,.8],[900,980,160,190,M,.6],[930,1700,140,170,P,.55],[930,1960,130,150,P,.5],[930,2200,130,150,M,.4],[930,2460,140,170,P,.5],[930,2750,140,170,P,.5],[930,3000,130,150,M,.4],[930,3240,130,150,P,.5],[930,3480,140,150,P,.5],[850,4210,170,110,P,.6],[90,4860,200,150,M,.65],[900,4870,200,150,P,.75]];
const b=Buffer.alloc(W*H*3);
for(let j=0;j<H;j++)for(let i=0;i<W;i++){const x=i/Z-90,y=j/Z,u=x/330,v=y/330,qx=F(u,v,1,5),qy=F(u+5,v,9,5),n=F(u*1.5+qx*2.1,v*1.5+qy*2.1,20)+.5,wisp=1-Math.abs(F(u*2.2+qx*2.6,v*2.2+qy*2.6,50,5))*3.6;
 // the panel melts into the sky at both sides, so there is no edge
 const layer=inn=>{const c=inn?[14+4*sm(0,500,x)*(1-sm(500,1000,x)),18+4*(1-Math.min(1,Math.abs(x-500)/500)),40+3*(1-Math.min(1,Math.abs(x-500)/500))]:[5+3*n,7+3*n,24+7*n];
 for(const[X,Y,rx,ry,col,k]of inn?mist:sky){const d=Math.hypot((x-X)/rx+qx*.9,(y-Y)/ry+qy*.9);if(d>1.5)continue;const fall=Math.pow(1-sm(0,1.5,d),1.5),t=inn?fall*k*(.12+.75*sm(.42,.8,n)*.7+.5*Math.pow(Math.max(0,wisp),2.4)*sm(.35,.7,n)):fall*k*(.12+1.25*sm(.36,.85,n)+.3*Math.pow(Math.max(0,wisp),3));for(let q=0;q<3;q++)c[q]+=(inn?col[q]*.8+26:col[q])*t*(inn?.95:.66)}return c};
 const p=sm(-90,110,x)*(1-sm(890,1090,x)),c1=p>0?layer(true):[0,0,0],c2=p<1?layer(false):[0,0,0],c=[0,1,2].map(q=>c1[q]*p+c2[q]*(1-p));
 const o=(j*W+i)*3,e=R()*1.4;for(let q=0;q<3;q++)b[o+q]=Math.min(255,c[q]+e)}
fs.writeFileSync(out,Buffer.concat([Buffer.from(`P6 ${W} ${H} 255\n`),b]));
