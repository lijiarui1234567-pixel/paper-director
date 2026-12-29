const PT=(()=>{
 const c=ctx,red='#ae3727',navy='#183f39',cream='#fff2d4',ink='#31251e',gold='#edbd65'
 const clamp=u=>Math.max(0,Math.min(1,u)),pop=t=>{let u=clamp(t/.34)-1;return 1+2.45*u**3+1.45*u*u}
 function at(x,y,angle,k,draw){if(k<=0)return;c.save();c.translate(x,y);c.rotate(angle);c.scale(k,k);draw();c.restore()}
 function box(x,y,w,h,color,r=0){c.fillStyle=color;c.beginPath();c.roundRect(x-w/2,y-h/2,w,h,r);c.fill()}
 function text(s,x,y,n,color,w){c.font='800 '+n+'px "PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif';c.textAlign='center';c.textBaseline='middle';c.fillStyle=color;c.fillText(s,x,y,w)}
 function paper(w,h,color){
  c.save();c.shadowColor='#39160555';c.shadowOffsetY=H*.005;c.shadowBlur=H*.007
  c.beginPath()
  for(let j=0;j<4;j++)for(let i=0;i<55;i++){let u=i/55-.5,d=1.35*Math.sin(i*23.7+j);c.lineTo([w*u,w/2+d,-w*u,-w/2+d][j],[-h/2+d,h*u,h/2+d,-h*u][j])}
  c.closePath();c.fillStyle=color;c.fill();c.restore()
 }
 function path(points,color,n){c.beginPath();for(const [x,y] of points)c.lineTo(x,y);c.lineJoin=c.lineCap='round';c.lineWidth=n;c.strokeStyle=color;c.stroke()}
 let grain
 function sheet(w,h){
  if(!grain){grain=document.createElement('canvas');grain.width=520;grain.height=520;let g=grain.getContext('2d'),a=g.createImageData(520,520)
   for(let i=0;i<a.data.length;i+=4){let v=Math.random()*255;a.data.set([v,v,v,33],i)}g.putImageData(a,0,0)}
  let grd=c.createLinearGradient(0,0,w,h);grd.addColorStop(0,'#c18c60');grd.addColorStop(1,'#815038');box(w/2,h/2,w,h,grd);c.fillStyle=c.createPattern(grain,'repeat');c.fillRect(0,0,w,h)
 }
 function draw({W,H,s,src,progress,local,t}){
  const m=Math.min(W,H)/540,w=W/m,h=H/m,land=w>h
  c.scale(m,m)
  if(s.art==='clean')return
  if(s.person==='full'){
   const z=1+.065*progress
   c.drawImage(src,(1-z)*w/2,(1-z)*h*.35,w*z,h*z)
   if(s.art==='push')return
   let [x,y]=s.anchor||[.5,.17],isStamp=s.art==='stamp'
   at(x*w,y*h,isStamp?-.075:-.04,pop(local),()=>{
    let width=Math.min(w*.82,Math.max(230,s.title.length*46+48))
    paper(width,88,isStamp?red:cream)
    if(isStamp){c.strokeStyle=cream;c.lineWidth=2;c.strokeRect(-width/2+6,-38,width-12,76)}
    text(s.title,0,0,46,isStamp?cream:ink,width-34)
    if(!isStamp)box(-width/2+6,0,12,88,red)
   })
   if(s.detail)at(x*w+20,y*h+72,.04,pop(local-(s.delay??.32)),()=>{let width=Math.min(w*.73,Math.max(175,s.detail.length*35+40));paper(width,59,navy);text(s.detail,0,0,33,cream,width-25)})
   return
  }
  let slide=1-clamp(local/.34)
  if(slide){c.drawImage(src,0,0,w,h);c.translate(w*slide**3,0)}
  sheet(w,h)
  let l=w*.09,r=w*.91,top=h*.12,bottom=h*.79
  if(s.box){let [x,y,d]=s.box
   if(land){if(x>.5)r=w*x-d*270-24;else l=w*x+d*270+24}
   else if(y>.5)bottom=h*y-d*270-22;else top=h*y+d*270+22}
  let cx=(l+r)/2,width=r-l
  if(width<220||bottom-top<210)throw Error('No room for graphics. Move or shrink inset.')
  at(cx,top+26,-.023,pop(local+.08),()=>{paper(width,72,cream);text(s.title,0,1,37,ink,width-32);box(-width*.36,-36,88,17,'#e9c578d9')})
  const n=s.items.length,rowTop=top+83,rh=(bottom-rowTop)/n,flow=s.art==='flow',versus=s.art==='compare'
  if(rh<58)throw Error('Split crowded scene at '+s.start)
  for(let i=0;i<n;i++){
   let item=s.items[i],d=t-item.at,cy=rowTop+rh*(i+.5),color=versus&&!i?red:navy
   if(d<0){c.save();text(String(i+1).padStart(2,'0'),cx,cy,30,'#fff1c79e',90);c.setLineDash([5,7]);c.strokeStyle='#fff4d77a';c.strokeRect(l+6,cy-rh*.39,width-12,rh*.78);c.restore();continue}
   at(cx+42*(1-clamp(d/.3)),cy,(i%2?-.019:.018),pop(d),()=>{
    let bh=Math.min(138,rh*.81)
    paper(width,bh,i%2?'#e1e8cf':'#f8e6c0')
    let radius=Math.min(31,bh*.31)
    box(-width/2+47,0,2*radius,2*radius,color,radius)
    const symbols={
      task:'M-13 -15H13V16H-13Z M-6 -15V-19H6V-15 M-7 0L-2 5 7 -5',
      work:'M-18 -10H18V14H-18Z M-8 -10V-16H8V-10 M-18 -3Q0 6 18 -3 M0 0V5',
      goal:'M12 -10A16 16 0 1 1 6 -15 M4 -7A8 8 0 1 0 8 0 M0 0L18 -18 M10 -10L10 -18 M10 -10H18',
      graph:'M-16 -15V15H18 M-9 7V0 M0 7V-6 M9 7V-14',
      cross:'M-11 -11L11 11 M-11 11L11 -11',tick:'M-14 0L-5 9 14 -10',
      clock:'M0 -16A16 16 0 1 0 .1 -16 M0 -10V1L8 6'
    }
    if(symbols[item.icon])at(-width/2+47,0,0,radius/28,()=>{c.lineCap=c.lineJoin='round';c.lineWidth=2.8;c.strokeStyle=cream;c.stroke(new Path2D(symbols[item.icon]))})
    else text(versus?(i?'B':'A'):String(i+1).padStart(2,'0'),-width/2+47,0,Math.min(26,radius),cream,51)
    let tx=item.check!=null?12:36,tw=width-(item.check!=null?167:109)
    text(item.label,tx,item.note?-bh*.145:0,Math.min(33,bh*.36),ink,tw)
    if(item.note)text(item.note,tx,bh*.19,Math.min(23,bh*.245),color,tw)
    if(item.check!=null)at(width/2-42,0,0,pop(t-item.check),()=>path([[-18,0],[-6,13],[20,-16]],red,8))
    if(flow&&i)at(0,-rh/2,0,1,()=>path([[-12,-5],[0,5],[12,-5]],cream,6))
   })
  }
  if(s.box&&!land&&s.box[1]>.5&&s.prompts&&(!s.summary||t<s.summary.at)){
   const which=Math.max(0,s.items.filter(x=>t>=x.at).length-1)
   at((s.box[0]>.5?.322:.678)*w,h*s.box[1],-.035,pop(t-s.start),()=>{
    text(s.promptTitle||'重点',0,-21,20,cream,200);text(s.prompts[which]||'',0,15,27,cream,245)
    path([[-96,38],[0,35],[90,37]],gold,2)
   })
  }
  if(s.summary)at((s.box&&s.box[0]>.5?.32:.68)*w,h*.751,-.07,pop(t-s.summary.at),()=>{paper(233,66,red);text(s.summary.label,0,0,32,cream,211)})
 }
 function subtitle({W,H,t,project}){
  let row=(project.captions||[]).find(a=>a[0]<=t&&t<a[1])
  if(!row)return
  let scale=Math.min(W,H)/540,w=W/scale,h=H/scale,n=w>h?30:33
  c.scale(scale,scale)
  let bw=Math.min(w*.92,Array.from(row[2]).length*n+36)
  box(w/2,h*.89,bw,n+24,'#161411df',10);text(row[2],w/2,h*.89,n,'#fff9ec',bw-26)
 }
 return {draw,subtitle}
})()
function design(f){PT.draw(f)}
function foreground(f){PT.subtitle(f)}
