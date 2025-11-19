/* site.js - accessible off-canvas nav + image modal */
(function(){
  'use strict';
  // elements
  var menuBtn = document.getElementById('menuBtn');
  var siteNav = document.getElementById('siteNav');
  var navBackdrop = document.getElementById('navBackdrop');
  var navClose = document.getElementById('navClose');

  // modal
  var modal = document.getElementById('imgModal');
  var modalImg = document.getElementById('modalImg');
  var modalClose = document.getElementById('modalClose');
  var modalCaption = document.getElementById('modalCaption');

  // open/close nav
  function openNav(){
    siteNav.classList.add('open');
    navBackdrop.classList.add('open');
    siteNav.setAttribute('aria-hidden','false');
    menuBtn.setAttribute('aria-expanded','true');
    // focus first link
    var firstLink = siteNav.querySelector('a');
    if(firstLink) firstLink.focus();
  }
  function closeNav(){
    siteNav.classList.remove('open');
    navBackdrop.classList.remove('open');
    siteNav.setAttribute('aria-hidden','true');
    menuBtn.setAttribute('aria-expanded','false');
    menuBtn.focus();
  }

  if(menuBtn){
    menuBtn.addEventListener('click', function(e){ e.preventDefault(); openNav(); });
  }
  if(navClose){
    navClose.addEventListener('click', function(e){ e.preventDefault(); closeNav(); });
  }
  if(navBackdrop){
    navBackdrop.addEventListener('click', function(){ closeNav(); });
  }
  document.addEventListener('keydown', function(e){
    if(e.key === 'Escape'){
      if(siteNav && siteNav.classList.contains('open')) closeNav();
      if(modal && modal.classList.contains('open')) closeModal();
    }
  });

  /* IMAGE MODAL HANDLER
     To open: add class .js-enlarge to an <img> or <a> and data-src (or src) and data-caption(optional)
     e.g.: <img class="js-enlarge" data-src="{{ item.image.url }}" src="{{ item.image.url }}" alt="...">
  */
  function openModal(src, alt, caption){
    if(!modal) return;
    modalImg.src = src || '';
    modalImg.alt = alt || '';
    modalCaption.textContent = caption || '';
    modal.classList.add('open');
    modal.setAttribute('aria-hidden','false');
    // focus close btn
    var closeBtn = document.getElementById('modalClose');
    if(closeBtn) closeBtn.focus();
  }
  function closeModal(){
    if(!modal) return;
    modal.classList.remove('open');
    modal.setAttribute('aria-hidden','true');
    modalImg.src = '';
    modalCaption.textContent = '';
  }

  // delegate clicks for enlarge
  document.addEventListener('click', function(e){
    var t = e.target;
    if(t && t.classList && t.classList.contains('js-enlarge')){
      e.preventDefault();
      var src = t.getAttribute('data-src') || t.getAttribute('src');
      var alt = t.getAttribute('alt') || '';
      var caption = t.getAttribute('data-caption') || '';
      openModal(src, alt, caption);
    }
    if(t && (t.id === 'modalClose' || t.id === 'modalImg' || t === modal)){
      // clicks on close or backdrop
      if(t.id === 'modalClose' || t === modal) closeModal();
    }
  });

})();



document.addEventListener('DOMContentLoaded', () => {
  const items = document.querySelectorAll('.carousel-item');
  const prev = document.querySelector('.carousel-prev');
  const next = document.querySelector('.carousel-next');
  let current = 0;

  function showSlide(index) {
    items.forEach((item,i) => item.classList.toggle('active', i===index));
  }

  function nextSlide() {
    current = (current + 1) % items.length;
    showSlide(current);
  }

  function prevSlide() {
    current = (current - 1 + items.length) % items.length;
    showSlide(current);
  }

  next.addEventListener('click', nextSlide);
  prev.addEventListener('click', prevSlide);

  // Auto-slide toutes les 10s
  setInterval(nextSlide, 10000);

  // Affiche la première slide
  showSlide(current);
});



// PARTAGE / SHARE fallback
(function(){
  'use strict';

  // helper toast
  function showToast(text) {
    let t = document.querySelector('.share-toast');
    if(!t) {
      t = document.createElement('div');
      t.className = 'share-toast';
      document.body.appendChild(t);
    }
    t.textContent = text;
    t.classList.add('show');
    clearTimeout(t._hideTimer);
    t._hideTimer = setTimeout(()=> t.classList.remove('show'), 2500);
  }

  // partage d'un slide (button inside each slide)
  document.addEventListener('click', function(e){
    const btn = e.target.closest && e.target.closest('.share-btn');
    if(!btn) return;
    e.preventDefault();

    // récupérer données depuis attributs
    const title = btn.getAttribute('data-title') || document.title;
    const text = btn.getAttribute('data-text') || '';
    const passage = btn.getAttribute('data-passage') || '';
    const reference = btn.getAttribute('data-ref') || '';

    // construire un message lisible
    const shareText = title + "\n\n" + text + "\n\n" + passage + " — " + reference + "\n\n" + "— JESUS SAUVE";

    // si l'API Web Share est disponible (mobile)
    if(navigator.share) {
      navigator.share({
        title: title,
        text: shareText,
        // optionally: url: window.location.href + '#v' + index
      }).then(() => {
        showToast('Partage effectué');
      }).catch((err) => {
        // user cancelled or error
        console.debug('share error', err);
      });
      return;
    }

    // fallback : copie dans le presse-papier
    if(navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(shareText).then(() => {
        showToast('Contenu copié dans le presse-papier. Partagez-le là où vous voulez.');
      }).catch(()=> {
        // fallback legacy
        fallbackCopyTextToClipboard(shareText);
      });
      return;
    }

    // last resort
    fallbackCopyTextToClipboard(shareText);
  });

  // legacy fallback for older browsers
  function fallbackCopyTextToClipboard(text) {
    const textArea = document.createElement("textarea");
    textArea.value = text;
    // Avoid scrolling to bottom
    textArea.style.top = "0";
    textArea.style.left = "0";
    textArea.style.position = "fixed";
    document.body.appendChild(textArea);
    textArea.focus();
    textArea.select();

    try {
      const successful = document.execCommand('copy');
      if(successful) showToast('Contenu copié dans le presse-papier.');
      else showToast('Impossible de copier automatiquement. Sélectionnez et copiez manuellement.');
    } catch (err) {
      showToast('Impossible de copier automatiquement.');
    }

    document.body.removeChild(textArea);
  }

})();




