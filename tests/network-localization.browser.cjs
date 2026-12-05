const {chromium}=require('playwright');
const fs=require('fs');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',headless:true,args:['--no-sandbox']});
 const context=await browser.newContext({viewport:{width:1440,height:1000}});const page=await context.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
 const languages=JSON.parse(fs.readFileSync('site/assets/network-locales/languages.json'));
 const projects=JSON.parse(fs.readFileSync('site/assets/enterprise-networks/manifest.json'));
 const arabic=root=>{const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT),found=[];while(walker.nextNode()){const n=walker.currentNode;if(!n.parentElement.closest('pre,code,[data-no-translate]')&&/[\u0600-\u06ff]/.test(n.nodeValue))found.push(n.nodeValue.trim())}return found};
 await page.goto('http://127.0.0.1:8765/');
 for(const language of languages){
  await page.selectOption('#langSel',language.code);
  await page.waitForFunction(code=>document.documentElement.dataset.networkTranslation===code,language.code);
  for(const selector of ['#enterprise-01','#enterprise-13']){
   const card=page.locator(selector);
   if(await card.getAttribute('lang')!==language.code)throw Error('Card language mismatch '+selector+'/'+language.code);
   const expectedDirection=['ar','ur','fa','ps','sd','ku'].includes(language.code)?'rtl':'ltr';
   if(await card.evaluate(el=>getComputedStyle(el).direction)!==expectedDirection)throw Error('Computed card direction '+selector+'/'+language.code);
   const href=await card.locator('[data-network-document="implementation"]').getAttribute('href');
   if(new URL(href).searchParams.get('lang')!==language.code)throw Error('Guide URL language mismatch '+selector+'/'+language.code);
  }
 }
 await page.selectOption('#langSel','en');await page.waitForFunction(()=>document.documentElement.dataset.networkTranslation==='en');
 for(const selector of ['#enterprise-01','#enterprise-13']){
  const cardArabic=await page.locator(selector).evaluate(arabic);
  if(cardArabic.length)throw Error('English card Arabic: '+selector+' '+JSON.stringify(cardArabic));
 }
 await page.locator('#enterprise-13 [data-network-open]').click();await page.locator('#network-project-dialog').waitFor({state:'visible'});
 const ios=fs.readFileSync('site/assets/network-e13-campus-ospf/configs/R1.rsc','utf8');
 if(await page.locator('#network-command-code').textContent()!==ios)throw Error('English changed executable CLI');
 const dialogArabic=await page.locator('#network-project-dialog').evaluate(arabic);if(dialogArabic.length)throw Error('English dialog Arabic: '+JSON.stringify(dialogArabic));
 await page.keyboard.press('Escape');
 for(const project of projects){
  for(const view of ['implementation','sources','operations']){
   await page.goto(`http://127.0.0.1:8765/network-guide.html?project=${project.id}&view=${view}&lang=en`);
   await page.waitForSelector('html[data-network-reader-state="ready"]');
   if(await page.locator('html').getAttribute('dir')!=='ltr')throw Error('Reader direction');
   const found=await page.locator('[data-network-reader]').evaluate(arabic);
   if(found.length)throw Error(`Untranslated English document ${project.id}/${view}: `+JSON.stringify(found.slice(0,8)));
  }
 }
 if(errors.length)throw Error(JSON.stringify(errors));
 await browser.close();console.log(JSON.stringify({passed:true,languages:languages.length,englishDocuments:projects.length*3,errors}));
})().catch(error=>{console.error(error);process.exit(1)});
