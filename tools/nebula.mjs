// Paints the nebula behind the whole page once: node tools/nebula.mjs out.ppm width height
import fs from 'fs';
const [,,out,w,h]=process.argv,W=+w,H=+h;let s=20261;const R=()=>(s=(s*1664525+1013904223)%4294967296)/4294967296;
const A=Array.from({length:4096},()=>{const a=R()*6.283;return[Math.cos(a),Math.sin(a)]}),f=t=>t*t*t*(t*(t*6-15)+10);
const g=(x,y,o)=>{const X=Math.floor(x),Y=Math.floor(y),u=x-X,v=y-Y,d=(i,j)=>{const q=A[(((X+i)*131+(Y+j)*57+o*977)%4096+4096)%4096];return q[0]*(u-i)+q[1]*(v-j)},a=f(u),b=f(v);return(d(0,0)*(1-a)+d(1,0)*a)*(1-b)+(d(0,1)*(1-a)+d(1,1)*a)*b};
const F=(x,y,o,n=6)=>{let r=0,a=.5;for(let i=0;i<n;i++){r+=a*g(x,y,o+i);a*=.52;x*=2.03;y*=2.03}return r};
const sm=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)},b=Buffer.alloc(W*H*3);
const C=[[168,62,160],[86,52,176],[38,104,190]];
for(let j=0;j<H;j++)for(let i=0;i<W;i++){const x=i/W,y=j/W,qx=F(x*2.6,y*2.6,1),qy=F(x*2.6+5,y*2.6,9),n=F(x*3+qx*2.2,y*3+qy*2.2,20)+.5,big=F(x*1.5+3,y*1.5,40,3)+.5,hue=F(x*1.9+qx,y*1.9+8,60,3)*1.9+.5;
 const side=1-sm(.0,.26,Math.min(x,1-x)-.04),den=Math.pow(sm(.40,.88,n*.62+big*.48),1.35)*(.26+.95*side);
 const k=Math.min(1.999,Math.max(0,hue*2)),z=k|0,t=k-z,core=Math.pow(den,2.2)*.55,o=(j*W+i)*3;
 for(let c=0;c<3;c++){const base=[6,9,27][c]+[5,6,16][c]*x,col=C[z][c]*(1-t)+C[z+1][c]*t;b[o+c]=Math.min(255,base+col*den*.95+255*core*.35+R()*1.6)}}
fs.writeFileSync(out,Buffer.concat([Buffer.from(`P6 ${W} ${H} 255\n`),b]));