// scroll-snap helper: ensure full-screen slide after user scroll/drag
(function(){
  'use strict';

  const slider = document.querySelector('.verset-slider');
  if(!slider) return;

  let isTouching = false;
  let scrollTimer = null;

  // debounce function
  function debounceScrollEnd(fn, delay){
    return function(){
      if(scrollTimer) clearTimeout(scrollTimer);
      scrollTimer = setTimeout(fn, delay);
    };
  }

  function snapToNearest(){
    const slides = Array.from(slider.querySelectorAll('.verset-slide'));
    if(!slides.length) return;

    // compute distance of each slide top to viewport top of slider
    const sliderRect = slider.getBoundingClientRect();
    const distances = slides.map((slide, idx) => {
      const r = slide.getBoundingClientRect();
      // distance from slider visible top to slide top (can be negative)
      return { idx, d: Math.abs(r.top - sliderRect.top) };
    });

    // find minimum distance
    distances.sort((a,b) => a.d - b.d);
    const nearest = slides[distances[0].idx];
    // scroll the nearest slide into view smoothly
    if(nearest) {
      nearest.scrollIntoView({ behavior: 'smooth', block: 'start' });
      // mark active (optional)
      slides.forEach(s => s.classList.toggle('active', s === nearest));
    }
  }

  const handler = debounceScrollEnd(snapToNearest, 120); // 120ms after last scroll event
  slider.addEventListener('scroll', handler, { passive: true });

  // also listen for touchend as an extra trigger
  slider.addEventListener('touchend', function(){ setTimeout(snapToNearest, 80); }, { passive: true });

  // optional: keyboard nav (up/down)
  window.addEventListener('keydown', function(e){
    if(document.activeElement && document.activeElement.tagName.toLowerCase() === 'input') return;
    const slides = Array.from(slider.querySelectorAll('.verset-slide'));
    if(!slides.length) return;
    // find current
    let currentIndex = slides.findIndex(sl => sl.classList.contains('active'));
    if(currentIndex === -1){
      // try find nearest
      const sliderRect = slider.getBoundingClientRect();
      currentIndex = slides.findIndex(sl => {
        const r = sl.getBoundingClientRect();
        return Math.abs(r.top - sliderRect.top) < 10;
      });
    }
    if(e.key === 'ArrowDown' || e.key === 'PageDown'){
      const next = Math.min(slides.length - 1, (currentIndex === -1 ? 0 : currentIndex + 1));
      slides[next].scrollIntoView({ behavior: 'smooth', block: 'start' });
    } else if(e.key === 'ArrowUp' || e.key === 'PageUp'){
      const prev = Math.max(0, (currentIndex === -1 ? 0 : currentIndex - 1));
      slides[prev].scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  });
})();





// async function getDeviceLang(deviceId) {
//   try {
//     const resp = await fetch(`/api/device-language/${encodeURIComponent(deviceId)}/`);
//     if (!resp.ok) return 'fr';
//     const data = await resp.json();
//     return (data.language || 'fr').toLowerCase();
//   } catch (e) {
//     console.warn(e);
//     return 'fr';
//   }
// }

// async function translateVisibleItems(deviceId) {
//   const lang = await getDeviceLang(deviceId);
//   if (!lang || lang === 'fr') return;

//   // récupérer tous les items affichés
//   const items = Array.from(document.querySelectorAll('[data-item-id]'));
//   if (!items.length) return;

//   const itemIds = items.map(el => parseInt(el.dataset.itemId, 10));
//   // champs à traduire — garder les mêmes que dans le backend
//   const fields = ['theme','description','nombre_verset'];

//   try {
//     const resp = await fetch('/api/translate-items/', {
//       method: 'POST',
//       headers: {'Content-Type': 'application/json'},
//       body: JSON.stringify({ item_ids: itemIds, fields: fields, lang: lang.toUpperCase() })
//     });
//     if (!resp.ok) return;
//     const payload = await resp.json();
//     const translations = payload.translations || {};

//     // appliquer les traductions
//     items.forEach(el => {
//       const id = String(el.dataset.itemId);
//       const t = translations[id];
//       if (!t) return;
//       // chercher champs dans cet item et remplacer si traduit
//       const themeEl = el.querySelector('.item-theme');
//       if (themeEl && t.theme) themeEl.innerText = t.theme;
//       const descEl = el.querySelector('.item-desc');
//       if (descEl && t.description) descEl.innerText = t.description;
//       const verseEl = el.querySelector('.item-verse');
//       if (verseEl && t.nombre_verset) verseEl.innerText = t.nombre_verset;
//     });
//   } catch (e) {
//     console.warn('translateVisibleItems error', e);
//   }
// }

// // initialisation : fournir device id (injecte window.DEVICE_ID côté template ou utiliser localStorage)
// const deviceId = window.DEVICE_ID || localStorage.getItem('device_id') || '';
// translateVisibleItems(deviceId);
