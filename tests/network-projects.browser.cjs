// The user removed the fundamentals from the portfolio; source assets remain preserved.
const {chromium}=require('playwright');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',headless:true,args:['--no-sandbox']});
 const page=await browser.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto('http://127.0.0.1:8765/',{waitUntil:'domcontentloaded'});
 if(await page.locator('#network-projects,.network-card:not(.enterprise-card)').count())throw Error('Removed fundamentals still displayed');
 if(await page.locator('script[src="network-data.js"]').count())throw Error('Unused legacy index still loaded');
 if((await page.locator('body').textContent()).includes('أرشيف الأساسيات'))throw Error('Removed archive title still visible');
 await page.setViewportSize({width:390,height:844});
 if(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth))throw Error('Mobile overflow');
 const plain=await browser.newPage({javaScriptEnabled:false});await plain.goto('http://127.0.0.1:8765/');
 if(await plain.locator('#network-projects').count())throw Error('Legacy section remains without JS');
 if(await plain.locator('.enterprise-card').count()!==13)throw Error('Business source cards missing');
 if(errors.length)throw Error(JSON.stringify(errors));
 await browser.close();console.log(JSON.stringify({passed:true,legacyCards:0,noLegacyScript:true,mobile:true,noJS:true,errors}));
})().catch(e=>{console.error(e);process.exit(1)});
