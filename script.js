// Safe localStorage wrapper to prevent uncaught exceptions in restricted environments
const safeStorage = {
  get(key) {
    try { return localStorage.getItem(key); } catch(e) { return null; }
  },
  set(key, val) {
    try { localStorage.setItem(key, val); } catch(e) {}
  }
};

// Welcome toast alternating random message
try {
  const wToast = document.getElementById('welcomeToast');
  const wtIcon = document.getElementById('wtIcon') || (wToast ? wToast.querySelector('.wt-ic') : null);
  const wtText = document.getElementById('wtText') || (wToast ? wToast.querySelector('p') : null);

  const toastMessages = [
    {
      icon: '🌙',
      html: 'لا تنسى ذكر الله<br>قول ما شاء الله تبارك الله'
    },
    {
      icon: '✨',
      html: 'صلّوا على النبي محمد<br>صلى الله عليه وسلم'
    }
  ];

  // Alternating sequentially on each visit/refresh (0, 1, 0, 1...)
  let lastToastIdx = safeStorage.get('last-toast-idx') || '0';
  let nextToastIdx = (lastToastIdx === '0') ? 1 : 0;
  safeStorage.set('last-toast-idx', String(nextToastIdx));

  const pickedToast = toastMessages[nextToastIdx] || toastMessages[0];
  if (wtIcon) wtIcon.textContent = pickedToast.icon;
  if (wtText) wtText.innerHTML = pickedToast.html;

  const wCloseBtn = document.getElementById('welcomeClose');
  if (wCloseBtn && wToast) {
    wCloseBtn.addEventListener('click', () => {
      wToast.classList.add('hide');
      setTimeout(() => wToast.remove(), 450);
    });
  }
} catch(err) {
  console.warn('Toast init failed:', err);
}

// Scroll reveal with IntersectionObserver + instant viewport check + safety fallback
const revealElements = document.querySelectorAll('.reveal');

function makeVisible(el) {
  if (el) el.classList.add('in');
}

if ('IntersectionObserver' in window) {
  const io = new IntersectionObserver((entries, observer) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        makeVisible(entry.target);
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.02, rootMargin: '0px 0px 80px 0px' });

  revealElements.forEach(el => io.observe(el));
} else {
  revealElements.forEach(makeVisible);
}

// Fallback scroll check ensures elements become visible immediately if entered or on hash navigation
function checkVisibleReveals() {
  const vh = window.innerHeight || document.documentElement.clientHeight || 800;
  revealElements.forEach(el => {
    if (!el.classList.contains('in')) {
      const rect = el.getBoundingClientRect();
      if (rect.top <= vh + 100 && rect.bottom >= -50) {
        makeVisible(el);
      }
    }
  });
}

checkVisibleReveals();
window.addEventListener('scroll', checkVisibleReveals, { passive: true });
window.addEventListener('resize', checkVisibleReveals, { passive: true });
window.addEventListener('hashchange', checkVisibleReveals, { passive: true });
document.addEventListener('DOMContentLoaded', checkVisibleReveals);
window.addEventListener('load', checkVisibleReveals);
setTimeout(checkVisibleReveals, 100);
setTimeout(checkVisibleReveals, 400);
// Safety net: reveal all elements so nothing ever stays hidden
setTimeout(() => {
  revealElements.forEach(makeVisible);
}, 1200);

// Fullscreen Lightbox Gallery with Arrows and Thumbnail Squares (Images & Video)
const lb = document.getElementById('lightbox');
const lbImg = document.getElementById('lbImg');
const lbVid = document.getElementById('lbVid');
const lbCounter = document.getElementById('lbCounter');
const lbPrev = document.getElementById('lbPrev');
const lbNext = document.getElementById('lbNext');
const lbClose = document.getElementById('lbClose');
const lbThumbs = document.getElementById('lbThumbs');

