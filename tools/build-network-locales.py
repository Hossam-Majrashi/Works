#!/usr/bin/env python3
"""Build OFFLINE network translations from PUBLIC text only. Never submit CLI, disks or secrets.
Uses Google's public translation endpoint at build time; browser readers make no translation-service requests.
Machine translations are explicitly labeled and need human technical review. Existing cache is reused.
"""
from pathlib import Path
from html.parser import HTMLParser
from concurrent.futures import ThreadPoolExecutor,as_completed
import argparse,json,re,time,urllib.request,urllib.parse,importlib.util
from network_documents import blocks
SITE=Path(__file__).resolve().parents[1];ROOT=SITE/'assets/network-locales'

def norm(text):return re.sub(r'\s+',' ',text).strip()
class Texts(HTMLParser):
    def __init__(self):super().__init__();self.skip=0;self.values=[];self.options=[];self.option=None
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag in ('script','style','pre','code'):self.skip+=1
        if tag=='option':self.option=attrs.get('value')
        self.values.extend(attrs[k] for k in ('alt','aria-label') if k in attrs)
    def handle_endtag(self,tag):
        if tag in ('script','style','pre','code'):self.skip=max(0,self.skip-1)
        if tag=='option':self.option=None
    def handle_data(self,text):
        if self.option:self.options.append({'code':self.option,'label':text})
        if not self.skip:self.values.append(text)

def prepare():
    ROOT.mkdir(parents=True,exist_ok=True);catalog=set()
    def add(text,force=False):
        text=norm(text.replace('**',''))
        if not text or text.startswith(('http://','https://')):return
        if not force and not re.search(r'[\u0600-\u06ff]',text) and (not re.search(r'[a-z]{3}',text) or not re.search(r'\s',text)):return
        catalog.add(text)
    def doc_parts(text):
        for part in re.split(r'(https://[^\s)]+|`[^`]+`)',text):
            if not part.startswith(('https://','`')):add(part)
    def walk(value):
        if isinstance(value,dict):
            for key,item in value.items():
                if isinstance(item,str) and key in ('title','description','delta','incident','limits','explanation','expected','task','reason','decision','kind','businessAr','businessEn','ar','en'):
                    add(item)
                    if key=='explanation':add('الوظيفة: '+item)
                elif key in ('workOrders','commandNotes'):
                    for text in item:add(text)
                elif isinstance(item,(list,dict)):walk(item)
        elif isinstance(value,list):
            for item in value:walk(item)
    builder_spec=importlib.util.spec_from_file_location('business_builder',SITE/'tools/build-enterprise-projects.py')
    builder=importlib.util.module_from_spec(builder_spec);builder_spec.loader.exec_module(builder)
    projects=[]
    for group in ('network-projects','enterprise-networks'):
        for project in json.loads((SITE/'assets'/group/'manifest.json').read_text()):
            folder=SITE/project['assetPath']
            if not project.get('enterprise'):
                project['documents']={key:blocks((folder/'README.md').read_text()) for key in ('implementation','sources','operations','packet')}
                (folder/'project.json').write_text(json.dumps(project,ensure_ascii=False,indent=2)+'\n')
            else:project=json.loads((folder/'project.json').read_text())
            projects.append(project);walk(project)
            if project.get('enterprise') and project.get('platform')!='packet-tracer' and project.get('labType')!='campus-ospf':
                spec=json.loads((folder/'project-spec.json').read_text())
                for image in ('shot1.png','shot1.svg'):
                    alternate={**project,'imageName':image};markup=Texts();markup.feed(builder.cards([alternate]))
                    for text in markup.values:add(text)
                    for block in blocks(builder.readme(spec,alternate)):
                        if block['kind']!='code':
                            for text in block.get('cells',[block.get('text','')]):doc_parts(text)
            for doc in project['documents'].values():
                for block in doc:
                    if block['kind']=='code':continue
                    for text in block.get('cells',[block.get('text','')]):doc_parts(text)
            add(f'{project["number"]:02d} — {project["title"]}')
            add('الإضافة عن المرحلة السابقة: '+project['delta'])
            if project.get('incident'):add('عطل عملي للتشخيص: '+project['incident'])
            for source in project.get('sources',[]):add(source['kind']+' — '+source['decision'])
            for test in project['tests']:add('المتوقع: '+test['expected'])
            for guide in project.get('commandGuides',[]):
                for section in guide['sections']:
                    for item in section['commands']:add('الوظيفة: '+item['explanation'])
            proof=project.get('verification',{});count=len(proof.get('checks',[]))
            if proof.get('passed'):add(f'حالة التحقق: نجحت {count} اختبارات أساسية مسجلة على GNS3 2.2.61 وRouterOS 7.20.4. راجع verification.json داخل الحزمة للتفاصيل والقيود؛ ليست جميع اختبارات القبول أدناه مثبتة.')
            elif proof.get('basicChecksPassed'):add(f'حالة التحقق: نجح {count} فحصًا وظيفيًا أساسيًا على المحاكاة الحالية. القبول الشامل غير مكتمل؛ لا يثبت ذلك الأداء الإنتاجي أو استرجاع النسخ أو جميع حالات المنع. التفاصيل في verification.json.')
    html=(SITE/'index.html').read_text();parser=Texts();parser.feed(html[html.index('<select id="langSel"'):html.index('</select>',html.index('<select id="langSel"'))+9]);languages=parser.options
    for start,end in [('<!-- NETWORK PROJECTS START','<!-- NETWORK PROJECTS END'),('<!-- ENTERPRISE NETWORKS START','<!-- ENTERPRISE NETWORKS END')]:
        if start not in html:continue
        fragment=html[html.index(start):html.index(end)];p=Texts();p.feed(fragment)
        for text in p.values:add(text)
    lightbox=Texts();lightbox.feed(html[html.index('id="lightbox"'):])
    for text in lightbox.values:add(text)
    add('1 / 1 • صورة',True)
    for file in ('network-projects.js','network-guide.html','network-guide.js'):
        source=(SITE/file).read_text();p=Texts()
        if file.endswith('.html'):p.feed(source)
        elif file=='network-projects.js':p.feed(re.search(r'dialog.innerHTML = `([\s\S]*?)`;',source).group(1))
        for text in p.values:add(text)
        for match in re.finditer(r"'([^'\n]*)'",source):
            if re.search(r'[\u0600-\u06ff]',match.group(1)):add(match.group(1))
    for word in ('Device','Function','Allow','Deny','دليل التنفيذ','المراجع وقرارات التصميم','التشخيص والتسليم','مسار الحزمة','دليل الأوامر المشروح'):add(word,True)
    (ROOT/'languages.json').write_text(json.dumps(languages,ensure_ascii=False,indent=2)+'\n')
    (ROOT/'catalog.json').write_text(json.dumps(sorted(catalog),ensure_ascii=False,indent=2)+'\n')
    print('Languages',len(languages),'unique text',len(catalog),'characters',sum(map(len,catalog)),flush=True)
    return languages,sorted(catalog)

