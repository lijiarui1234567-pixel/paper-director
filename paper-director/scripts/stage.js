const canvas=document.querySelector('canvas'), ctx=canvas.getContext('2d')
let project,W,H
function setup([p,w,h]){
  project=p;W=canvas.width=w;H=canvas.height=h
  if(typeof design!=='function')throw Error('Project must supply design(frame)')
}
function focusAt(keys,t){
  const j=keys.findIndex(k=>k[0]>=t)
  if(j<=0)return keys[j===0?0:keys.length-1].slice(1)
  const a=keys[j-1],b=keys[j],f=(t-a[0])/(b[0]-a[0])
  return a.slice(1).map((x,i)=>x+(b[i+1]-x)*f)
}
function inset(src,s,t){
  const [x,y,d]=s.box,[u,v,r]=focusAt(s.focus,t)
  const m=Math.min(W,H),size=m*d,crop=m*r,cx=x*W,cy=y*H
  if(cx<size/2||cy<size/2||cx+size/2>W||cy+size/2>H)throw Error('Inset outside canvas at '+t)
  ctx.save();ctx.beginPath();ctx.arc(cx,cy,size/2,0,Math.PI*2)
  ctx.strokeStyle=s.border||'#ffedc7';ctx.lineWidth=m*.009;ctx.stroke();ctx.clip()
  ctx.drawImage(src,Math.min(W-crop,Math.max(0,u*W-crop/2)),Math.min(H-crop,Math.max(0,v*H-crop/2)),crop,crop,cx-size/2,cy-size/2,size,size)
  ctx.restore()
}
async function paint([t,data]){
  const src=new Image();src.src='data:image/jpeg;base64,'+data;await src.decode()
  const s=project.scenes.find(s=>t<s.end)||project.scenes.at(-1)
  ctx.reset()
  ctx.fillStyle=s.bg||'#f6ecd6';ctx.fillRect(0,0,W,H)
  if(s.person==='full')ctx.drawImage(src,0,0,W,H)
  const frame={ctx,src,W,H,t,s,project,local:t-s.start,progress:(t-s.start)/(s.end-s.start)}
  ctx.save();await design(frame);ctx.restore()
  if(s.person==='inset')inset(src,s,t)
  if(typeof foreground==='function'){ctx.save();await foreground(frame);ctx.restore()}
  return canvas.toDataURL('image/jpeg',.96).split(',')[1]
}