// Fast Image Preloader & Memory Cache
const preloadedImages = new Set();
function preloadImage(src) {
  if (!src || typeof src !== 'string' || /\.(mp4|webm)(?:[?#]|$)/i.test(src) || preloadedImages.has(src)) return;
  preloadedImages.add(src);
  const img = new Image();
  img.src = src;
  if ('decode' in img) {
    img.decode().catch(() => {});
  }
}

function preloadImageList(list) {
  if (!Array.isArray(list)) return;
  list.forEach(item => {
    if (typeof item === 'string') {
      preloadImage(item);
    } else if (item && typeof item === 'object') {
      if (item.src) preloadImage(item.src);
      if (item.thumb) preloadImage(item.thumb);
    }
  });
}

let lbGallery = [];
let lbCurIdx = 0;
let lbSyncCallback = null;

function normalizeMediaItem(item) {
  if (typeof item === 'object' && item !== null) {
    return {
      type: item.type || (item.src && (item.src.endsWith('.mp4') || item.src.endsWith('.webm')) ? 'video' : 'image'),
      src: item.src,
      thumb: item.thumb || item.src,
      alt: item.alt || ''
    };
  }
  const isVid = typeof item === 'string' && (item.endsWith('.mp4') || item.endsWith('.webm'));
  return {
    type: isVid ? 'video' : 'image',
    src: item,
    thumb: item,
    alt: ''
  };
}

function updateLbSlide(idx, animate = true) {
  if (!lbGallery.length) return;
  if (idx < 0) idx = lbGallery.length - 1;
  if (idx >= lbGallery.length) idx = 0;
  lbCurIdx = idx;

  const currentItem = lbGallery[lbCurIdx];

  // Pause video if active
  if (lbVid) {
    lbVid.pause();
  }

  if (currentItem.type === 'video') {
    if (lbImg) lbImg.style.display = 'none';
    if (lbVid) {
      lbVid.style.display = 'block';
      if (!lbVid.src.endsWith(currentItem.src)) {
        lbVid.src = currentItem.src;
      }
      lbVid.style.opacity = '1';
      lbVid.style.transform = 'scale(1)';
    }
  } else {
    if (lbVid) {
      lbVid.style.display = 'none';
    }
    if (lbImg) {
      lbImg.style.display = 'block';
      lbImg.src = currentItem.src;
      lbImg.alt = currentItem.alt || 'معاينة الصورة';
      lbImg.style.opacity = '1';
      lbImg.style.transform = 'scale(1)';
      
      // Preload next and previous images
      const nextIdx = (lbCurIdx + 1) % lbGallery.length;
      const prevIdx = (lbCurIdx - 1 + lbGallery.length) % lbGallery.length;
      if (lbGallery[nextIdx] && lbGallery[nextIdx].src) preloadImage(lbGallery[nextIdx].src);
      if (lbGallery[prevIdx] && lbGallery[prevIdx].src) preloadImage(lbGallery[prevIdx].src);
    }
  }

  // Update counter badge
  if (lbCounter) {
    const isAr = (document.documentElement.lang === 'ar' || !document.documentElement.lang);
    const typeLabel = currentItem.type === 'video' ? (isAr ? 'فيديو' : 'Video') : (isAr ? 'صورة' : 'Image');
    lbCounter.textContent = `${lbCurIdx + 1} / ${lbGallery.length} • ${typeLabel}`;
  }

  // Update thumbnail squares
  if (lbThumbs) {
    const thumbEls = lbThumbs.querySelectorAll('.lb-thumb');
    thumbEls.forEach((th, i) => {
      if (i === lbCurIdx) {
        th.classList.add('active');
        th.scrollIntoView({ behavior: 'smooth', inline: 'center', block: 'nearest' });
      } else {
        th.classList.remove('active');
      }
    });
  }

  // Sync with on-page slider if callback provided
  if (typeof lbSyncCallback === 'function') {
    lbSyncCallback(lbCurIdx);
  }
}

function openLightbox(items, startIndex = 0, onSync = null) {
  if (!items || !items.length) return;
  lbGallery = items.map(normalizeMediaItem);
  lbSyncCallback = onSync;
  lbCurIdx = Math.max(0, Math.min(startIndex, lbGallery.length - 1));

  // Preload all gallery images immediately
  preloadImageList(lbGallery);

  // Build thumbnail squares ("مربعات للصور والفيديو")
  if (lbThumbs) {
    lbThumbs.innerHTML = '';
    if (lbGallery.length > 1) {
      lbThumbs.style.display = 'flex';
      lbGallery.forEach((item, i) => {
        const t = document.createElement('div');
        const isVid = item.type === 'video';
        t.className = 'lb-thumb' + (isVid ? ' lb-thumb-vid' : '') + (i === lbCurIdx ? ' active' : '');
        t.setAttribute('role', 'button');
        t.setAttribute('aria-label', isVid ? `فيديو ${i + 1}` : `صورة ${i + 1}`);

        const im = document.createElement('img');
        im.src = item.thumb;
        im.alt = isVid ? `فيديو مصغر ${i + 1}` : `مصغرة ${i + 1}`;
        im.loading = 'lazy';
        t.appendChild(im);

        if (isVid) {
          const playBadge = document.createElement('span');
          playBadge.className = 'lb-play-badge';
          playBadge.innerHTML = '▶';
          t.appendChild(playBadge);
        }

        t.addEventListener('click', (e) => {
          e.stopPropagation();
          updateLbSlide(i);
        });
        lbThumbs.appendChild(t);
      });
    } else {
      lbThumbs.style.display = 'none';
    }
  }

  // Show or hide navigation arrows
  const showNav = lbGallery.length > 1;
  if (lbPrev) lbPrev.style.display = showNav ? 'flex' : 'none';
  if (lbNext) lbNext.style.display = showNav ? 'flex' : 'none';

  updateLbSlide(lbCurIdx, false);
  lb.classList.add('open');
  document.body.style.overflow = 'hidden';
}

function closeLightbox() {
  if (lbVid) {
    lbVid.pause();
    lbVid.src = '';
  }
  lb.classList.remove('open');
  document.body.style.overflow = '';
}

if (lbClose) lbClose.addEventListener('click', (e) => { e.stopPropagation(); closeLightbox(); });
if (lbPrev) lbPrev.addEventListener('click', (e) => { e.stopPropagation(); updateLbSlide(lbCurIdx - 1); });
if (lbNext) lbNext.addEventListener('click', (e) => { e.stopPropagation(); updateLbSlide(lbCurIdx + 1); });

// Close on backdrop click (outside image and controls)
lb.addEventListener('click', (e) => {
  if (e.target === lb || e.target.classList.contains('lb-stage') || e.target.classList.contains('lb-img-wrap')) {
    closeLightbox();
  }
});

// Keyboard navigation
document.addEventListener('keydown', (e) => {
  if (!lb.classList.contains('open')) return;
  if (e.key === 'Escape') closeLightbox();
  if (e.key === 'ArrowLeft') updateLbSlide(lbCurIdx - 1);
  if (e.key === 'ArrowRight') updateLbSlide(lbCurIdx + 1);
});

// Mobile touch swipe support
let lbTouchStartX = 0;
lb.addEventListener('touchstart', e => {
  if (e.changedTouches && e.changedTouches[0]) {
    lbTouchStartX = e.changedTouches[0].screenX;
  }
}, { passive: true });
lb.addEventListener('touchend', e => {
  if (e.changedTouches && e.changedTouches[0]) {
    const diff = e.changedTouches[0].screenX - lbTouchStartX;
    if (Math.abs(diff) > 40) {
      if (diff > 0) updateLbSlide(lbCurIdx - 1);
      else updateLbSlide(lbCurIdx + 1);
    }
  }
}, { passive: true });

// Project Card Sliders (images and optional inline video)
document.querySelectorAll('.card-slider').forEach(slider => {
  const img = slider.querySelector('.card-slider-img');
  const video = slider.querySelector('.card-slider-video');
  const prevBtn = slider.querySelector('.card-slider-prev');
  const nextBtn = slider.querySelector('.card-slider-next');
  const counter = slider.querySelector('.card-slider-counter');
  if (!img) return;
  let shots = [];
  try { shots = JSON.parse(img.getAttribute('data-shots') || '[]'); } catch(e){}
  if (!shots.length) return;
  shots = shots.map(normalizeMediaItem);

  // Preload all shots for this card immediately
  preloadImageList(shots);

  let cur = 0;
  function update(idx) {
    if (idx < 0) idx = shots.length - 1;
    if (idx >= shots.length) idx = 0;
    cur = idx;
    const item = shots[cur];
    const isVideo = item.type === 'video' && !!video;
    slider.classList.toggle('is-video', isVideo);
    img.style.display = isVideo ? 'none' : 'block';
    if (video) {
      video.pause();
      video.style.display = isVideo ? 'block' : 'none';
      if (isVideo && video.getAttribute('src') !== item.src) video.src = item.src;
    }
    if (!isVideo) {
      img.src = item.src;
      img.alt = item.alt || img.alt;
      img.style.opacity = '1';
    }
    if (counter) counter.textContent = (cur + 1) + ' / ' + shots.length;

    // Preload adjacent image thumbnails, never the video itself.
    const nextIdx = (cur + 1) % shots.length;
    const prevIdx = (cur - 1 + shots.length) % shots.length;
    preloadImageList([shots[nextIdx], shots[prevIdx]]);
  }
  if (prevBtn) prevBtn.addEventListener('click', (e) => { e.stopPropagation(); update(cur - 1); });
  if (nextBtn) nextBtn.addEventListener('click', (e) => { e.stopPropagation(); update(cur + 1); });

  // When clicking the card image, open Lightbox with navigation arrows and thumbnail squares
  img.addEventListener('click', () => {
    openLightbox(shots, cur, (newIdx) => update(newIdx));
  });
  update(0);
});

// Cisco Slider
const ciscoImgs = [
  'assets/cisco/1.jpg',
  'assets/cisco/2.jpg',
  'assets/cisco/3.jpg',
  'assets/cisco/4.jpg',
  'assets/cisco/5.jpg',
  'assets/cisco/6.jpg',
  'assets/cisco/7.jpg',
  'assets/cisco/8.jpg',
  'assets/cisco/9.jpg'
];
// Preload all Cisco images immediately
preloadImageList(ciscoImgs);

let ciscoIdx = 0;
const ciscoImgEl = document.getElementById('ciscoImg');
const ciscoCounterEl = document.getElementById('ciscoCounter');
const ciscoPrevBtn = document.getElementById('ciscoPrev');
const ciscoNextBtn = document.getElementById('ciscoNext');

function showCiscoSlide(idx){
  if(idx < 0) idx = ciscoImgs.length - 1;
  if(idx >= ciscoImgs.length) idx = 0;
  ciscoIdx = idx;
  if(ciscoImgEl){
    ciscoImgEl.src = ciscoImgs[ciscoIdx];
    ciscoImgEl.alt = 'سيسكو - صورة ' + (ciscoIdx + 1);
    ciscoImgEl.style.opacity = '1';
  }
  if(ciscoCounterEl){
    ciscoCounterEl.textContent = (ciscoIdx + 1) + ' / ' + ciscoImgs.length;
  }
  // Preload adjacent Cisco images
  preloadImage(ciscoImgs[(ciscoIdx + 1) % ciscoImgs.length]);
  preloadImage(ciscoImgs[(ciscoIdx - 1 + ciscoImgs.length) % ciscoImgs.length]);
}

if(ciscoPrevBtn) ciscoPrevBtn.addEventListener('click', (e)=>{ e.stopPropagation(); showCiscoSlide(ciscoIdx - 1); });
if(ciscoNextBtn) ciscoNextBtn.addEventListener('click', (e)=>{ e.stopPropagation(); showCiscoSlide(ciscoIdx + 1); });

// When clicking Cisco image, open Lightbox with all 9 images, arrows and thumbnail squares
if (ciscoImgEl) {
  ciscoImgEl.addEventListener('click', () => {
    openLightbox(ciscoImgs, ciscoIdx, (newIdx) => showCiscoSlide(newIdx));
  });
}

// Boycott Ayah Image Lightbox
document.querySelectorAll('.boycott-ayah-img').forEach(ayahImg => {
  ayahImg.addEventListener('click', () => {
    openLightbox([ayahImg.src], 0);
  });
});

// Microsoft Lightbox Gallery (Image + Video)
const msGallery = [
  {
    type: 'image',
    src: 'assets/microsoft/488909891_1114836733993247_3759470336126385336_n.jpg',
    thumb: 'assets/microsoft/488909891_1114836733993247_3759470336126385336_n.jpg',
    alt: 'ابتهال أبو السعد - مايكروسوفت'
  },
  {
    type: 'video',
    src: 'assets/microsoft/VID_20260905_105344_952.mp4',
    thumb: 'assets/microsoft/488909891_1114836733993247_3759470336126385336_n.jpg',
    alt: 'فيديو ابتهال أبو السعد - مايكروسوفت'
  }
];
// Preload Microsoft gallery immediately
preloadImageList(msGallery);

const msImgEl = document.getElementById('msImg');
if (msImgEl) {
  msImgEl.addEventListener('click', () => {
    openLightbox(msGallery, msIdx, (newIdx) => showMsSlide(newIdx));
  });
}

// Other media images
document.querySelectorAll('.shots img, .media-box img, .boycott-img').forEach(otherImg => {
  if (otherImg === ciscoImgEl || otherImg === msImgEl) return;
  otherImg.addEventListener('click', () => {
    openLightbox([otherImg.src], 0);
  });
});

// Microsoft Slider (Image & Video)
let msIdx = 0;
const msSlideImg = document.getElementById('msSlideImg');
const msSlideVid = document.getElementById('msSlideVid');
const msVideo = document.getElementById('msVideo');
const msCounterEl = document.getElementById('msCounter');
const msPrevBtn = document.getElementById('msPrev');
const msNextBtn = document.getElementById('msNext');

function updateMsCounter(){
  if(!msCounterEl) return;
  const lang = document.documentElement.lang || 'ar';
  const d = (window.T && window.T[lang]) ? window.T[lang] : (T[lang] || T.en || {});
  const isAr = lang === 'ar';
  const imgLbl = d.ms_img_label || (isAr ? 'صورة' : 'Image');
  const vidLbl = d.ms_vid_label || (isAr ? 'فيديو' : 'Video');
  const typeLabel = msIdx === 0 ? imgLbl : vidLbl;
  msCounterEl.textContent = `${msIdx + 1} / 2 • ${typeLabel}`;
  if(msIdx === 1){
    msCounterEl.style.top = '10px';
    msCounterEl.style.bottom = 'auto';
  } else {
    msCounterEl.style.top = 'auto';
    msCounterEl.style.bottom = '10px';
  }
}

function showMsSlide(idx){
  if(idx < 0) idx = 1;
  if(idx > 1) idx = 0;
  msIdx = idx;
  if(msIdx === 0){
    if(msSlideImg) msSlideImg.style.display = 'flex';
    if(msSlideVid) msSlideVid.style.display = 'none';
    if(msVideo) msVideo.pause();
  } else {
    if(msSlideImg) msSlideImg.style.display = 'none';
    if(msSlideVid) msSlideVid.style.display = 'flex';
  }
  updateMsCounter();
}

if(msPrevBtn) msPrevBtn.addEventListener('click', (e)=>{ e.stopPropagation(); showMsSlide(msIdx - 1); });
if(msNextBtn) msNextBtn.addEventListener('click', (e)=>{ e.stopPropagation(); showMsSlide(msIdx + 1); });
updateMsCounter();

// Idle background preloader for all card images
function preloadAllSiteImages() {
  document.querySelectorAll('.card-slider-img').forEach(el => {
    try {
      const shots = JSON.parse(el.getAttribute('data-shots') || '[]');
      preloadImageList(shots);
    } catch(e){}
  });
}
if (typeof window !== 'undefined') {
  if ('requestIdleCallback' in window) {
    window.requestIdleCallback(preloadAllSiteImages);
  } else {
    setTimeout(preloadAllSiteImages, 500);
  }
}

// ===== i18n =====
const AR = {};
document.querySelectorAll('[data-i18n]').forEach(el=>{ AR[el.dataset.i18n] = el.innerHTML; });

const T = (typeof window !== 'undefined' && window.T) ? window.T : {};

// RTL languages defined in LLM.txt
const rtlLangs = ['ar', 'ur', 'fa', 'ps', 'sd', 'ku'];

function setLang(l){
  const isAr = (l === 'ar');
  const isRtl = rtlLangs.includes(l);
  const langDict = (window.T && window.T[l]) ? window.T[l] : (T[l] || null);
  const d = isAr ? AR : langDict;
  if(!d) return;
  document.documentElement.lang = l;
  document.documentElement.dir = isRtl ? 'rtl' : 'ltr';
  document.querySelectorAll('[data-i18n]').forEach(el=>{
    const k = el.dataset.i18n;
    const value = d[k] !== undefined ? d[k] : (T.en && T.en[k] !== undefined ? T.en[k] : AR[k]);
    if(value !== undefined) el.innerHTML = value;
  });
  if(typeof updateMsCounter === 'function') updateMsCounter();
  if(typeof updateQualArchiveLocale === 'function') updateQualArchiveLocale(l);
  if(typeof updateThemeToggleLabel === 'function') updateThemeToggleLabel(l);
  safeStorage.set('cv-lang', l);
  if(typeof updateCustomSelectUI === 'function') updateCustomSelectUI(l);
}

// ===== Theme Toggle (Light Executive CV default / Dark Executive Navy) =====
const themeToggleBtn = document.getElementById('themeToggleBtn');

function getActiveTheme() {
  return document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
}

function updateThemeToggleLabel(lang) {
  if (!themeToggleBtn) return;
  const isDark = getActiveTheme() === 'dark';
  const curLang = lang || document.documentElement.lang || 'ar';
  const d = (window.T && window.T[curLang]) ? window.T[curLang] : (T[curLang] || T.en || {});
  const isAr = curLang === 'ar';
  const label = isDark
    ? (d.theme_to_light || (isAr ? 'التبديل إلى الوضع الفاتح' : 'Switch to light mode'))
    : (d.theme_to_dark || (isAr ? 'التبديل إلى الوضع الداكن' : 'Switch to dark mode'));
  themeToggleBtn.setAttribute('aria-label', label);
  themeToggleBtn.setAttribute('title', label);
  themeToggleBtn.setAttribute('aria-pressed', isDark ? 'true' : 'false');
}

function setTheme(theme) {
  const next = theme === 'dark' ? 'dark' : 'light';
  if (next === 'dark') {
    document.documentElement.setAttribute('data-theme', 'dark');
  } else {
    document.documentElement.removeAttribute('data-theme');
  }
  safeStorage.set('cv-theme', next);
  updateThemeToggleLabel();
}

if (themeToggleBtn) {
  const savedTheme = safeStorage.get('cv-theme');
  setTheme(savedTheme === 'dark' ? 'dark' : 'light');
  themeToggleBtn.addEventListener('click', () => {
    setTheme(getActiveTheme() === 'dark' ? 'light' : 'dark');
  });
}

// ===== Custom Select Dropdown Controller =====
const langWrap = document.getElementById('langSelectWrap');
const langBtn = document.getElementById('langSelectBtn');
const langVal = document.getElementById('langSelectVal');
const langDropdown = document.getElementById('langSelectDropdown');
const nativeSel = document.getElementById('langSel');

function updateCustomSelectUI(val) {
  if (!nativeSel || !langVal) return;
  const opt = Array.from(nativeSel.options).find(o => o.value === val);
  if (opt) {
    langVal.textContent = opt.textContent;
  }
  if (langDropdown) {
    langDropdown.querySelectorAll('.custom-select-opt').forEach(el => {
      const isSel = (el.dataset.value === val);
      el.classList.toggle('selected', isSel);
      el.setAttribute('aria-selected', isSel ? 'true' : 'false');
    });
  }
}

function openDropdown() {
  if (!langWrap) return;
  langWrap.classList.add('open');
  if (langBtn) langBtn.setAttribute('aria-expanded', 'true');
  const selectedItem = langDropdown ? langDropdown.querySelector('.custom-select-opt.selected') : null;
  if (selectedItem) {
    selectedItem.scrollIntoView({ block: 'nearest' });
  }
}

function closeDropdown() {
  if (!langWrap) return;
  langWrap.classList.remove('open');
  if (langBtn) langBtn.setAttribute('aria-expanded', 'false');
}

if (langWrap && langBtn && langDropdown && nativeSel) {
  Array.from(nativeSel.options).forEach(opt => {
    const item = document.createElement('div');
    item.className = 'custom-select-opt' + (opt.value === nativeSel.value ? ' selected' : '');
    item.dataset.value = opt.value;
    item.setAttribute('role', 'option');
    item.setAttribute('aria-selected', opt.value === nativeSel.value ? 'true' : 'false');
    item.textContent = opt.textContent;

    item.addEventListener('click', (e) => {
      e.stopPropagation();
      nativeSel.value = opt.value;
      setLang(opt.value);
      closeDropdown();
    });

    langDropdown.appendChild(item);
  });

  langBtn.addEventListener('click', (e) => {
    e.stopPropagation();
    if (langWrap.classList.contains('open')) {
      closeDropdown();
    } else {
      openDropdown();
    }
  });

  document.addEventListener('click', (e) => {
    if (!langWrap.contains(e.target)) {
      closeDropdown();
    }
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      closeDropdown();
    }
  });
}

if(nativeSel){
  nativeSel.addEventListener('change', e=>setLang(e.target.value));
}

const saved = safeStorage.get('cv-lang');
const availableLangs = (window.T ? Object.keys(window.T) : Object.keys(T));
if(saved && saved !== 'ar' && (availableLangs.includes(saved))){
  if(nativeSel) nativeSel.value = saved;
  setLang(saved);
} else {
  updateCustomSelectUI('ar');
}

// ===== Qualifications Archive Interactive Ledger =====
const QUAL_COURSES = [
  // 2026
  { cat: 'netsec', cls: 'issuer-satr', ar: 'Network Programming 102', en: 'Network Programming 102', issAr: 'أكاديمية طويق — سطر', issEn: 'Tuwaiq — Satr', dateAr: '14/12/2026', dateEn: '14 Dec 2026', cert: 'assets/شهادات/Network Programming102.png' },
  { cat: 'netsec', cls: 'issuer-satr', ar: 'Network Programming 101', en: 'Network Programming 101', issAr: 'أكاديمية طويق — سطر', issEn: 'Tuwaiq — Satr', dateAr: '09/12/2026', dateEn: '09 Dec 2026', cert: 'assets/شهادات/Network Programming101.png' },
  { cat: 'netsec', cls: 'issuer-tuwaiq', ar: 'دورة الشبكات — برنامج تدريبي (30 ساعة)', en: 'Computer Networking — Training Program (30 hrs)', issAr: 'أكاديمية طويق', issEn: 'Tuwaiq Academy', dateAr: 'فبراير 2026', dateEn: 'Feb 2026', cert: 'assets/شهادات/Tuwaiq CCNA.pdf' },
  // 2025
  { cat: 'dataai', cls: 'issuer-sdaia', ar: 'مفاهيم الذكاء الاصطناعي وتطبيقاته المتقدمة', en: 'Artificial Intelligence Concepts & Advanced Applications', issAr: 'سدايا SDAIA', issEn: 'SDAIA', dateAr: '28/09/2025', dateEn: '28 Sep 2025', cert: 'assets/شهادات/مفاهيم الذكاء الاصطناعي وتطبيقاته المتقدمة.pdf' },
  { cat: 'netsec', cls: 'issuer-satr', ar: 'أمن الشبكات 102', en: 'Network Security 102', issAr: 'أكاديمية طويق — سطر', issEn: 'Tuwaiq — Satr', dateAr: '23/07/2025', dateEn: '23 Jul 2025', cert: 'assets/شهادات/أمن الشبكات 102.png' },
  { cat: 'netsec', cls: 'issuer-satr', ar: 'أمن الشبكات 101', en: 'Network Security 101', issAr: 'أكاديمية طويق — سطر', issEn: 'Tuwaiq — Satr', dateAr: '18/07/2025', dateEn: '18 Jul 2025', cert: 'assets/شهادات/أمن الشبكات 101.png' },
  { cat: 'admin', cls: 'issuer-tvtc', ar: 'مهارات التسويق الحديث', en: 'Modern Marketing Skills', issAr: 'وسم المعرفة', issEn: 'Wasm Al-Ma\'rifah', dateAr: 'يوليو 2025', dateEn: 'Jul 2025', cert: 'assets/شهادات/وسم المعرفة/مهارات التسويق الحديث.pdf' },
  { cat: 'admin', cls: 'issuer-tvtc', ar: 'فن خدمة العملاء بالذكاء الاصطناعي', en: 'AI-Powered Customer Service', issAr: 'وسم المعرفة', issEn: 'Wasm Al-Ma\'rifah', dateAr: 'يونيو 2025', dateEn: 'Jun 2025', cert: 'assets/شهادات/وسم المعرفة/فن خدمة العملاء بالذكاء الاصطناعي.pdf' },
  { cat: 'netsec', cls: 'issuer-ibm', ar: 'Cybersecurity Fundamentals with Capstone Project', en: 'Cybersecurity Fundamentals with Capstone Project', issAr: 'IBM SkillsBuild', issEn: 'IBM SkillsBuild', dateAr: '25/05/2025', dateEn: '25 May 2025', cert: 'assets/شهادات/Cybersecurity Fundamentals with Capstone Project.pdf', link: 'https://www.credly.com/badges/ae9e83aa-afec-424a-9b36-8c418d2ea58c', linkAr: 'التحقق عبر Credly ↗', linkEn: 'Verify on Credly ↗' },
  { cat: 'dataai', cls: 'issuer-tvtc', ar: 'تحليل البيانات باستخدام Power BI (25 ساعة)', en: 'Data Analysis with Power BI (25 hrs)', issAr: 'وسم المعرفة · TVTC', issEn: 'Wasm · TVTC', dateAr: 'مايو 2025', dateEn: 'May 2025', cert: 'assets/شهادات/وسم المعرفة/تحليل البيانات باستخدام Power BI.pdf' },
  { cat: 'admin', cls: 'issuer-tvtc', ar: 'مهارات إخصائي الجودة وتحليل الأداء', en: 'Quality Specialist & Performance Analysis', issAr: 'وسم المعرفة', issEn: 'Wasm Al-Ma\'rifah', dateAr: 'مايو 2025', dateEn: 'May 2025', cert: 'assets/شهادات/وسم المعرفة/مهارات إخصائي الجودة وتحليل الأداء.pdf' },
  { cat: 'admin', cls: 'issuer-tvtc', ar: 'كتابة التقارير والخطابات الإدارية', en: 'Administrative Report & Letter Writing', issAr: 'وسم المعرفة', issEn: 'Wasm Al-Ma\'rifah', dateAr: 'مايو 2025', dateEn: 'May 2025', cert: 'assets/شهادات/وسم المعرفة/كتابة التقارير والخطابات الإدارية.pdf' },
  { cat: 'admin', cls: 'issuer-tvtc', ar: 'إدارة الحشود وسلامة الفعاليات', en: 'Crowd Management & Event Safety', issAr: 'وسم المعرفة', issEn: 'Wasm Al-Ma\'rifah', dateAr: 'مايو 2025', dateEn: 'May 2025', cert: 'assets/شهادات/وسم المعرفة/إدارة الحشود وسلامة الفعاليات.pdf' },
  { cat: 'netsec', cls: 'issuer-tvtc', ar: 'أساسيات الأمن السيبراني والجرائم المعلوماتية (20 ساعة)', en: 'Cybersecurity Fundamentals & Cybercrimes (20 hrs)', issAr: 'وسم المعرفة · TVTC', issEn: 'Wasm · TVTC', dateAr: 'مايو 2025', dateEn: 'May 2025', cert: 'assets/شهادات/وسم المعرفة/أساسيات الأمن السيبراني والجرائم المعلوماتية.pdf' },
  { cat: 'admin', cls: 'issuer-tvtc', ar: 'الاتصال الإداري الفعال', en: 'Effective Business Communication', issAr: 'وسم المعرفة', issEn: 'Wasm Al-Ma\'rifah', dateAr: 'مايو 2025', dateEn: 'May 2025', cert: 'assets/شهادات/وسم المعرفة/الاتصال الإداري الفعال.pdf' },
  { cat: 'dataai', cls: 'issuer-tvtc', ar: 'مهارات الإكسل وتحليل البيانات', en: 'Excel Skills & Data Analysis', issAr: 'وسم المعرفة', issEn: 'Wasm Al-Ma\'rifah', dateAr: 'مايو 2025', dateEn: 'May 2025', cert: 'assets/شهادات/وسم المعرفة/مهارات الإكسل وتحليل البيانات.pdf' },
  { cat: 'dataai', cls: 'issuer-doroob', ar: 'برنامج العروض التقديمية PowerPoint', en: 'Microsoft PowerPoint Program', issAr: 'دروب — هدف', issEn: 'Doroob — HRDF', dateAr: '29/04/2025', dateEn: '29 Apr 2025', cert: 'assets/شهادات/برنامج العروض التقديمية PowerPoint.pdf' },
  { cat: 'admin', cls: 'issuer-tvtc', ar: 'أساسيات السلامة والصحة المهنية بمعايير OSHA', en: 'OSHA Occupational Health & Safety Basics', issAr: 'وسم المعرفة', issEn: 'Wasm Al-Ma\'rifah', dateAr: 'أبريل 2025', dateEn: 'Apr 2025', cert: 'assets/شهادات/وسم المعرفة/أساسيات السلامة والصحة المهنية بمعايير OSHA.pdf' },
  { cat: 'admin', cls: 'issuer-tvtc', ar: 'إدارة الموارد البشرية الحديثة', en: 'Modern Human Resources Management', issAr: 'وسم المعرفة', issEn: 'Wasm Al-Ma\'rifah', dateAr: 'أبريل 2025', dateEn: 'Apr 2025', cert: 'assets/شهادات/وسم المعرفة/إدارة الموارد البشرية الحديثة.pdf' },
  { cat: 'dataai', cls: 'issuer-doroob', ar: 'برنامج جداول البيانات Excel', en: 'Microsoft Excel Spreadsheets Program', issAr: 'دروب — هدف', issEn: 'Doroob — HRDF', dateAr: '06/02/2025', dateEn: '06 Feb 2025', cert: 'assets/شهادات/برنامج جداول البيانات Excel.pdf' },
  // 2025 Linux Track (Satr)
  { cat: 'linux', cls: 'issuer-satr', ar: 'Command-line 106', en: 'Command-line 106', issAr: 'طويق — سطر', issEn: 'Tuwaiq — Satr', dateAr: '30/01/2025', dateEn: '30 Jan 2025', cert: 'assets/شهادات/مسار نظام linux/Command-line 106.png' },
  { cat: 'linux', cls: 'issuer-satr', ar: 'Linux: Devices', en: 'Linux: Devices', issAr: 'طويق — سطر', issEn: 'Tuwaiq — Satr', dateAr: '30/01/2025', dateEn: '30 Jan 2025', cert: 'assets/شهادات/مسار نظام linux/Linux%3A%20Devices.png' },
  { cat: 'linux', cls: 'issuer-satr', ar: 'Linux: Text Processing 102', en: 'Linux: Text Processing 102', issAr: 'طويق — سطر', issEn: 'Tuwaiq — Satr', dateAr: '29/01/2025', dateEn: '29 Jan 2025', cert: 'assets/شهادات/مسار نظام linux/Linux%3A%20Text%20Processing%20102.png' },
  { cat: 'linux', cls: 'issuer-satr', ar: 'Linux: Text Processing 101', en: 'Linux: Text Processing 101', issAr: 'طويق — سطر', issEn: 'Tuwaiq — Satr', dateAr: '29/01/2025', dateEn: '29 Jan 2025', cert: 'assets/شهادات/مسار نظام linux/Linux%3A%20Text%20Processing%20101.png' },
  { cat: 'linux', cls: 'issuer-satr', ar: 'Bash 105', en: 'Bash 105', issAr: 'طويق — سطر', issEn: 'Tuwaiq — Satr', dateAr: '28/01/2025', dateEn: '28 Jan 2025', cert: 'assets/شهادات/مسار نظام linux/Bash105.png' },
  { cat: 'linux', cls: 'issuer-satr', ar: 'Bash 104', en: 'Bash 104', issAr: 'طويق — سطر', issEn: 'Tuwaiq — Satr', dateAr: '27/01/2025', dateEn: '27 Jan 2025', cert: 'assets/شهادات/مسار نظام linux/Bash104.png' },
  { cat: 'linux', cls: 'issuer-satr', ar: 'Command-line 105', en: 'Command-line 105', issAr: 'طويق — سطر', issEn: 'Tuwaiq — Satr', dateAr: '27/01/2025', dateEn: '27 Jan 2025', cert: 'assets/شهادات/مسار نظام linux/Command-line 105.png' },
  { cat: 'linux', cls: 'issuer-satr', ar: 'Bash 103', en: 'Bash 103', issAr: 'طويق — سطر', issEn: 'Tuwaiq — Satr', dateAr: '26/01/2025', dateEn: '26 Jan 2025', cert: 'assets/شهادات/مسار نظام linux/Bash103.png' },
  { cat: 'linux', cls: 'issuer-satr', ar: 'Bash 102', en: 'Bash 102', issAr: 'طويق — سطر', issEn: 'Tuwaiq — Satr', dateAr: '26/01/2025', dateEn: '26 Jan 2025', cert: 'assets/شهادات/مسار نظام linux/Bash 102.png' },
  { cat: 'linux', cls: 'issuer-satr', ar: 'Bash 101', en: 'Bash 101', issAr: 'طويق — سطر', issEn: 'Tuwaiq — Satr', dateAr: '26/01/2025', dateEn: '26 Jan 2025', cert: 'assets/شهادات/مسار نظام linux/Bash 101.png' },
  { cat: 'linux', cls: 'issuer-satr', ar: 'Linux: Files and Permissions', en: 'Linux: Files and Permissions', issAr: 'طويق — سطر', issEn: 'Tuwaiq — Satr', dateAr: '25/01/2025', dateEn: '25 Jan 2025', cert: 'assets/شهادات/مسار نظام linux/Linux%3A%20Files%20and%20Permissions.png' },
  { cat: 'linux', cls: 'issuer-satr', ar: 'Command-line 103', en: 'Command-line 103', issAr: 'طويق — سطر', issEn: 'Tuwaiq — Satr', dateAr: '25/01/2025', dateEn: '25 Jan 2025', cert: 'assets/شهادات/مسار نظام linux/Command-line 103.png' },
  { cat: 'linux', cls: 'issuer-satr', ar: 'Command-line 102', en: 'Command-line 102', issAr: 'طويق — سطر', issEn: 'Tuwaiq — Satr', dateAr: '25/01/2025', dateEn: '25 Jan 2025', cert: 'assets/شهادات/مسار نظام linux/Command-line 102.png' },
  { cat: 'linux', cls: 'issuer-satr', ar: 'Command-line 101', en: 'Command-line 101', issAr: 'طويق — سطر', issEn: 'Tuwaiq — Satr', dateAr: '24/01/2025', dateEn: '24 Jan 2025', cert: 'assets/شهادات/مسار نظام linux/Command-line 101.png' },
  { cat: 'linux', cls: 'issuer-satr', ar: 'Linux 101', en: 'Linux 101', issAr: 'طويق — سطر', issEn: 'Tuwaiq — Satr', dateAr: '23/01/2025', dateEn: '23 Jan 2025', cert: 'assets/شهادات/مسار نظام linux/Linux 101.png' },
  // 2024
  { cat: 'dataai', cls: 'issuer-tvtc', ar: 'مهارات تطبيقات الحاسب في الأعمال المكتبية', en: 'Computer Applications in Office Work', issAr: 'الأكاديمية الدولية', issEn: 'High Int. Academy', dateAr: 'سبتمبر 2024', dateEn: 'Sep 2024', cert: 'assets/شهادات/كلية التقنيه/مهارات تطبيقات الحاسب في الأعمال المكتبية.pdf' },
  { cat: 'admin', cls: 'issuer-tvtc', ar: 'إدارة الموارد البشرية', en: 'Human Resources Management', issAr: 'الأكاديمية الدولية', issEn: 'High Int. Academy', dateAr: 'يونيو 2024', dateEn: 'Jun 2024', cert: 'assets/شهادات/كلية التقنيه/إدارة الموارد البشرية.pdf' },
  { cat: 'linux', cls: 'issuer-satr', ar: 'أساسيات نظام لينكس Linux', en: 'Linux Basics Course', issAr: 'FlexCourses', issEn: 'FlexCourses', dateAr: '04/01/2024', dateEn: '04 Jan 2024', cert: 'assets/شهادات/أساسيات نظام لينكس Linux.pdf' },
  // 2020-2022
  { cat: 'netsec', cls: 'issuer-shield', ar: 'الأمن السيبراني', en: 'Cybersecurity', issAr: 'أكاديمية منشآت', issEn: 'Monsha\'at Academy', dateAr: 'سبتمبر 2022', dateEn: 'Sep 2022', cert: 'assets/شهادات/الأمن السيبراني.pdf' },
  { cat: 'dataai', cls: 'issuer-vol', ar: 'الرخصة الدولية لقيادة الحاسوب — المهارات الأساسية (إتمام المساقات)', en: 'ICDL Core Skills (Track Completion)', issAr: 'إدراك · Specto', issEn: 'Edraak · Specto', dateAr: '06/03/2022', dateEn: '06 Mar 2022', cert: 'assets/شهادات/الرخصة الدولية لقيادة الحاسوب - المهارات الأساسية (إتمام مساقات التخصص).pdf' },
  { cat: 'netsec', cls: 'issuer-shield', ar: 'مبادرة درع للأمن السيبراني (Penetration Testing)', en: 'Shield Cybersecurity Initiative (Penetration Testing)', issAr: 'شركة درع لتقنية المعلومات', issEn: 'Shield IT', dateAr: 'فبراير 2022', dateEn: 'Feb 2022', cert: 'assets/شهادات/مبادرة درع للأمن السيبراني (Penetration Testing - Shield Cybersecurity).pdf' },
  { cat: 'admin', cls: 'issuer-vol', ar: 'اصنع لعبتك على هاتفك الذكي', en: 'Build Your Own Mobile Game', issAr: 'العطاء الرقمي', issEn: 'Digital Giving', dateAr: '12/11/2020', dateEn: '12 Nov 2020', cert: 'assets/شهادات/مبادرة العطاء الرقمي/اصنع لعبتك على هاتفك الذكي.jpg' },
  { cat: 'admin', cls: 'issuer-vol', ar: 'التحول الرقمي في مستقبل مكة المكرمة', en: 'Digital Transformation in Makkah\'s Future', issAr: 'العطاء الرقمي', issEn: 'Digital Giving', dateAr: '05/11/2020', dateEn: '05 Nov 2020', cert: 'assets/شهادات/مبادرة العطاء الرقمي/التحول الرقمي في مستقبل مكة المكرمة.jpg' },
  { cat: 'admin', cls: 'issuer-vol', ar: 'إدارة البيانات', en: 'Data Management', issAr: 'العطاء الرقمي', issEn: 'Digital Giving', dateAr: '04/11/2020', dateEn: '04 Nov 2020', cert: 'assets/شهادات/مبادرة العطاء الرقمي/إدارة البيانات.jpg' },
  { cat: 'admin', cls: 'issuer-vol', ar: 'علم النفس السيبراني', en: 'Cyber Psychology', issAr: 'العطاء الرقمي', issEn: 'Digital Giving', dateAr: '04/11/2020', dateEn: '04 Nov 2020', cert: 'assets/شهادات/مبادرة العطاء الرقمي/علم النفس السيبراني.jpg' },
  { cat: 'admin', cls: 'issuer-vol', ar: 'نظام الاستجابة الإلكتروني Poll Everywhere', en: 'Poll Everywhere Interactive Response System', issAr: 'العطاء الرقمي', issEn: 'Digital Giving', dateAr: '03/11/2020', dateEn: '03 Nov 2020', cert: 'assets/شهادات/مبادرة العطاء الرقمي/نظام الاستجابة الإلكتروني Poll Everywhere.jpg' },
  { cat: 'admin', cls: 'issuer-vol', ar: 'لغة Kotlin لتطوير تطبيقات أندرويد', en: 'Kotlin for Android App Development', issAr: 'العطاء الرقمي', issEn: 'Digital Giving', dateAr: '01/11/2020', dateEn: '01 Nov 2020', cert: 'assets/شهادات/مبادرة العطاء الرقمي/لغة Kotlin لتطوير تطبيقات أندرويد.jpg' },
  { cat: 'admin', cls: 'issuer-lab', ar: 'مبادئ المحاسبة المالية', en: 'Financial Accounting Principles', issAr: 'معهد الإدارة — إثرائي', issEn: 'IPA — Ethrai', dateAr: '29/05/2020', dateEn: '29 May 2020', cert: 'assets/شهادات/مبادئ المحاسبة المالية.pdf' },
  { cat: 'netsec', cls: 'issuer-lab', ar: 'أساسيات أمن المعلومات', en: 'Information Security Basics', issAr: 'معهد الإدارة — إثرائي', issEn: 'IPA — Ethrai', dateAr: '27/05/2020', dateEn: '27 May 2020', cert: 'assets/شهادات/أساسيات أمن المعلومات.pdf' }
];

const qualArchiveGrid = document.getElementById('qualArchiveGrid');
const qualArchiveEmpty = document.getElementById('qualArchiveEmpty');
const qualArchiveSearch = document.getElementById('qualArchiveSearch');
const qualFilterBtns = document.querySelectorAll('.qual-filter-btn');
let activeQualCat = 'all';

function renderQualArchive(lang) {
  if (!qualArchiveGrid) return;
  const curLang = lang || document.documentElement.lang || 'ar';
  const isAr = curLang === 'ar';
  const query = (qualArchiveSearch ? qualArchiveSearch.value : '').trim().toLowerCase();
  const filtered = QUAL_COURSES.filter(c => {
    if (activeQualCat !== 'all' && c.cat !== activeQualCat) return false;
    if (!query) return true;
    const hay = [c.ar, c.en, c.issAr, c.issEn, c.dateAr, c.dateEn].join(' ').toLowerCase();
    return hay.includes(query);
  });

  qualArchiveGrid.innerHTML = '';
  if (qualArchiveEmpty) qualArchiveEmpty.hidden = filtered.length > 0;

  filtered.forEach(c => {
    const card = document.createElement('div');
    card.className = 'archive-course-card';
    card.dataset.cat = c.cat;

    const top = document.createElement('div');
    top.className = 'archive-course-top';

    const iss = document.createElement('span');
    iss.className = 'cert-issuer ' + c.cls;
    iss.textContent = isAr ? c.issAr : c.issEn;

    const dt = document.createElement('span');
    dt.className = 'archive-course-date';
    dt.textContent = isAr ? c.dateAr : c.dateEn;

    top.appendChild(iss);
    top.appendChild(dt);

    const title = document.createElement('div');
    title.className = 'archive-course-title';
    title.textContent = isAr ? c.ar : c.en;

    card.appendChild(top);
    card.appendChild(title);

    if (c.cert || c.link) {
      const linksRow = document.createElement('div');
      linksRow.style.cssText = 'display:flex;gap:12px;flex-wrap:wrap;margin-top:4px';
      if (c.cert) {
        const ca = document.createElement('a');
        ca.className = 'archive-course-link';
        ca.href = c.cert;
        ca.target = '_blank';
        ca.rel = 'noopener';
        const d = (window.T && window.T[curLang]) ? window.T[curLang] : (T[curLang] || T.en || {});
        ca.textContent = d.view_cert || (isAr ? 'عرض الشهادة ↗' : 'View Certificate ↗');
        linksRow.appendChild(ca);
      }
      if (c.link) {
        const a = document.createElement('a');
        a.className = 'archive-course-link';
        a.href = c.link;
        a.target = '_blank';
        a.rel = 'noopener';
        const d = (window.T && window.T[curLang]) ? window.T[curLang] : (T[curLang] || T.en || {});
        a.textContent = d.credly_verify_short || (isAr ? c.linkAr : c.linkEn);
        linksRow.appendChild(a);
      }
      card.appendChild(linksRow);
    }

    qualArchiveGrid.appendChild(card);
  });
}

function updateQualArchiveLocale(lang) {
  const curLang = lang || document.documentElement.lang || 'ar';
  const isAr = curLang === 'ar';
  const d = (window.T && window.T[curLang]) ? window.T[curLang] : (T[curLang] || T.en || {});
  if (qualArchiveSearch) {
    qualArchiveSearch.placeholder = d.qual_search_placeholder || (isAr ? 'ابحث باسم الدورة أو الجهة...' : 'Search by course or issuer...');
    qualArchiveSearch.setAttribute('aria-label', d.qual_search_label || (isAr ? 'بحث في سجل الدورات' : 'Search training log'));
  }
  renderQualArchive(lang);
}

if (qualFilterBtns.length) {
  qualFilterBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      activeQualCat = btn.dataset.qualFilter || 'all';
      qualFilterBtns.forEach(b => b.classList.toggle('active', b === btn));
      renderQualArchive();
    });
  });
}
if (qualArchiveSearch) {
  qualArchiveSearch.addEventListener('input', () => renderQualArchive());
}
document.querySelectorAll('[data-open-qual]').forEach(btn => {
  btn.addEventListener('click', () => {
    const targetCat = btn.dataset.openQual || 'all';
    const archiveDetails = document.querySelector('.qual-archive');
    if (archiveDetails) {
      archiveDetails.open = true;
      archiveDetails.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
    activeQualCat = targetCat;
    qualFilterBtns.forEach(b => b.classList.toggle('active', (b.dataset.qualFilter || 'all') === targetCat));
    renderQualArchive();
  });
});
updateQualArchiveLocale(document.documentElement.lang || 'ar');

(function loadStoreStats() {
  const nodes = document.querySelectorAll('[data-store-downloads]');
  if (!nodes.length) return;
  fetch('assets/store-stats.json', { cache: 'no-store' })
    .then(r => (r.ok ? r.json() : null))
    .then(data => {
      if (!data) return;
      nodes.forEach(el => {
        const pkg = el.getAttribute('data-store-downloads');
        if (pkg && data[pkg] && data[pkg].downloads) {
          el.textContent = data[pkg].downloads;
        }
      });
    })
    .catch(() => {});
})();
