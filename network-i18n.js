/* Offline, scoped network translations. CLI/code and topology identifiers are never translated. */
(() => {
  'use strict';
  const cache = new Map();
  const originals = new WeakMap();
  const attributes = new WeakMap();
  let revision = 0;
  const normalize = value => value.replace(/\s+/g, ' ').trim();
  const language = () => document.documentElement.lang || 'ar';
  const rtl = new Set(['ar','ur','fa','ps','sd','ku']);
  async function dictionary(lang) {
    if (!cache.has(lang)) cache.set(lang, fetch(`assets/network-locales/${encodeURIComponent(lang)}.json`).then(response => {
      if (!response.ok) throw new Error('Network translation unavailable');
      return response.json();
    }).catch(error => { cache.delete(lang); throw error; }));
    return cache.get(lang);
  }
  async function refresh() {
    const version = ++revision, lang = language();
    let data;
    try { data = await dictionary(lang); }
    catch (_) { document.documentElement.dataset.networkTranslation = 'unavailable'; return; }
    if (version !== revision || lang !== language()) return;
    const translate=source=>{const value=data.strings[normalize(source)] || source;return rtl.has(lang)?value:value.replace(/،/g,',').replace(/؛/g,';').replace(/؟/g,'?')};
    const roots = [...document.querySelectorAll('.network-card,.network-intro,#network-projects,#enterprise-networks,#network-project-dialog,[data-network-reader]')];
    const lightbox=document.querySelector('#lightbox');
    if(lightbox && /assets\/network-/.test(document.querySelector('#lbImg')?.src || ''))roots.push(lightbox);
    roots.forEach(root => {
      root.lang = lang; root.dir = rtl.has(lang) ? 'rtl' : 'ltr';
      const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
      while (walker.nextNode()) {
        const node = walker.currentNode;
        if (!normalize(node.nodeValue) || node.parentElement.closest('pre,code,script,style,[data-no-translate]')) continue;
        if (!originals.has(node)) originals.set(node, node.nodeValue);
        const source = originals.get(node), key = normalize(source);
        if (data.strings[key]) node.nodeValue = source.replace(source.trim(), translate(source));
        else node.nodeValue = translate(source);
      }
      root.querySelectorAll('[aria-label],img[alt]').forEach(element => {
        if (!attributes.has(element)) attributes.set(element, {});
        const saved = attributes.get(element);
        for (const key of ['aria-label','alt']) if (element.hasAttribute(key)) {
          const value=element.getAttribute(key);
          if (!(key in saved) || saved[key].last!==value) saved[key]={source:value,last:value};
          const translated=translate(saved[key].source);
          element.setAttribute(key,translated);saved[key].last=translated;
        }
      });
    });
    document.querySelectorAll('.network-card').forEach(card=>{
      const id=card.querySelector('[data-network-open]')?.dataset.networkOpen;
      card.querySelectorAll('a[href$="/README.md"]').forEach(link=>{link.dataset.networkDocument='implementation';link.dataset.project=id});
    });
    document.querySelectorAll('[data-network-document]').forEach(link => {
      const url = new URL('network-guide.html', location.href);
      url.searchParams.set('project',link.dataset.project);
      url.searchParams.set('view',link.dataset.networkDocument);
      url.searchParams.set('lang',lang);link.href=url.href;
    });
    document.documentElement.dataset.networkTranslation = lang;
    document.dispatchEvent(new CustomEvent('network:translated',{detail:{language:lang}}));
  }
  window.NetworkI18n = { refresh, language, dictionary, normalize };
  new MutationObserver(refresh).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
  window.addEventListener('storage',event=>{if(event.key==='cv-lang' && event.newValue){
    if(typeof window.setLang==='function'){
      const select=document.querySelector('#langSel');if(select)select.value=event.newValue;
      window.setLang(event.newValue);
    }else document.documentElement.lang=event.newValue;
  }});
  document.addEventListener('click',event=>{if(event.target.closest('.network-gallery'))requestAnimationFrame(refresh)});
  refresh();
})();
