/* Isolated enhancement: plain links and project downloads still work without JS. */
(() => {
  'use strict';
  const projects = [...(window.ENTERPRISE_NETWORK_PROJECTS || []), ...(window.NETWORK_PROJECTS || [])];
  if (!Array.isArray(projects) || typeof HTMLDialogElement === 'undefined') return;
  const dialog = document.createElement('dialog');
  dialog.className = 'network-dialog';
  dialog.id = 'network-project-dialog';
  dialog.lang = 'ar';
  dialog.dir = 'rtl';
  dialog.setAttribute('aria-labelledby', 'network-dialog-title');
  dialog.innerHTML = `
    <header class="network-dialog-head"><div><div class="sub" id="network-dialog-platform">محاكاة شبكات · RouterOS 7 / Linux / VPCS</div><h2 id="network-dialog-title"></h2></div><button type="button" class="network-close" aria-label="إغلاق تفاصيل المشروع">✕</button></header>
    <div class="network-dialog-body">
      <p class="network-dialog-warning" id="network-dialog-warning">هذه إعدادات بداية لمختبر معزول على أجهزة CHR نظيفة؛ لا تُطبّقها على شبكة فعلية. عرّف LabPassword بكلمة مرور تختارها قبل التطبيق. لا تضع كلمات المرور أو مفاتيح VPN الخاصة في الموقع. الإعدادات لا تُطبّق تلقائيًا عند فتح GNS3. سجل الاختبارات الأساسية لا يمثل اختبار قبول شاملًا أو اعتمادًا أمنيًا.</p>
      <p id="network-dialog-verification" class="network-delta"></p>
      <p id="network-dialog-description"></p>
      <p id="network-dialog-delta" class="network-delta"></p>
      <details id="network-business-details" hidden><summary id="network-business-summary">احتياج الشركة والصلاحيات والمراجع وحدود المحاكاة</summary><details><summary>الأقسام والأجهزة وأوامر العمل</summary><ul id="network-business-departments"></ul><h3>طلبات عمل تحاكي مهام الشركة</h3><ol id="network-business-work"></ol><p>هذه طلبات محاكاة للتنفيذ والتوثيق، وليست بلاغات عملاء أُنجزت فعلًا.</p></details><p id="network-business-incident"></p><p id="network-business-limits" class="network-dialog-warning"></p><h3>مصادر التصميم — الرسمي وتجارب المجتمع</h3><ul id="network-business-sources"></ul><h3 id="network-policy-title">سياسة الحركة الموجّهة — Forward: السماح والمنع</h3><p class="sub" id="network-policy-note">الردود established/related تُقبل أولًا. ترتيب القواعد التنفيذي في ملفات الأجهزة؛ قواعد input وDHCP/DNS إلى الراوتر منفصلة. VLAN وحدها لا تمنع اتصال الأجهزة داخلها.</p><div class="network-table-wrap"><table><thead><tr><th>الموقع</th><th>المصدر</th><th>الوجهة</th><th>البروتوكول/المنفذ</th><th>الدخول ← الخروج</th><th>القرار</th><th>السبب</th></tr></thead><tbody id="network-business-policy"></tbody></table></div></details>
      <div class="network-actions"><a id="network-dialog-download" class="btn btn-p" download>تحميل مشروع GNS3</a><a id="network-dialog-guide" class="btn btn-o" target="_blank" rel="noopener">دليل التشغيل الكامل</a></div>
      <details><summary>خطة العناوين وربط الأجهزة</summary><div class="network-table-wrap"><table><caption id="network-address-caption">العناوين والواجهات — عناوين DHCP تُقرأ بعد التشغيل</caption><thead><tr><th>الجهاز</th><th>الواجهة</th><th>العنوان</th><th>VLAN</th></tr></thead><tbody id="network-addresses"></tbody></table></div><pre id="network-wiring" dir="ltr"></pre></details>
      <details open><summary>اختبارات القبول والنتائج المتوقعة</summary><p class="sub">هذه توقعات للاختبار وليست نتائج تشغيل مسجّلة. سجّل النتيجة الفعلية بعد التطبيق.</p><ol id="network-tests"></ol></details>
      <section class="network-commands" aria-label="شرح أوامر الأجهزة"><h3>Network &amp; Server Commands — الشرح والأوامر</h3><p class="sub" id="network-command-intro">دليل مرتب حسب الجهاز والوظيفة، بصياغة RouterOS وVPCS وLinux حسب نوع الجهاز. المطالبات مثل [admin@HQ-SW1] &gt; للقراءة فقط ولا تُنسخ إلى الطرفية. إعدادات التطبيق النظيفة منفصلة أدناه.</p>
      <div class="network-command-toolbar"><label for="network-device-select">الجهاز / ملف الإعداد:</label><select id="network-device-select"></select></div>
      <details class="network-reference"><summary>Notes / Clock / Show / Save — المرجع العام وملاحظات مهمة</summary><ul id="network-command-notes"></ul><div id="network-command-reference"></div></details>
      <div id="network-device-guides"></div>
      <details id="network-raw-settings"><summary>إعدادات قابلة للنسخ — بدون الشرح أو مطالبة الطرفية</summary><p class="sub" id="network-raw-intro">ابدأ بالسويتشات والراوترات، ثم اطلب DHCP على VPCS. طبّق ملف الجهاز الصحيح فقط؛ ملفات vpn-peers تأتي بعد تبادل المفاتيح العامة. الأوامر الإضافية في المرجع العام ليست جزءًا من إعدادات التطبيق.</p>
      <div class="network-command-toolbar"><button type="button" class="btn btn-o" id="network-copy">نسخ الإعدادات النظيفة المعروضة</button><span role="status" aria-live="polite" id="network-copy-status"></span><a id="network-command-guide-download" class="link" download>تحميل دليل الأوامر المشروح</a></div>
      <pre tabindex="0" dir="ltr"><code id="network-command-code"></code></pre></details></section>
    </div>`;
  document.body.appendChild(dialog);
  const get = id => dialog.querySelector('#' + id);
  const select = get('network-device-select');
  const code = get('network-command-code');
  let current = null;
  let previousFocus = null;
  let copyVersion = 0;
  let openVersion = 0;
  const detailsCache = new Map();

  function renderSections(parent, sections, prompt) {
    parent.replaceChildren();
    sections.forEach(section => {
      const block = document.createElement('div');
      block.className = 'network-command-section';
      const heading = document.createElement('h4');
      const description = document.createElement('p');
      heading.textContent = section.title;
      description.textContent = section.description;
      block.append(heading, description);
      section.commands.forEach(item => {
        const command = document.createElement('pre');
        const explanation = document.createElement('p');
        command.dir = 'ltr';
        command.textContent = `${item.prompt ?? prompt} ${item.command}`;
        explanation.className = 'network-command-explanation';
        explanation.textContent = 'الوظيفة: ' + item.explanation;
        block.append(command, explanation);
      });
      parent.appendChild(block);
    });
  }

  function updateCommands() {
    copyVersion++;
    const config = current.configs.find(c => c.name === select.value);
    code.textContent = config ? config.commands : current.configs.map(c => `===== ${c.name} =====\n${c.commands}`).join('\n\n');
    get('network-copy-status').textContent = '';
    const container = get('network-device-guides');
    container.replaceChildren();
    (current.commandGuides || []).filter(guide => select.value === '__all__' || guide.name === select.value).forEach(guide => {
      const details = document.createElement('details');
      const summary = document.createElement('summary');
      const content = document.createElement('div');
      details.className = 'network-device-guide';
      details.open = select.value !== '__all__';
      const deviceLabel=document.createElement('span');deviceLabel.textContent='الجهاز';
      const deviceName=document.createElement('code');deviceName.textContent=' — '+guide.name;
      summary.append(deviceLabel,deviceName);
      renderSections(content, guide.sections, guide.prompt);
      details.append(summary, content);
      container.appendChild(details);
    });
    if (window.NetworkI18n) window.NetworkI18n.refresh();
  }
  select.addEventListener('change', updateCommands);
  dialog.querySelector('.network-close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => { if (event.target === dialog) {
    const box = dialog.getBoundingClientRect();
    if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) dialog.close();
  }});
  dialog.addEventListener('close', () => {
    document.body.classList.remove('network-dialog-open');
    copyVersion++;
    if (previousFocus && previousFocus.isConnected) previousFocus.focus({ preventScroll: true });
  });
  get('network-copy').addEventListener('click', async () => {
    const version = copyVersion;
    const content = code.textContent;
    try {
      if (!navigator.clipboard || !window.isSecureContext) throw new Error('clipboard unavailable');
      await navigator.clipboard.writeText(content);
      if (version === copyVersion) get('network-copy-status').textContent = 'تم نسخ الأوامر.';
    } catch (_) {
      if (version !== copyVersion) return;
      get('network-raw-settings').open = true;
      const selection = window.getSelection();
      const range = document.createRange();
      range.selectNodeContents(code);
      selection.removeAllRanges();
      selection.addRange(range);
      get('network-copy-status').textContent = 'تعذّر النسخ التلقائي. الأوامر محددة؛ انسخها يدويًا.';
    }
    if (window.NetworkI18n) window.NetworkI18n.refresh();
  });
  document.addEventListener('click', async event => {
    const link = event.target.closest('a[data-network-open]');
    if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button !== 0) return;
    let project = projects.find(p => p.id === link.dataset.networkOpen);
    if (!project) return;
    event.preventDefault();
    const version = ++openVersion;
    if (project.detailedDataPath) {
      const index = project;
      link.setAttribute('aria-busy', 'true');
      try {
        if (!detailsCache.has(index.id)) {
          const response = await fetch(index.detailedDataPath);
          if (!response.ok) throw new Error('Project source unavailable');
          const detail = await response.json();
          if (detail.id !== index.id || !Array.isArray(detail.configs) || !Array.isArray(detail.tests)) throw new Error('Invalid project source');
          detailsCache.set(index.id, detail);
        }
        project = detailsCache.get(index.id);
      } catch (_) {
        if (version === openVersion) window.location.assign(link.href);
        return;
      } finally {
        link.removeAttribute('aria-busy');
      }
      if (version !== openVersion) return;
    }
    current = project;
    previousFocus = link;
    const campus = project.labType === 'campus-ospf';
    const ptMigrated = project.labType === 'pt-gns3';
    const userLab = campus || ptMigrated;
    get('network-dialog-platform').textContent = userLab ? 'محاكاة GNS3 · RouterOS 7 / VPCS' : 'محاكاة شبكات · RouterOS 7 / Linux / VPCS';
    get('network-dialog-warning').textContent = 'هذه إعدادات بداية لمختبر معزول على أجهزة CHR نظيفة؛ لا تُطبّقها على شبكة فعلية. عرّف LabPassword بكلمة مرور تختارها قبل التطبيق. لا تضع كلمات المرور أو مفاتيح VPN الخاصة في الموقع. الإعدادات لا تُطبّق تلقائيًا عند فتح GNS3. سجل الاختبارات الأساسية لا يمثل اختبار قبول شاملًا أو اعتمادًا أمنيًا.';
    get('network-dialog-download').textContent = 'تحميل مشروع GNS3';
    get('network-business-summary').textContent = userLab ? 'التصميم والمراجع وحدود المختبر' : 'احتياج الشركة والصلاحيات والمراجع وحدود المحاكاة';
    get('network-policy-title').textContent = campus
      ? 'التوجيه بين الشبكات — كل VLANs مسموح لها العبور'
      : ptMigrated
        ? (project.hasAcl ? 'سياسة الحركة الموجّهة — Forward: السماح والمنع' : project.hasRouter ? 'التوجيه والاتصال بين الشبكات' : 'عزل الطبقة الثانية — Layer 2 VLANs')
        : 'سياسة الحركة الموجّهة — Forward: السماح والمنع';
    get('network-policy-note').textContent = campus
      ? 'الاتصال بين VLANs مسموح عند اكتمال المسارات؛ لا توجد قواعد forward تمنع الأقسام. حماية input تخص الراوتر نفسه فقط. فصل VLANs وحده ليس عزلًا أمنيًا بين الأقسام.'
      : ptMigrated
        ? (project.hasAcl
          ? 'الردود established/related تُقبل أولًا، ثم تُمنع حركة HR إلى IT مع السماح لبقية الأقسام ووصول IT الكامل.'
          : project.hasRouter
            ? 'الاتصال بين الشبكات أو الأقسام مسموح عند اكتمال التوجيه؛ حماية input تخص أجهزة الراوتر فقط.'
            : 'السويتش يعمل في الطبقة الثانية فقط (ip-forward=no)؛ الأجهزة داخل كل VLAN تتواصل، بينما VLANs المختلفة معزولة.')
        : 'الردود established/related تُقبل أولًا. ترتيب القواعد التنفيذي في ملفات الأجهزة؛ قواعد input وDHCP/DNS إلى الراوتر منفصلة. VLAN وحدها لا تمنع اتصال الأجهزة داخلها.';
    get('network-address-caption').textContent = (campus || (ptMigrated && !project.hasDhcp)) ? 'العناوين الثابتة والواجهات — بوابات الحواسيب في دليل التنفيذ' : 'العناوين والواجهات — عناوين DHCP تُقرأ بعد التشغيل';
    get('network-command-intro').textContent = userLab
      ? 'شرح إعدادات RouterOS 7 وVPCS الفعلية لهذا المشروع داخل GNS3. المطالبات للقراءة فقط؛ انسخ إعدادات الجهاز النظيفة من ملفه RSC أو VPC. لا تستخدم أوامر Cisco داخل CHR.'
      : 'دليل مرتب حسب الجهاز والوظيفة، بصياغة RouterOS وVPCS وLinux حسب نوع الجهاز. المطالبات مثل [admin@HQ-SW1] > للقراءة فقط ولا تُنسخ إلى الطرفية. إعدادات التطبيق النظيفة منفصلة أدناه.';
    get('network-raw-intro').textContent = campus
      ? 'ابدأ بالسويتشين والراوترين وعرّف LabPassword، ثم طبّق ملف كل جهاز مرة واحدة على جهاز نظيف. الحواسيب بعناوين ثابتة ولا يوجد DHCP. لا تعِد تطبيق الملفات على النسخة الخاصة المعدة والمختبرة.'
      : ptMigrated
        ? (project.hasDhcp
          ? 'ابدأ بأجهزة CHR وعرّف LabPassword، ثم طبّق ملف كل جهاز مرة واحدة على جهاز نظيف، ثم شغّل VPCS لطلب DHCP أو نفّذ ip dhcp وsave.'
          : 'ابدأ بأجهزة CHR وعرّف LabPassword، ثم طبّق ملف كل جهاز مرة واحدة على جهاز نظيف. الحواسيب بعناوين ثابتة ولا يوجد DHCP.')
        : 'ابدأ بالسويتشات والراوترات، ثم اطلب DHCP على VPCS. طبّق ملف الجهاز الصحيح فقط؛ ملفات vpn-peers تأتي بعد تبادل المفاتيح العامة. الأوامر الإضافية في المرجع العام ليست جزءًا من إعدادات التطبيق.';
    // Visible CV rank is separate from the original source/workspace number.
    const displayNumber = Number(link.closest('.network-card')?.dataset.networkDisplayNumber) || project.number;
    const rank = document.createElement('span');
    rank.dataset.noTranslate = ''; rank.dir = 'ltr'; rank.textContent = `${displayNumber} — `;
    const projectTitle = document.createElement('span'); projectTitle.textContent = project.title;
    get('network-dialog-title').replaceChildren(rank, projectTitle);
    get('network-dialog-verification').textContent = project.verification && project.verification.passed
      ? `حالة التحقق: نجحت ${project.verification.checks.length} اختبارات أساسية مسجلة على GNS3 2.2.61 وRouterOS 7.20.4. راجع verification.json داخل الحزمة للتفاصيل والقيود؛ ليست جميع اختبارات القبول أدناه مثبتة.`
      : project.verification && project.verification.basicChecksPassed
        ? `حالة التحقق: نجح ${project.verification.checks.length} فحصًا وظيفيًا أساسيًا على المحاكاة الحالية. القبول الشامل غير مكتمل؛ لا يثبت ذلك الأداء الإنتاجي أو استرجاع النسخ أو جميع حالات المنع. التفاصيل في verification.json.`
        : 'حالة التحقق: المصدر جاهز؛ اختبارات التشغيل لم تُثبت لهذا المشروع بعد، والقبول الشامل غير مكتمل.';
    get('network-dialog-description').textContent = project.description;
    get('network-dialog-delta').textContent = 'الإضافة عن المرحلة السابقة: ' + project.delta;
    get('network-dialog-download').href = project.downloadPath || `assets/network-projects/${project.id}.zip`;
    const business = get('network-business-details');
    business.hidden = !project.enterprise;
    business.open = !!project.enterprise;
    const inventory=get('network-business-departments');inventory.replaceChildren();
    (project.departments || []).forEach(department=>{
      const item=document.createElement('li');
      const name=document.createElement('span');name.textContent=department.ar;
      const technical=document.createElement('code');technical.dir='ltr';technical.textContent=` ${department.site} / VLANs ${(department.vlans || [department.vlan]).join(', ')} / ${department.devices.join(', ')}`;
      item.append(name,technical);inventory.append(item);
    });
    const work=get('network-business-work');work.replaceChildren();
    (project.workOrders || []).forEach(order=>{const item=document.createElement('li');item.textContent=order;work.append(item)});
    get('network-business-incident').textContent = project.incident ? 'عطل عملي للتشخيص: ' + project.incident : '';
    get('network-business-limits').textContent = project.limits || '';
    const sources = get('network-business-sources');
    sources.replaceChildren();
    (project.sources || []).forEach(source => {
      const item = document.createElement('li');
      const link = document.createElement('a');
      link.href = source.url; link.target = '_blank'; link.rel = 'noopener';
      link.textContent = source.title; link.className = 'link';
      const description = document.createElement('p');
      description.textContent = `${source.kind} — ${source.decision}`;
      item.append(link, description); sources.append(item);
    });
    const policy = get('network-business-policy');
    policy.replaceChildren();
    (project.policies || []).forEach(rule => {
      const row = document.createElement('tr');
      [rule.site, rule.source, rule.destination, `${rule.protocol} / ${rule.ports}`, `${rule.ingress || 'any'} → ${rule.egress || 'any'}`, rule.decision === 'DENY' ? 'منع' : 'سماح', rule.reason].forEach((value, index) => {
        const cell = document.createElement('td'); cell.textContent = value;
        if (index < 5) cell.dir = 'ltr';
        row.append(cell);
      });
      policy.append(row);
    });
    const guideLink = get('network-dialog-guide');
    guideLink.href = `network-guide.html?project=${project.id}&view=implementation&lang=${document.documentElement.lang}`;
    guideLink.dataset.networkDocument='implementation';guideLink.dataset.project=project.id;
    const commandsLink=get('network-command-guide-download');
    commandsLink.href=`network-guide.html?project=${project.id}&view=commands&lang=${document.documentElement.lang}`;
    commandsLink.removeAttribute('download');commandsLink.target='_blank';commandsLink.rel='noopener';
    commandsLink.dataset.networkDocument='commands';commandsLink.dataset.project=project.id;
    get('network-raw-settings').open = false;
    const notes = get('network-command-notes');
    notes.replaceChildren();
    (project.commandNotes || []).forEach(note => {
      const item = document.createElement('li');
      item.textContent = note;
      notes.appendChild(item);
    });
    renderSections(get('network-command-reference'), project.commandReference || [], '[admin@DEVICE] >');
    select.replaceChildren(new Option('جميع الأجهزة — للقراءة، لا تلصقها في جهاز واحد', '__all__'));
    project.configs.forEach(config => select.add(new Option(config.name, config.name)));
    if (project.enterprise && project.configs.length) select.value = project.configs.some(config => config.name === 'HQ-FW') ? 'HQ-FW' : project.configs[0].name;
    const addresses = get('network-addresses');
    addresses.replaceChildren();
    project.addresses.forEach(address => {
      const row = document.createElement('tr');
      [address.device, address.interface, address.address, address.vlan ?? '—'].forEach(value => {
        const cell = document.createElement('td');
        cell.textContent = String(value);
        cell.dir = 'ltr';
        row.appendChild(cell);
      });
      addresses.appendChild(row);
    });
    get('network-wiring').textContent = project.wiring.join('\n');
    const tests = get('network-tests');
    tests.replaceChildren();
    project.tests.forEach(test => {
      const item = document.createElement('li');
      const title = document.createElement('strong');
      const commands = document.createElement('pre');
      const expected = document.createElement('p');
      title.textContent = test.task;
      commands.dir = 'ltr';
      commands.textContent = test.command;
      expected.textContent = 'المتوقع: ' + test.expected;
      item.append(title, commands, expected);
      tests.appendChild(item);
    });
    updateCommands();
    dialog.lang=document.documentElement.lang;
    dialog.dir=document.documentElement.dir;
    if (window.NetworkI18n) await window.NetworkI18n.refresh();
    if (version!==openVersion) return;
    dialog.showModal();
    dialog.scrollTop = 0;
    document.body.classList.add('network-dialog-open');
    dialog.querySelector('.network-close').focus();
    if (window.NetworkI18n) window.NetworkI18n.refresh();
  });
})();
