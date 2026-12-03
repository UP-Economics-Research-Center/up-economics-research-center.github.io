(()=>{
  const container=document.getElementById('campus-film');
  if(!container)return;
  const videoId=container.dataset.videoId;
  if(!/^[A-Za-z0-9_-]{11}$/.test(videoId||''))return;
  const playCampusVideo=(focusPlayer=false)=>{
    if(container.querySelector('iframe'))return;
    const frame=document.createElement('iframe');
    frame.src=`https://www.youtube-nocookie.com/embed/${videoId}?autoplay=1&mute=1&playsinline=1&controls=1&rel=0`;
    frame.title=document.querySelector('.film-play strong')?.textContent||'Universidad Panamericana video';
    frame.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';
    frame.allowFullscreen=true;
    frame.referrerPolicy='strict-origin-when-cross-origin';
    container.replaceChildren(frame);
    if(focusPlayer)frame.focus();
  };
  document.getElementById('play-campus-film')?.addEventListener('click',()=>playCampusVideo(true));
  // Preserve click-to-play for visitors who request less motion or lower data use.
  const reducedMotion=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if(!reducedMotion && !navigator.connection?.saveData)playCampusVideo();
})();