def translate_language(language,catalog):
    code=language['code'];path=ROOT/(code+'.json')
    saved=json.loads(path.read_text()).get('strings',{}) if path.exists() else {}
    missing=[s for s in catalog if s not in saved]
    batches=[];batch=[];size=0
    for text in missing:
        if batch and (size+len(text)>3200 or len(batch)>=24):batches.append(batch);batch=[];size=0
        batch.append(text);size+=len(text)
    if batch:batches.append(batch)
    target='ckb' if code=='ku' else code
    for index,batch in enumerate(batches):
        data=urllib.parse.urlencode([('q',text) for text in batch]).encode()
        url='https://translate.googleapis.com/translate_a/t?'+urllib.parse.urlencode({'client':'dict-chrome-ex','sl':'auto','tl':target})
        for attempt in range(7):
            try:
                request=urllib.request.Request(url,data=data,headers={'User-Agent':'Mozilla/5.0','Content-Type':'application/x-www-form-urlencoded'})
                with urllib.request.urlopen(request,timeout=60) as response:result=json.load(response)
                if len(result)!=len(batch):raise ValueError('Translation result length mismatch')
                for original,translated in zip(batch,result):
                    value=translated[0] if isinstance(translated,list) else translated
                    if not isinstance(value,str) or not value.strip():
                        if not any(c.isalpha() for c in original):value=original
                        else:
                            fallback='https://translate.googleapis.com/translate_a/single?'+urllib.parse.urlencode({'client':'gtx','sl':'auto','tl':target,'dt':'t','q':original})
                            with urllib.request.urlopen(fallback,timeout=30) as response:parts=json.load(response)
                            value=''.join(part[0] for part in parts[0] if part[0])
                            if not value.strip():raise ValueError('Empty translation for '+repr(original))
                    saved[original]=value
                path.write_text(json.dumps({'language':code,'method':'machine-translation-public-text-only','provider':'Google Translate; build-time only; technical human review required','strings':saved},ensure_ascii=False,indent=2)+'\n')
                break
            except Exception as error:
                print('RETRY',code,index,attempt,type(error).__name__,str(error),flush=True)
                if attempt==6:raise
                time.sleep(min(60,3*2**attempt))
        print('BATCH',code,index+1,'/',len(batches),flush=True)
        time.sleep(.25)
    print('TRANSLATED',code,len(saved),'new batches',len(batches),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--translate',action='store_true');parser.add_argument('--languages');args=parser.parse_args()
    languages,catalog=prepare()
    if args.languages:languages=[l for l in languages if l['code'] in args.languages.split(',')]
    if args.translate:
        with ThreadPoolExecutor(max_workers=4) as executor:
            futures={executor.submit(translate_language,l,catalog):l['code'] for l in languages}
            for future in as_completed(futures):
                try:future.result()
                except Exception as error:print('FAILED',futures[future],type(error).__name__,str(error),flush=True);raise
