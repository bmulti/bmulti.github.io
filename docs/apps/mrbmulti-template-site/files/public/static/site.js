/* v2026-11-17_002: reader progress, responsive navigation, ESOL filtering */
(()=>{
  'use strict';
  const $=id=>document.getElementById(id);
  const menu=$('menu-toggle'),nav=$('top-navigation');
  const closeMenu=()=>{if(!menu||!nav)return;menu.setAttribute('aria-expanded','false');menu.setAttribute('aria-label','Open menu');nav.classList.remove('is-open')};
  menu?.addEventListener('click',()=>{
    const opening=menu.getAttribute('aria-expanded')!=='true';
    menu.setAttribute('aria-expanded',String(opening));menu.setAttribute('aria-label',opening?'Close menu':'Open menu');
    nav.classList.toggle('is-open',opening);
  });
  nav?.addEventListener('click',e=>{if(e.target.closest('a'))closeMenu()});
  document.addEventListener('keydown',e=>{if(e.key==='Escape')closeMenu()});
  document.addEventListener('click',e=>{if(menu&&nav&&!menu.contains(e.target)&&!nav.contains(e.target))closeMenu()});
  window.matchMedia('(min-width: 761px)').addEventListener('change',e=>{if(e.matches)closeMenu()});

  const search=$('word-search'),cards=[...document.querySelectorAll('.word-card')];
  const count=$('dictionary-count'),noResults=$('no-results');
  function filterDictionary(){
    if(!search)return;
    const query=search.value.trim().toLocaleLowerCase();let visible=0;
    for(const card of cards){const matching=!query||card.textContent.toLocaleLowerCase().includes(query);
      card.hidden=!matching;if(matching)visible++}
    if(count)count.textContent=`${visible} of ${cards.length} terms`;
    if(noResults)noResults.hidden=visible>0;
  }
  search?.addEventListener('input',filterDictionary);
  for(const link of document.querySelectorAll('a[href^="#word-"]')){
    link.addEventListener('click',()=>{if(search?.value){search.value='';filterDictionary()} });
  }

  const progress=$('progress');
  const markers=[...document.querySelectorAll('.article-intro .reading-paragraph, .chapter .reading-paragraph, .supplement')];
  const storageKey='mrbmulti:work-of-mrbmulti:reading:v2';
  const status=$('reading-status');
  let restoring=true,scheduled=false,saveTimer=null;
  let saved=null;
  try{saved=JSON.parse(localStorage.getItem(storageKey)||'null')}catch(_){saved=null}
  const setStatus=text=>{if(status)status.textContent=text};
  const navType=performance.getEntriesByType('navigation')[0]?.type;
  const shouldResume=Boolean(saved&&saved.id&&(!location.hash||navType==='reload'));
  if(shouldResume&&'scrollRestoration' in history) history.scrollRestoration='manual';

  function getCurrentMarker(){
    const sightline=Math.min(155,innerHeight*.22);
    // Find the last reading paragraph at or above the current reading line.
    let marker=markers[0];
    for(const el of markers){if(el.getBoundingClientRect().top<=sightline)marker=el;else break}
    return marker;
  }
  function savePosition(){
    if(restoring||!markers.length)return;
    const el=getCurrentMarker();if(!el)return;
    try{
      const anchorTop=el.getBoundingClientRect().top+scrollY;
      localStorage.setItem(storageKey,JSON.stringify({id:el.id,delta:Math.round(scrollY-anchorTop),savedAt:Date.now()}));
    }catch(_){setStatus('Reading memory is unavailable in this browser')}
  }
  function updateProgress(){
    if(progress){const height=document.documentElement.scrollHeight-innerHeight;
      progress.style.width=(height>0?Math.max(0,Math.min(100,scrollY/height*100)):0)+'%'}
    scheduled=false;
  }
  window.addEventListener('scroll',()=>{
    if(!scheduled){scheduled=true;requestAnimationFrame(updateProgress)}
    if(!restoring){clearTimeout(saveTimer);saveTimer=setTimeout(savePosition,230)}
  },{passive:true});
  window.addEventListener('resize',updateProgress);
  window.addEventListener('pagehide',savePosition);
  document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden')savePosition()});

  function restorePosition(){
    if(!shouldResume){restoring=false;updateProgress();return}
    const target=$(saved.id);if(!target){restoring=false;updateProgress();return}
    // Saved anchor plus the original scroll distance also survives image and text changes.
    const point=target.getBoundingClientRect().top+scrollY+(Number(saved.delta)||0);
    scrollTo({top:Math.max(0,point),behavior:'instant'});
    restoring=false;updateProgress();
    setStatus('Resumed at your last reading position');
  }
  window.addEventListener('load',()=>{
    requestAnimationFrame(()=>requestAnimationFrame(restorePosition));
  },{once:true});
  if(document.readyState==='complete')requestAnimationFrame(()=>requestAnimationFrame(restorePosition));
  $('reading-reset')?.addEventListener('click',()=>{
    try{localStorage.removeItem(storageKey)}catch(_){}
    saved=null;scrollTo({top:0,behavior:'smooth'});setStatus('Reading position reset');
    // Clear an old section fragment without navigating away.
    if(location.hash)history.replaceState(null,'',location.pathname+location.search);
  });
  // An explicit section link overrides auto-resume when entering from another page.
  for(const a of document.querySelectorAll('a[href="#chapters-index"]')){a.addEventListener('click',()=>{const index=$('mobile-page-index');if(index)index.open=true})}
  for(const a of document.querySelectorAll('a[href^="#"]')){
    a.addEventListener('click',()=>{setTimeout(savePosition,600)},{passive:true});
  }
})();
