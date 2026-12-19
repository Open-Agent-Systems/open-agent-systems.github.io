// Birds follow three curved paths. A fixed seed keeps the composition stable on resize.
(() => {
  const canvas = document.querySelector('.flock');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  let seed = 709;
  const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const paths = [
    [[-10,435],[285,570],[330,-120],[785,115]],
    [[95,565],[530,510],[290,72],[720,68]],
    [[-5,412],[180,59],[502,604],[795,191]]
  ];
  function point(p,t,k){
    const u=1-t;
    return p[0][k]*u**3+3*p[1][k]*t*u*u+3*p[2][k]*t*t*u+p[3][k]*t**3;
  }
  const birds=Array.from({length:1480},(_,i)=>{
    const band=i%9<5?0:i%9<7?1:2;
    const p=paths[band], t=(random()+random())/2;
    const spread=(random()+random()+random()-1.5)*(35+95*Math.sin(t*6+band)**2);
    const x=point(p,t,0)+spread*.52, y=point(p,t,1)+spread;
    const size=2.4+random()**4*5.6+(i%65===0?9:0);
    const angle=Math.atan2(point(p,t+.01,1)-y+spread,point(p,t+.01,0)-x+spread*.52);
    return {x,y,size,phase:random()*6.28,angle:angle*.48+random()-.5,band};
  });
  let frame, visible=false, last=-100;
  function paint(ms){
    const time=ms/1000;
    ctx.clearRect(0,0,800,600);
    for (const {x,y,size,phase,angle,band} of birds){
      const a=angle+.14*Math.sin(time*.48+phase);
      const dx=Math.cos(a)*size,dy=Math.sin(a)*size;
      const cx=x+9*Math.sin(time*.46+phase)+13*Math.sin(time*.32+y*.009);
      const cy=y+7*Math.cos(time*.4+phase)+17*Math.sin(time*.54+x*.009);
      const lift=.42+.36*Math.cos(time*2.2+phase);
      ctx.fillStyle=['#111110','#242421','#494947'][band];
      ctx.globalAlpha=Math.min(1,.44+size*.085);
      ctx.beginPath();
      ctx.moveTo(cx-dx+dy*lift,cy-dy-dx*lift);
      ctx.quadraticCurveTo(cx-dx*.35,cy-dy*.35-size*.24,cx,cy);
      ctx.quadraticCurveTo(cx+dx*.35,cy+dy*.35-size*.24,cx+dx+dy*lift,cy+dy-dx*lift);
      ctx.lineTo(cx,cy+size*.38);
      ctx.fill();
    }
  }
  function tick(t){
    if(t-last>=48){paint(t);last=t;}
    frame=requestAnimationFrame(tick);
  }
  function sync(){
    cancelAnimationFrame(frame);
    if(visible&&!motion.matches&&!document.hidden)frame=requestAnimationFrame(tick);
    else paint(0);
  }
  ctx.scale(2,2);
  new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;sync()}).observe(canvas);
  motion.addEventListener('change',sync);
  document.addEventListener('visibilitychange',sync);
  sync();
})();
