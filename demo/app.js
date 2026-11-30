"use strict";

/* Read-only, source-backed judge journey. No external APIs, artificial data,
   credential input, code execution, or source-authenticity inference. */
(() => {
  const byId = id => document.getElementById(id);
  const state = {data: null, event: 0, product: 0, claim: "origin_estimate_revision", lang: "en"};
  const copy = {
    en: {
      nav_evidence:"Evidence",nav_method:"Method",hero_eyebrow:"SCIENTIFIC CHANGE · EXPLAINED WITH EVIDENCE",
      hero_title:"Truth needs <em>a trail.</em>",hero_description:"Earthquake reports evolve. RIVRAQ shows what the source actually revised — and where the evidence stops.",
      start:"Investigate a real case ↗",how:"How verification works",hero_disclosure:"Real archived USGS product bytes. Not live alerts. Not USGS-endorsed.",
      fact_responses:"Archived source responses",fact_versions:"Nested product versions",fact_chains:"Revised product chains",
      facts_note:"These are different units. No claim of independent sampling or statistical accuracy.",
      path_eyebrow:"A THREE-STEP INVESTIGATION",path_title:"From an update to a defensible conclusion.",
      path_description:"Choose a preserved event, inspect two actual versions of one source product, then inspect the evidence contract for any claim.",
      step_1_kicker:"CHOOSE",step_1_title:"A real source event",event_label:"Archived USGS event",product_label:"Product history",
      source_limit:"One ComCat response can contain earlier product objects. It cannot recreate full historical event pages.",
      step_2_kicker:"COMPARE",step_2_title:"What changed — exactly?",earlier:"EARLIER PRODUCT VERSION",selected:"SELECTED PRODUCT VERSION",diff_title:"Source-reported differences",
      step_3_kicker:"VERIFY",step_3_title:"What can we conclude?",claim_label:"Choose a claim to inspect",required_next:"Still needed",
      claim_warning:"A valid local signature never establishes publisher authenticity, hazard prediction, or scientific significance.",
      replay_kicker:"THE EVIDENCE AFTER AN UPDATE",replay_title:"Does the next record still agree?",
      replay_description:"Compare reported origin values with the first version INCLUDED in this response. The labels describe recorded values, not physical earthquake movement.",
      replay_disclosure:"Changed reported coordinates are not physical movement or statistical significance. The saved HTTP body is not publisher-signed, and the first included version need not be the first ever issued.",
      criticality_kicker:"SOURCE EVIDENCE / CONTROLLED STRESS TEST",criticality_title:"Which conclusions depend on the evidence?",
      criticality_intro:"Remove one piece of evidence in a temporary hypothetical copy; re-run the exact scientific rules. Original USGS bytes remain untouched.",
      criticality_flag:"SIMULATED · NOT AN OBSERVATION",criticality_caveat:"Limited missing-evidence sensitivity, not causal attribution, statistical certainty or independent validation. No synthetic response is saved or signed.",
      source_eyebrow:"EXACT SOURCE TRAIL",source_title:"Don’t trust the card. Inspect the bytes.",
      source_text:"The original archived ComCat response is retained unmodified. Its SHA-256 is an integrity fingerprint, not a signed USGS attestation.",
      hash_label:"ORIGINAL RESPONSE SHA-256",download:"Download exact source bytes",official:"Official USGS query ↗",
      method_kicker:"WHY THIS IS DIFFERENT",method_title:"Evidence first. Certainty last.",
      m1_title:"Same product, not just the same earthquake.",m1_text:"We only compare adjacent versions sharing a contributor, product type and code.",
      m2_title:"Missing evidence stays missing.",m2_text:"A new value is not automatically a changed measurement; a changed estimate is not statistically significant relocation.",
      m3_title:"Proof can travel separately.",m3_text:"The full local RIVRAQ app creates signed, replayable Evidence Passports. This public preview is read-only and intentionally contains no signing key.",
      footer_scope:"Independent student research prototype. Not an early warning service or an official USGS product."
    },
    ar: {
      nav_evidence:"الأدلة",nav_method:"المنهج",hero_eyebrow:"تغيّر علمي · تفسير قائم على الدليل",
      hero_title:"الحقيقة محتاجة <em>أثر واضح.</em>",hero_description:"تقارير الزلازل بتتحدث مع وصول معلومات جديدة. RIVRAQ بيوضح إيه اللي عدّله المصدر بالفعل، وفين تقف حدود الاستنتاج.",
      start:"افحص حالة حقيقية ↗",how:"إزاي بنتحقق؟",hero_disclosure:"استجابات USGS حقيقية ومحفوظة؛ ليست تنبيهات مباشرة ولا منصة معتمدة من USGS.",
      fact_responses:"استجابات مصدر محفوظة",fact_versions:"إصدار منتج داخل الاستجابات",fact_chains:"سلسلة منتجات محدثة",
      facts_note:"دي وحدات قياس مختلفة؛ مش عينات مستقلة ولا إثبات لدقة إحصائية عامة.",
      path_eyebrow:"تحقيق واضح في ٣ خطوات",path_title:"من تحديث البيانات لاستنتاج يستند لدليل.",
      path_description:"اختار حدثًا محفوظًا، وقارن نسختين حقيقيتين من منتج واحد، وبعدها افحص شروط أي استنتاج.",
      step_1_kicker:"اختر",step_1_title:"حدثًا من مصدر حقيقي",event_label:"حدث USGS محفوظ",product_label:"سجل المنتج",
      source_limit:"استجابة ComCat واحدة ممكن تضم إصدارات منتجات أقدم، لكنها لا تعيد بناء صفحات الحدث التاريخية بالكامل.",
      step_2_kicker:"قارن",step_2_title:"إيه اللي اتغير بالضبط؟",earlier:"إصدار أقدم من المنتج",selected:"إصدار المنتج المختار",diff_title:"الفروق المذكورة في المصدر",
      step_3_kicker:"تحقق",step_3_title:"إيه اللي نقدر نستنتجه؟",claim_label:"اختار استنتاجًا للفحص",required_next:"الدليل الناقص",
      claim_warning:"التوقيع المحلي لا يثبت توقيع الناشر أو توقع الخطر أو الدلالة العلمية الإحصائية.",
      replay_kicker:"الدليل بعد تحديث السجل",replay_title:"هل الإصدار الجديد ما زال يوافق القديم؟",
      replay_description:"بنقارن قيم أصل الزلزال مع أول إصدار مُدرج في نفس الاستجابة؛ النتيجة تصف السجل، مش الحركة الفعلية للزلزال.",
      replay_disclosure:"تغيّر الإحداثيات المُبلّغ عنها مش حركة فيزيائية أو دلالة إحصائية. الملف مش موقّع من USGS، وأول نسخة مدرجة مش بالضرورة أقدم نسخة تاريخيًا.",
      criticality_kicker:"دليل المصدر / اختبار حساسية افتراضي",criticality_title:"أي استنتاج يتوقف على أي دليل؟",
      criticality_intro:"بنحذف دليل واحد في نسخة افتراضية مؤقتة وبنعيد تشغيل القواعد العلمية نفسها. ملف USGS الأصلي مبيتغيرش.",
      criticality_flag:"محاكاة فقط · ليست ملاحظة",criticality_caveat:"اختبار محدود لحساسية الأدلة الناقصة؛ مش تفسير سببي أو يقين إحصائي أو مراجعة علمية مستقلة. لا يتم حفظ أو توقيع نسخ افتراضية.",
      source_eyebrow:"مسار المصدر الأصلي",source_title:"متكتفيش بالكارت. افحص الملف نفسه.",
      source_text:"بنحتفظ باستجابة ComCat الأصلية كما هي. بصمة SHA-256 بتثبت سلامة بايتات النسخة المحفوظة، مش إن USGS وقّعت عليها.",
      hash_label:"بصمة SHA-256 للاستجابة الأصلية",download:"حمّل الملف الأصلي كما هو",official:"افتح استعلام USGS الرسمي ↗",
      method_kicker:"الفرق في المنهج",method_title:"الدليل أولًا. واليقين بحدوده.",
      m1_title:"نفس المنتج، مش مجرد نفس الزلزال.",m1_text:"بنقارن إصدارات متتالية من نفس الجهة ونوع المنتج ورمزه.",
      m2_title:"الدليل الناقص يفضل ناقصًا.",m2_text:"ظهور قيمة جديدة مش دليل تلقائي إن القياس القديم اتغير، وتغير تقدير الموقع مش دلالة إحصائية مؤكدة.",
      m3_title:"الدليل قابل للنقل وإعادة الفحص.",m3_text:"تطبيق RIVRAQ المحلي بيصدر Evidence Passports قابلة للتحقق. العرض العام ده للقراءة فقط، ومش بيحتوي على مفتاح توقيع.",
      footer_scope:"نموذج بحثي طلابي مستقل؛ مش خدمة إنذار مبكر ولا منتج رسمي تابع لـUSGS."
    }
  };
  const arabicClaims = {
    raw_body_integrity:["سلامة نسخة المصدر المحفوظة", "يمكن حساب بصمة الملف الأصلي والتحقق من تطابق بايتاته؛ لكن ده مش دليل توقيع صادر من USGS.", "محتوى المصدر الأصلي وبصمته"],
    same_product_revision:["نسختان من نفس المنتج", "بنحدد المنتج من الجهة والنوع والرمز، وبنراجع نسخة أقدم موجودة بالفعل في نفس الاستجابة.", "نسخة أقدم لنفس هوية المنتج"],
    tracked_property_revision:["تغيّر خصائص المنتج المتتبعة", "النظام بيراجع الحقول المحددة فقط؛ مش كل الملفات والمعلومات العلمية المرتبطة بالمنتج.", "نسختان وحقول مصدر قابلة للفحص"],
    origin_estimate_revision:["تغيّر تقدير مُبلّغ عنه في منتج origin", "التقديرات قد تشمل مقدار الزلزال أو العمق أو الإحداثيات أو الوقت. اختلاف القيم القابلة للمقارنة في المصدر لا يثبت حركة فعلية أو دلالة إحصائية. وظهور قيمة كانت ناقصة مش فرق قياس مؤهل.", "قيمتان متاحتان وقابلتان للمقارنة من منتج origin غير محذوف"],
    reconstructed_whole_event_history:["إعادة بناء سجل الحدث الكامل", "الإصدارات القديمة للمنتجات ليست نسخًا محفوظة من صفحة الحدث بالكامل في الماضي.", "استجابة كاملة مستقلة من وقت سابق"],
    statistically_significant_relocation:["دلالة إحصائية لتغير تقدير الموقع", "الفرق بين إحداثيين وحده لا يكفي لاختبار الدلالة؛ لا تتوفر هنا معلومات التغاير المشترك والاختبار المعتمد.", "نموذج عدم يقين مشترك واختبار معلن مسبقًا"],
    upstream_publisher_authentication:["إثبات توقيع صادر من الناشر", "بصمة SHA-256 وتوقيع RIVRAQ المحلي لا يثبتان إن USGS أصدرت توقيعًا على نفس الملف.", "إثبات موقّع من الناشر ويمكن التحقق منه بمفتاح موثوق مستقل"],
    linked_product_contents_analysed:["تحليل الملفات المرتبطة", "الروابط المذكورة في GeoJSON ليست دليلًا على تنزيل وتحليل ملفات ShakeMap أو XML أو غيرها.", "بايتات الملفات المرتبطة وتحليل موثق لها"]
  };
  const arabicVerdicts = {SUPPORTED:"مدعوم ضمن النطاق",NOT_OBSERVED:"لم يُرصد",INSUFFICIENT_EVIDENCE:"الدليل غير كافٍ",NOT_APPLICABLE:"لا ينطبق",WITHHELD:"استنتاج محجوب"};
  const $ = byId;
  const t = (en, ar) => state.lang === "ar" ? ar : en;
  const add = (tag, cls, value) => {const el = document.createElement(tag);if(cls)el.className=cls;if(value!==undefined)el.textContent=String(value);return el;};
  const event = () => state.data?.cases[state.event];
  const example = () => event()?.examples[state.product];
  const humanDate = stamp => {const d=new Date(stamp);return Number.isNaN(d.getTime())?stamp:d.toISOString().replace('T',' · ').replace(/\.\d{3}Z$/,' UTC').replace(/Z$/,' UTC');};

  function renderStatic(){
    const dictionary=copy[state.lang];
    document.documentElement.lang=state.lang;
    document.documentElement.dir=state.lang==='ar'?'rtl':'ltr';
    document.querySelectorAll('[data-i18n]').forEach(node=>{
      const key=node.dataset.i18n;
      if(!(key in dictionary))return;
      if(key==='hero_title'){
        const [first,emphasis]=dictionary[key].split('<em>');
        node.replaceChildren(document.createTextNode(first),add('em','',emphasis.replace('</em>','')));
      }else node.textContent=dictionary[key];
    });
    $('language').textContent=state.lang==='ar'?'English':'العربية';
    $('language').setAttribute('aria-label',state.lang==='ar'?'Switch interface language to English':'حوّل الواجهة للعربية');
  }

  function setOptions(select, items, label, index){
    const fragment=document.createDocumentFragment();
    items.forEach((item,i)=>{
      const option=add('option','',label(item,i));option.value=String(i);fragment.append(option);
    });
    select.replaceChildren(fragment);
    select.value=String(index);
  }

  function renderSources(){
    const item=event(), product=example();
    if(!item||!product)return;
    $('source-hash').textContent=item.raw_sha256;
    $('selected-pointer').textContent=t('Selected original JSON pointer: ','مؤشر المنتج في الملف الأصلي: ')+product.source_pointer;
    $('download-source').href=item.raw_download;
    $('download-source').download=item.event_id+'-original-comcat.geojson';
    $('official-source').href=item.source_url;
  }

  function renderClaims(){
    const product=example();if(!product)return;
    const claims=product.claims;
    if(!claims.some(c=>c.id===state.claim))state.claim=claims[0]?.id||'';
    const options=$('claim-select');
    const fragment=document.createDocumentFragment();
    claims.forEach(item=>{
      const option=add('option','',state.lang==='ar'?(arabicClaims[item.id]?.[0]||item.title):item.title);
      option.value=item.id;fragment.append(option);
    });
    options.replaceChildren(fragment);options.value=state.claim;
    const claim=claims.find(item=>item.id===state.claim)||claims[0];if(!claim)return;
    const title=state.lang==='ar'?arabicClaims[claim.id]?.[0]||claim.title:claim.title;
    const explanation=state.lang==='ar'?arabicClaims[claim.id]?.[1]||claim.explanation:claim.explanation;
    const badge=$('claim-verdict');
    badge.className='claim-verdict'+(claim.verdict==='WITHHELD'?' is-withheld':claim.verdict==='INSUFFICIENT_EVIDENCE'?' is-insufficient':claim.verdict==='NOT_APPLICABLE'||claim.verdict==='NOT_OBSERVED'?' is-neutral':'');
    badge.textContent=state.lang==='ar'?arabicVerdicts[claim.verdict]:claim.verdict.replaceAll('_',' ');
    $('claim-title').textContent=title;
    $('claim-explanation').textContent=explanation;
    const missing=claim.missing_prerequisites||[];
    $('missing-proof').hidden=!missing.length;
    $('missing-text').textContent=state.lang==='ar'?(arabicClaims[claim.id]?.[2]||missing.join(' · ')):missing.join(' · ');
  }

  function renderDifferences(){
    const e=event(),p=example();if(!e||!p)return;
    $('prior-clock').textContent=humanDate(p.prior_update);
    $('latest-clock').textContent=humanDate(p.last_update);
    $('case-meta').replaceChildren(add('strong','',e.place),
      add('span','',`${e.event_id} · ${e.versions_in_source_body} ${t('versions within one original response','إصدارًا داخل استجابة واحدة')}`),
      add('span','',`${e.historical_chains} ${t('same-product chains with earlier versions','سلاسل منتجات لها نسخ سابقة')}`));
    const entries=p.transition.reported_property_changes||[];
    const measured=p.transition.reported_qualified_estimate_value_changes||[];
    const blocked=p.transition.reported_blocked_estimate_value_changes||[];
    const methods=p.transition.reported_measurement_method_changes||[];
    $('difference-count').textContent=`${entries.length} ${t('tracked differences','فرقًا متتبعًا')} · ${measured.length} ${t('qualified estimate changes','تغير تقدير مؤهل')}`;
    const root=$('differences');root.replaceChildren();
    const avail=p.transition.reported_field_availability_changes||[];
    const stateFor=(field,which)=>avail.find(item=>item.field===field)?.[which+'_state'];
    if(!entries.length)root.append(add('p','loading',t('No tracked scalar-property difference in these two versions. Untracked fields or linked files may still differ.','مفيش اختلاف ظاهر في الحقول العددية أو النصية المحددة. ممكن تتغير حقول أو ملفات تانية مش محللة هنا.')));
    entries.slice(0,13).forEach(item=>{
      const line=add('div','difference-row'),values=add('div','difference-compare');
      const beforeState=stateFor(item.field,'before');const afterState=stateFor(item.field,'after');
      const before=item.before===null?t(`Not supplied${beforeState?' ('+beforeState.toLowerCase()+')':''}`,`غير متاح${beforeState?' ('+beforeState+')':''}`):item.before;
      const after=item.after===null?t(`Not supplied${afterState?' ('+afterState.toLowerCase()+')':''}`,`غير متاح${afterState?' ('+afterState+')':''}`):item.after;
      values.append(add('span','',t('Before: ','قبل: ')+before),add('span','',t('After: ','بعد: ')+after));
      line.append(add('strong','',item.field),values);root.append(line);
    });
    if(entries.length>13)root.append(add('p','loading',t('Additional tracked fields exist; inspect the original source for the full record.','فيه حقول إضافية؛ راجع الملف الأصلي لو محتاج كل التفاصيل.')));
    const status=p.transition.status_transition;
    const caveat=p.product_type==='origin'?
      t('These are successive source-reported origin estimates, not movement of the physical earthquake or a statistical significance test.','دي تقديرات متتالية أبلغ عنها المصدر، مش حركة فعلية للزلزال ولا اختبار دلالة إحصائية.'):
      t('This product is not an origin estimate. Its revised values cannot automatically be called changes to the primary earthquake location.','المنتج ده مش تقدير مركز الزلزال؛ تغير بياناته مش دليل تلقائي على تغير الموقع الأساسي.');
    const methodNote=methods.length?t(` ${methods.length} source method field(s) changed.`,` اتغيرت ${methods.length} من حقول طرق القياس أو المعالجة.`):'';
    const blockedNote=blocked.length?t(` ${blocked.length} estimate change(s) failed scientific comparability; inspect the selected claim.`,` في ${blocked.length} فرقًا في التقديرات لم يستوفِ شروط المقارنة العلمية؛ افحص الاستنتاج.`):'';
    $('science-caution').textContent=status?.deleted_version_involved?
      t('This transition involves a deleted product version. No physical location movement or comparable estimate is established.','الانتقال ده بيشمل إصدارًا محذوفًا؛ مينفعش نستنتج منه اختلاف موقع مقاس أو حركة فعلية.'):
      caveat+(avail.length?t(` ${avail.length} availability state(s) also changed.`,` واتغيرت كمان حالة توفر ${avail.length} حقول.`):'')+methodNote+blockedNote;
  }

  function renderReplay(){
    const replay=example()?.assertion_replay;
    const grid=$('replay-grid');grid.replaceChildren();
    if(!replay){
      $('replay-scope').textContent=t('No verifiable source replay supplied for this case.',
        'مفيش سجل إصدارات قابل للفحص متاح للحالة دي.');return;
    }
    if(!replay.applicable){
      $('replay-scope').textContent=t('This product is not an origin estimate. Choose an origin product to compare reported source estimates.',
        'المنتج المختار مش تقديرًا لأصل الزلزال. اختار origin لعرض مقارنة القياسات المُبلّغ عنها.');return;
    }
    $('replay-scope').textContent=`${replay.versions.length} ${t('included origin versions · fixed first-listed baseline',
      'إصدارًا من أصل الزلزال · المقارنة بأول إصدار مُدرج')}`;
    const first=replay.versions[0],last=replay.versions.at(-1);
    const fields={magnitude:['Magnitude','المقدار'],depth:['Depth','العمق'],
      latitude:['Latitude','خط العرض'],longitude:['Longitude','خط الطول']};
    const statuses={
      BASELINE_OBSERVATION:['Only baseline available','لا توجد نسخة أحدث مدرجة'],
      AGREES_WITH_BASELINE:['Same reported value','نفس القيمة المُبلّغ عنها'],
      REPORTED_VALUE_DIFFERS:['Reported value changed','القيمة المُبلّغ عنها تغيّرت'],
      INCOMPARABLE_METHOD:['Method not comparable','طريقة القياس غير قابلة للمقارنة'],
      INSUFFICIENT_EVIDENCE:['Comparison withheld','الأدلة لا تكفي للمقارنة'],
      WITHDRAWN_PRODUCT:['Product withdrawn','إصدار المنتج مسحوب']
    };
    for(const [field,names] of Object.entries(fields)){
      const a=first.field_assertions.find(item=>item.field===field);
      const b=last.field_assertions.find(item=>item.field===field);
      if(!a||!b)continue;
      const row=add('article','replay-result');
      row.append(add('span','replay-field',state.lang==='ar'?names[1]:names[0]));
      const values=add('div','replay-values');
      values.append(add('strong','',String(a.current_reported??'—')),
        add('span','replay-direction','→'),add('strong','',String(b.current_reported??'—')));
      const status=add('span',`replay-status replay-${b.status.toLowerCase()}`,
        state.lang==='ar'?statuses[b.status]?.[1]||b.status:statuses[b.status]?.[0]||b.status);
      row.append(values,status);grid.append(row);
    }
  }

  function renderCriticality(){
    const result=example()?.criticality;
    const grid=$('demo-criticality-grid');grid.replaceChildren();
    if(!result){grid.append(add('p','',t('No sensitivity data available.','مفيش بيانات حساسية متاحة.')));return;}
    const summary=add('article','demo-criticality-card demo-criticality-summary');
    summary.append(add('span','',t('Hypothetical deletion checks','اختبارات حذف افتراضية')),
      add('strong','',String(result.scenarios_tested)),add('p','',
        t(`${result.supported_claims_sensitive.length} supported claim type(s) lost support in at least one test`,
          `${result.supported_claims_sensitive.length} نوع استنتاج مدعوم فقد الدعم في اختبار واحد على الأقل`)));
    grid.append(summary);
    for(const scenario of result.scenarios.slice(0,3)){
      const card=add('article','demo-criticality-card');
      const named=scenario.kind==='REMOVE_PRIOR_PRODUCT'?t('Remove previous product','احذف الإصدار السابق'):
        t('Remove ','احذف ')+(scenario.removed_field||'')+
        (scenario.kind==='REMOVE_PRIOR_FIELD'?t(' from prior version',' من الإصدار السابق'):
          t(' from selected version',' من الإصدار المختار'));
      const n=scenario.supported_claims_lost.length;
      card.append(add('span','',t('SIMULATED REMOVAL','حذف افتراضي')),
        add('h3','',named),add('strong',`demo-criticality-value ${n?'has-loss':''}`,
          n?t(`${n} claim(s) lost support`,`${n} استنتاج فقد الدعم`):
          t('No loss in tested claims','لم يفقد استنتاج دعمه')));
      const first=scenario.supported_claims_lost[0];
      card.append(add('p','',first?
        t(`Example: ${first.replaceAll('_',' ')}.`,
          `مثال: ${arabicClaims[first]?.[0]||first}.`):
        t('One deletion did not overturn the selected claims.','الحذف ده وحده لم يغيّر دعم الاستنتاجات المختارة.')));
      grid.append(card);
    }
    if(result.scenarios.length>3)grid.append(add('p','demo-criticality-more',t(
      `Showing 3 of ${result.scenarios.length} synthetic cases. Inspect the complete set in the local app.`,
      `معروض ٣ من ${result.scenarios.length} اختبارات افتراضية. باقي الاختبارات في التطبيق المحلي.`)));
  }

  function render(){
    renderStatic();
    if(!state.data)return;
    const e=event();if(!e)return;
    setOptions($('event-select'),state.data.cases,item=>`${item.event_id} · ${item.place}`,state.event);
    setOptions($('product-select'),e.examples,item=>`${item.product_type} · ${item.versions_count} ${t('versions','إصدارات')}`,state.product);
    renderDifferences();renderClaims();renderSources();renderReplay();renderCriticality();
    $('fact-responses').textContent=String(state.data.cases.length);
    $('fact-versions').textContent=String(state.data.cases.reduce((n,item)=>n+item.versions_in_source_body,0));
    $('fact-chains').textContent=String(state.data.cases.reduce((n,item)=>n+item.historical_chains,0));
  }

  $('event-select').addEventListener('change',ev=>{state.event=Number(ev.target.value);state.product=0;render();});
  $('product-select').addEventListener('change',ev=>{state.product=Number(ev.target.value);render();});
  $('claim-select').addEventListener('change',ev=>{state.claim=ev.target.value;renderClaims();});
  $('language').addEventListener('click',()=>{state.lang=state.lang==='en'?'ar':'en';render();});
  async function start(){
    try{
      const response=await fetch('data.json',{cache:'no-store'});
      if(!response.ok)throw Error('HTTP '+response.status);
      const data=await response.json();
      if(data.schema!=='rivraq-static-judge-demo-v2'||!Array.isArray(data.cases)||data.cases.length!==3)
        throw Error('Unexpected research data contract');
      state.data=data;render();
    }catch(error){
      $('differences').replaceChildren(add('p','science-caution',
        'The archived evidence is unavailable. Open this folder through a local HTTP server (python -m http.server) or a hosted static web page. No substitute data was generated.'));
    }
  }
  renderStatic();start();
})();
