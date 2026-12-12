(() => {
  const track = document.querySelector('.chips');
  const links = Array.from(track.querySelectorAll('a'));
  const bar = document.querySelector('.chip-controls');
  const prev = bar.querySelector('.chip-prev');
  const next = bar.querySelector('.chip-next');
  const nav = document.querySelector('.menu-nav');
  const sections = Array.from(document.querySelectorAll('.menu-category'));
  const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  let currentHash = location.hash;
  const active = () => links.find(a => a.hash === currentHash) || links[0];
  let frame = 0;
  const bounds = () => track.getBoundingClientRect();
  function select(reveal) {
    const a = active();
    links.forEach(link => link === a ? link.setAttribute('aria-current','true') : link.removeAttribute('aria-current'));
    if (reveal) {
      const within=bounds(), at=a.getBoundingClientRect();
      if(at.left<within.left+3) track.scrollBy({left:at.left-within.left-4});
      else if(at.right>within.right-3) track.scrollBy({left:at.right-within.right+4});
    }
  }
  function state() {
    frame=0;
    bar.hidden = bar.hidden ? track.scrollWidth<=track.clientWidth : track.scrollWidth <= track.clientWidth + bar.offsetWidth + 11;
    prev.disabled = Math.abs(track.scrollLeft) < 2;
    next.disabled = Math.abs(track.scrollLeft) >= track.scrollWidth - track.clientWidth - 2;
    const within=bounds();
    links.forEach(a => {
      const at=a.getBoundingClientRect();
      a.toggleAttribute('data-outside', at.left<within.left-2 || at.right>within.right+2);
    });
  }
  function queue() {if(!frame)frame=requestAnimationFrame(state);}
  function step(direction) {
    const within=bounds(), order=direction<0 ? links : [...links].reverse();
    const target=order.find(a=>{
      const at=a.getBoundingClientRect();
      return direction<0 ? at.left<within.left+2 : at.right>within.right-2;
    });
    const at=target?.getBoundingClientRect();
    const distance=at ? (direction<0 ? at.right-within.right+4 : at.left-within.left-4) : direction*track.clientWidth;
    track.scrollBy({left:distance,behavior:motion.matches?'auto':'smooth'});
  }
  let ticking=false;
  function sync(){
    ticking=false;
    if(!sections.length) return;
    const line=nav.offsetHeight+14;
    let current=sections[0];
    sections.forEach(s=>{ if(s.getBoundingClientRect().top<=line) current=s; });
    const hash='#'+current.id;
    if(hash!==currentHash){ currentHash=hash; select(true); queue(); }
  }
  prev.addEventListener('click',()=>step(1));
  next.addEventListener('click',()=>step(-1));
  track.addEventListener('scroll',queue,{passive:true});
  track.addEventListener('focusin',queue);
  window.addEventListener('resize',queue,{passive:true});
  window.addEventListener('scroll',()=>{ if(!ticking){ ticking=true; requestAnimationFrame(sync);} },{passive:true});
  window.addEventListener('hashchange',()=>{currentHash=location.hash;select(true);queue();});
  select(!!location.hash);state();sync();document.fonts.ready.then(()=>{queue();sync();});
})();
