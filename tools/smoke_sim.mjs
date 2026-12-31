import fs from 'fs';
// 2D smoke: page area x 150..950, y -250..250. Velocity grid VxW, dye grid twice as fine.
const V=256,H=224,Z=2,DV=V*Z,DH=H*Z,C=800/V;const N=V*H,M=DV*DH;
let u=new Float32Array(N),v=new Float32Array(N),u2=new Float32Array(N),v2=new Float32Array(N),p=new Float32Array(N),q=new Float32Array(N),dv=new Float32Array(N),w=new Float32Array(N),d=new Float32Array(M),a=new Float32Array(M),b=new Float32Array(M);
const smp=(f,W,h,x,y)=>{x=x<0?0:x>W-1.001?W-1.001:x;y=y<0?0:y>h-1.001?h-1.001:y;const i=x|0,j=y|0,s=x-i,t=y-j,k=j*W+i;return (f[k]*(1-s)+f[k+1]*s)*(1-t)+(f[k+W]*(1-s)+f[k+W+1]*s)*t};
const arc=[[388,175],[430,125],[488,95],[530,84],[568,80],[600,98],[632,128],[660,168],[684,215]];const em=[];
for(let i=0;i<arc.length-1;i++)for(let k=0;k<10;k++){const t=k/10;em.push([(arc[i][0]+(arc[i+1][0]-arc[i][0])*t-150)/C,(arc[i][1]+(arc[i+1][1]-arc[i][1])*t+450)/C])}
const n1=(x,t)=>Math.sin(x*1.9+t*.9)+Math.sin(x*3.7-t*1.3+1)+Math.sin(x*7.1+t*1.7+2)*.7+Math.sin(x*13.3-t*2.1)*.5;
const dt=.1;let time=0;
function step(){time+=dt;
 em.forEach(([ex,ey],i)=>{const s=i/em.length*6,k=Math.max(0,n1(s,time*.8)*.45+.42),mid=.55+.45*Math.sin(i/em.length*Math.PI);
  for(let j=-3;j<=3;j++)for(let l=-3;l<=3;l++){const X=Math.round(ex+l),Y=Math.round(ey+j);if(X<1||X>V-2||Y<1||Y>H-2)continue;const g=Math.exp(-(j*j+l*l)/3);v[Y*V+X]-=g*k*mid*2.1*dt;u[Y*V+X]+=g*Math.sin(s*5+time*2.3)*.9*dt}
  for(let j=-5;j<=5;j++)for(let l=-5;l<=5;l++){const X=Math.round(ex*Z+l),Y=Math.round(ey*Z+j);if(X<0||X>=DV||Y<0||Y>=DH)continue;d[Y*DV+X]+=Math.exp(-(j*j+l*l)/7)*k*mid*.55*dt}});
 for(let j=1;j<H-1;j++)for(let i=1;i<V-1;i++){const k=j*V+i;v[k]-=d[j*Z*DV+i*Z]*3.4*dt;u[k]+=(Math.sin(j*.055+time*.35)*.10+Math.sin(j*.13-time*.6)*.07)*Math.min(1,d[j*Z*DV+i*Z]*3)*dt*4;w[k]=(v[k+1]-v[k-1]-u[k+V]+u[k-V])*.5}
 for(let j=2;j<H-2;j++)for(let i=2;i<V-2;i++){const k=j*V+i,x=(Math.abs(w[k+1])-Math.abs(w[k-1]))*.5,y=(Math.abs(w[k+V])-Math.abs(w[k-V]))*.5,l=Math.hypot(x,y)+1e-4;u[k]+=y/l*w[k]*.55*dt;v[k]-=x/l*w[k]*.55*dt}
 for(let k=V+1;k<N-V-1;k++)dv[k]=-.5*(u[k+1]-u[k-1]+v[k+V]-v[k-V]);
 for(let it=0;it<36;it++){for(let j=1;j<H-1;j++)for(let i=1;i<V-1;i++){const k=j*V+i;q[k]=(p[k-1]+p[k+1]+p[k-V]+p[k+V]+dv[k])*.25}[p,q]=[q,p]}
 for(let j=1;j<H-1;j++)for(let i=1;i<V-1;i++){const k=j*V+i;u[k]-=.5*(p[k+1]-p[k-1]);v[k]-=.5*(p[k+V]-p[k-V])}
 const S=10; // velocity is cells per 1/S s
 for(let j=0;j<H;j++)for(let i=0;i<V;i++){const k=j*V+i,x=i-u[k]*dt*S,y=j-v[k]*dt*S;u2[k]=smp(u,V,H,x,y)*.996;v2[k]=smp(v,V,H,x,y)*.996}[u,u2]=[u2,u];[v,v2]=[v2,v];
 const adv=(src,dst,s)=>{for(let j=0;j<DH;j++)for(let i=0;i<DV;i++){const vx=smp(u,V,H,i/Z,j/Z)*Z*dt*S*s,vy=smp(v,V,H,i/Z,j/Z)*Z*dt*S*s;dst[j*DV+i]=smp(src,DV,DH,i-vx,j-vy)}};
 adv(d,a,1);adv(a,b,-1); // MacCormack keeps the wisps sharp
 for(let j=1;j<DH-1;j++)for(let i=1;i<DV-1;i++){const k=j*DV+i;let r=a[k]+.5*(d[k]-b[k]);const lo=Math.min(a[k-1],a[k+1],a[k-DV],a[k+DV],a[k]),hi=Math.max(a[k-1],a[k+1],a[k-DV],a[k+DV],a[k]);b[k]=Math.min(hi,Math.max(lo,r))*.9935}[d,b]=[b,d]}
for(let i=0;i<330;i++)step();let mv=0;for(const x of v)mv=Math.min(mv,x);console.log('rise px/s',(-mv*10*C).toFixed(0));
const F=40,X=12,fr=[];for(let f=0;f<F+X;f++){step();fr.push(Float32Array.from(d))}
const so=Float32Array.from(fr[20]).filter(x=>x>.004).sort(),top=so[so.length*.985|0];
for(let f=0;f<F;f++){const o=Buffer.alloc(M);for(let k=0;k<M;k++){let c=fr[f][k];if(f<X)c=c*f/X+fr[f+F][k]*(1-f/X);o[k]=255*Math.pow(Math.min(1,c/top),.8)}fs.writeFileSync(`smk/${String(f).padStart(2,'0')}.pgm`,Buffer.concat([Buffer.from(`P5 ${DV} 320 255\n`),o.subarray(DV*(DH-320))]))}
