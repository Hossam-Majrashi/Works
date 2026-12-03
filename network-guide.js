(() => {
  'use strict';
  const params=new URLSearchParams(location.search);
  const id=params.get('project'),view=params.get('view') || 'implementation';
  const titles={implementation:'دليل التنفيذ',sources:'المراجع وقرارات التصميم',operations:'التشخيص والتسليم',packet:'مسار الحزمة',commands:'دليل الأوامر المشروح'};
  const content=document.getElementById('reader-content'),selector=document.getElementById('reader-language');
  const append=(tag,text,parent=content)=>{const node=document.createElement(tag);node.textContent=text;parent.append(node);return node;};
  function inline(text,parent){
    const parts=text.split(/(https:\/\/[^\s)]+|`[^`]+`)/g);
    parts.forEach(part=>{if(part.startsWith('https://')){const a=append('a',part,parent);a.href=part;a.target='_blank';a.rel='noopener';}else if(part.startsWith('`'))append('code',part.slice(1,-1),parent);else parent.append(document.createTextNode(part.replace(/\*\*/g,'')));});
  }
  function renderBlocks(blocks){
    let list=null,table=null;
    blocks.forEach(block=>{
      if(block.kind!=='item')list=null;if(block.kind!=='row')table=null;
      if(block.kind==='code'){append('pre',block.text);return;}
      if(block.kind==='item'){if(!list){list=document.createElement('ul');content.append(list);}inline(block.text,append('li','',list));return;}
      if(block.kind==='row'){
        if(!table){const wrap=document.createElement('div');wrap.className='network-table-wrap';table=document.createElement('table');wrap.append(table);content.append(wrap);}
        const row=document.createElement('tr');block.cells.forEach(cell=>inline(cell,append('td','',row)));table.append(row);return;
      }
      inline(block.text,append(block.kind==='heading'?'h'+Math.max(2,block.level):'p',''));
    });
  }
  function setLanguage(lang){document.documentElement.lang=lang;document.documentElement.dir=['ar','ur','fa','ps','sd','ku'].includes(lang)?'rtl':'ltr';selector.value=lang;params.set('lang',lang);history.replaceState(null,'','?'+params);try{localStorage.setItem('cv-lang',lang)}catch(_){}window.NetworkI18n.refresh();}
  (async()=>{
    try{
      const languageResponse=await fetch('assets/network-locales/languages.json');if(!languageResponse.ok)throw Error('languages');
      const languages=await languageResponse.json();languages.forEach(item=>selector.add(new Option(item.label,item.code)));
      let saved;try{saved=localStorage.getItem('cv-lang')}catch(_){}
      setLanguage(languages.some(item=>item.code===params.get('lang'))?params.get('lang'):languages.some(item=>item.code===saved)?saved:'ar');
      if(!/^(e\d{2}|\d{2})-[a-z-]+$/.test(id || '') || !(view in titles))throw Error('invalid selection');
      const response=await fetch(`assets/network-${id}/project.json`);if(!response.ok)throw Error('project');const project=await response.json();if(project.id!==id)throw Error('project mismatch');
      document.getElementById('reader-title').textContent=project.title;
      const nav=document.getElementById('reader-navigation');
      Object.entries(titles).forEach(([key,title])=>{const a=append('a',title,nav);a.className='btn btn-o';a.dataset.project=id;a.dataset.networkDocument=key;a.href=`?project=${id}&view=${key}&lang=${document.documentElement.lang}`;if(key===view)a.setAttribute('aria-current','page');});
      content.replaceChildren();append('h2',titles[view]);
      if(view==='commands'){
        (project.commandGuides || []).forEach(guide=>{
          append('h3',guide.name).dataset.noTranslate='';guide.sections.forEach(section=>{
            append('h4',section.title);append('p',section.description);section.commands.forEach(item=>{append('pre',(item.prompt ?? guide.prompt)+' '+item.command);append('p',item.explanation);});
        });});
      }else renderBlocks(project.documents[view] || []);
      document.getElementById('reader-back').href='index.html'+(project.enterprise?'#enterprise-networks':'#network-projects');
      await window.NetworkI18n.refresh();
      document.documentElement.dataset.networkReaderState='ready';
    }catch(_){content.replaceChildren();append('p','تعذر تحميل الدليل. تحقق من الرابط والخادم المحلي؛ لم تُعرض نتائج بديلة أو مترجمة على نحو مضلل.');window.NetworkI18n.refresh();}
  })();
  document.addEventListener('network:translated',()=>{document.title=document.getElementById('reader-title').textContent+' — '+(document.querySelector('#reader-navigation [aria-current="page"]')?.textContent || '')});
  selector.addEventListener('change',()=>setLanguage(selector.value));
  window.addEventListener('storage',event=>{if(event.key==='cv-lang' && event.newValue && [...selector.options].some(option=>option.value===event.newValue))setLanguage(event.newValue)});
})();
