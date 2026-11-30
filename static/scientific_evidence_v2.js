"use strict";

/* Stage 2: a source-to-claim dependency inspector, never a causal network.
   All user-visible source values are inserted as text, not interpreted HTML. */
(() => {
  const $ = id => document.getElementById(id);
  if (!$('impact-graph') || !$('corpus-v2-content')) return;
  let passport = null;
  let chosenClaim = '';
  let corpus = null;
  let evaluation = null;
  let corpusLoadPromise = null;
  const ar = () => document.documentElement.lang === 'ar';
  const tr = (english, arabic) => ar() ? arabic : english;
  const node = (tag, className, value) => {
    const item=document.createElement(tag);
    if(className)item.className=className;
    if(value!==undefined)item.textContent=String(value);
    return item;
  };
  const titleAr = {
    raw_body_integrity:'سلامة بايتات المصدر الأصلي',
    same_product_revision:'وجود نسختين من نفس المنتج',
    tracked_property_revision:'تغيّر في خصائص المنتج المتتبَّعة',
    origin_estimate_revision:'تغيّر في تقديرات منتج origin',
    reconstructed_whole_event_history:'إعادة بناء سجل كامل سابق للحدث',
    statistically_significant_relocation:'دلالة إحصائية لاختلاف تقدير الموقع',
    upstream_publisher_authentication:'توثيق رقمي صادر من الناشر نفسه',
    linked_product_contents_analysed:'فحص محتويات الملفات المرتبطة'
  };
  const gapAr = {
    raw_body_integrity:['احتفظ بالاستجابة الأصلية كاملة واحسب بصمتها SHA-256.', 'تطابق البصمة يثبت سلامة البايتات المحفوظة، وليس هوية الناشر.'],
    same_product_revision:['اطلب إصدارات ComCat القديمة للمنتج نفسه باستخدام includesuperseded=true.', 'لا يجوز اعتبار نوع منتج آخر نسخة سابقة، ولا اختراع نسخة غير موجودة.'],
    tracked_property_revision:['قارن نسختين من نفس الجهة والنوع والرمز، وافحص الحقول المتتبَّعة.', 'إذا توفرت النسختان وتطابقت القيم المتتبَّعة، فالنتيجة «لم يُرصد تغيّر».'],
    origin_estimate_revision:['اختر منتج origin ونسختين محفوظتين من هويته نفسها.', 'تعديل ShakeMap أو Moment Tensor لا يثبت تعديلًا في تقدير origin.'],
    reconstructed_whole_event_history:['وفّر استجابة GeoJSON كاملة ومؤرشفة سابقًا لنفس الحدث.', 'إصدارات المنتجات السابقة لا تكافئ حالة الحدث الكاملة في تاريخ سابق.'],
    statistically_significant_relocation:['وفّر نموذج عدم يقين/تغاير مكانيًا معتمدًا واختبارًا محددًا مسبقًا.', 'المسافة بين إحداثيين مُبلَّغ عنهما لا تكفي لإثبات الدلالة الإحصائية.'],
    upstream_publisher_authentication:['احصل على إثبات رقمي من الناشر، وتحقق منه بمفتاح موثوق مستقل.', 'التنزيل عبر HTTPS والتوقيع المحلي والبصمة لا تعني أن USGS وقّعت الملف.'],
    linked_product_contents_analysed:['احفظ بايتات الملفات المرتبطة وتحقق من بصماتها قبل تحليلها.', 'ذكر روابط ShakeMap أو XML داخل GeoJSON لا يعني تحليل ملفاتها.']
  };
  const evidenceAr = {
    raw:'الاستجابة الأصلية المحفوظة', prior:'نسخة سابقة من نفس المنتج',
    properties:'فروق الخصائص المتتبَّعة',origin:'المنتج المختار من نوع origin',
    origin_fields:'اختلاف حقول تقديرات origin',prior_event:'استجابة كاملة أقدم للحدث',
    covariance:'نموذج تغاير واختبار معتمد',attestation:'إثبات موقّع من الناشر',
    linked_files:'محتويات ملفات مرتبطة محفوظة'
  };
  const verdictAr = {SUPPORTED:'مُثبت ضمن النطاق',INSUFFICIENT_EVIDENCE:'الدليل غير كافٍ',
    NOT_OBSERVED:'لم يُرصد',NOT_APPLICABLE:'لا ينطبق',WITHHELD:'لا يمكن إثباته'};
  function renderGraph(){
    const root=$('impact-graph');root.replaceChildren();
    if(!passport){root.append(node('p','','Choose a preserved product in History first.'));return;}
    const graph=passport.evidence_impact_graph;
    if(!graph){root.append(node('p','','This passport predates the V2 dependency graph.'));return;}
    const claim=passport.claims.find(x=>x.id===chosenClaim)||passport.claims[0];
    if(!claim)return;
    chosenClaim=claim.id;
    const edges=graph.edges.filter(edge=>edge.to==='claim:'+chosenClaim);
    const nodes=new Map(graph.nodes.map(item=>[item.id,item]));
    const main=node('div','impact-flow');
    const sources=node('div','impact-sources');
    sources.append(node('strong','impact-group-label',tr('Required or scope evidence','الأدلة والشروط المرتبطة')));
    edges.forEach(edge=>{
      const dependency=nodes.get(edge.from);if(!dependency)return;
      const item=node('div',`impact-source ${dependency.available?'is-present':'is-missing'}`);
      item.append(node('span','impact-source-status',dependency.available?'✓':'!'),
        node('span','',ar()?(evidenceAr[dependency.id]||dependency.label):dependency.label));
      sources.append(item);
    });
    const connector=node('div','impact-connector','→');
    connector.setAttribute('aria-hidden','true');
    const result=node('div',`impact-result impact-result-${claim.verdict.toLowerCase()}`);
    result.append(node('span','impact-group-label',tr('Selected claim','الاستنتاج المختار')),
      node('strong','',ar()?(titleAr[claim.id]||claim.title):claim.title),
      node('span','impact-result-verdict',ar()?(verdictAr[claim.verdict]||claim.verdict):claim.verdict.replaceAll('_',' ')));
    main.append(sources,connector,result);root.append(main);
    const guidance=node('div','impact-next');
    const missing=claim.evidence_gap?.is_unverified_or_missing;
    guidance.append(node('strong','',missing?tr('What would change this result?','إيه الدليل اللي محتاجينه؟'):
      tr('How to interpret this result','إزاي نفسر النتيجة دي؟')),
      node('p','',ar()?gapAr[claim.id][missing?0:1]:(missing?claim.evidence_gap.next_action:claim.evidence_gap.why_it_matters)));
    if(missing)guidance.append(node('small','',ar()?gapAr[claim.id][1]:claim.evidence_gap.why_it_matters));
    root.append(guidance);
    if(passport.observed_product_lineage_graph){
      const observed=passport.observed_product_lineage_graph;
      root.append(node('p','impact-footnote',tr(
        `V3 source lineage: ${observed.nodes.length} exact product-version references, ${observed.edges.length} same-product supersession edge(s). This is NOT a downstream-product effect or a causal graph.`,
        `سجل المنتج V3: ${observed.nodes.length} إشارات لإصدارات حقيقية و${observed.edges.length} روابط تعاقب من نفس المنتج. دي مش علاقة سببية ولا تأثيرًا مثبتًا على منتجات تانية.`)));
    }
  }
  function renderCapture(){
    const root=$('capture-v2-fields');root.replaceChildren();
    if(!passport)return;
    const meta=passport.capture_metadata;
    if(!meta){root.append(node('p','',tr('Legacy passport: no V2 metadata contract.','جواز قديم: بيانات الالتقاط V2 غير متاحة.')));return;}
    const fields=[
      [tr('Original bytes','حجم الملف الأصلي'),`${Number(meta.source_response_bytes).toLocaleString()} bytes`],
      ['SHA-256',meta.source_response_sha256],
      [tr('Local capture clock','وقت الحفظ المحلي'),meta.local_capture_clock],
      [tr('Clock basis','أساس التوقيت'),ar()?(meta.acquisition_class==='official-api'?'ساعة التنزيل المحلي':'وقت كتابة الملف المحفوظ؛ ليس توقيتًا معتمدًا من الناشر'):meta.local_capture_clock_basis],
      [tr('HTTP headers','ترويسات HTTP'),meta.headers_preserved_at_acquisition?
        Object.keys(meta.http_response_headers_recorded).join(' · '):tr('Not preserved in this capture','لم تُحفظ لهذه الاستجابة')],
      [tr('HTTP status','حالة HTTP'),meta.http_status_recorded===null?
        tr('Not recorded','غير مسجلة'):String(meta.http_status_recorded)],
      [tr('HTTP method','طريقة طلب HTTP'),meta.retrieval_method_recorded||tr('Not recorded','غير مسجلة')],
      [tr('Publisher signature','توقيع الناشر'),tr('Not verified','لم يتم التحقق منه')]
    ];
    if(passport.scientific_contract_v3){
      const observations=passport.observations||{};
      if(!passport.scientific_contract_v4){
        fields.push(
          [tr('V3 present scalar property changes','تغيّر خصائص مصدر متاحة V3'),
            String(observations.reported_measured_value_changes?.length||0)],
          [tr('Legacy V3 origin gate','حدّ استنتاج تقدير المركز القديم V3'),
            passport.scientific_contract_v3.origin_estimate_value_changed?
              tr('Present reported scalar difference; NOT method-qualified','فرق خصائص مصدر متاحة؛ لم تُفحص طرق القياس'):
              tr('No two present changed reported values','لا يوجد فرق بين قيمتين متاحتين')]
        );
      }
      fields.push([tr('Availability-state changes','تغيّرات حالة توفر القيم'),
        String(observations.reported_field_availability_changes?.length||0)]);
    }
    if(passport.scientific_contract_v4){
      const contract=passport.scientific_contract_v4;
      fields.push(
        [tr('V4 qualified scientific estimate changes','فروق التقدير العلمي المؤهلة V4'),
          String(passport.observations?.reported_qualified_estimate_value_changes?.length||0)],
        [tr('V4 blocked or incompatible estimate differences','فروق قياس تم حجب مقارنتها V4'),
          String(passport.observations?.reported_blocked_estimate_value_changes?.length||0)],
        [tr('Reported magnitude-method relation','توافق طريقة قياس المقدار المبلغ عنها'),
          contract.magnitude_method_relation.replaceAll('_',' ')],
        [tr('Numerical inference gate V4','شرط الاستنتاج العددي V4'),
          contract.qualified_origin_value_revision_observed?
            tr('Qualified descriptive revision; no statistical significance asserted','تغير وصفي مستوفٍ للشروط؛ بدون إثبات دلالة إحصائية'):
            tr('No qualifying change demonstrated','لا يوجد تغير عددي مستوفٍ للشروط')]
      );
    }
    fields.forEach(([label,value])=>{
      const line=node('div','capture-v2-field');
      line.append(node('span','',label),node('strong','',value));root.append(line);
    });
  }
  function renderPassport(value){
    passport=value;chosenClaim=value.claims.some(c=>c.id===chosenClaim)?chosenClaim:value.claims[1]?.id||value.claims[0]?.id;
    renderLanguage();
  }
  function renderLanguage(){
    if(!passport){renderCorpus();return;}
    const subject=passport.subject;
    const subjectName=ar()?(subject.product_type==='origin'?'تقدير مركز الزلزال (origin)':subject.product_type):
      subject.product_type.replaceAll('-',' ').replace(/\b\w/g,char=>char.toUpperCase());
    $('passport-subject-name').textContent=`${subjectName} · ${subject.source} / ${subject.code}`;
    const dated=new Date(subject.selected_update_time);
    const when=Number.isFinite(dated.getTime())?dated.toISOString().replace('T',' · ').replace(/\.\d{3}Z$/,' UTC').replace(/Z$/,' UTC'):subject.selected_update_time;
    $('passport-subject-time').textContent=ar()?`النسخة المختارة: ${when} · ${subject.earlier_included_update_time?'توجد نسخة أقدم محفوظة':'لا توجد نسخة سابقة مثبتة هنا'}`:
      `Selected ${when} · ${subject.earlier_included_update_time?'Earlier included version available':'No earlier included version proven'}`;
    const select=$('impact-claim-select');select.replaceChildren();
    passport.claims.forEach(claim=>{
      const opt=node('option','',ar()?(titleAr[claim.id]||claim.title):claim.title);
      opt.value=claim.id;select.append(opt);
    });
    select.value=chosenClaim;
    renderGraph();renderCapture();renderCorpus();
    passport.claims.forEach((claim,index)=>{
      const card=$('passport-claims')?.children[index];
      const guidance=card?.querySelector('.passport-gap-action');
      if(!guidance||!claim.evidence_gap)return;
      const missing=claim.evidence_gap.is_unverified_or_missing;
      guidance.querySelector('strong').textContent=missing?
        tr('Evidence needed next','الدليل المطلوب بعد كده'):tr('Interpretation boundary','حدود الاستنتاج');
      guidance.querySelector('p').textContent=ar()?(gapAr[claim.id][missing?0:1]):
        (missing?claim.evidence_gap.next_action:claim.evidence_gap.why_it_matters);
    });
  }
  $('impact-claim-select').addEventListener('change',event=>{chosenClaim=event.target.value;renderGraph();});
  const failure=message=>{$('corpus-v2-content').replaceChildren(node('p','corpus-load-error',message));};
  function renderCorpus(){
    if(!corpus||!evaluation)return;
    const root=$('corpus-v2-content');root.replaceChildren();
    const inventory=node('div','corpus-v2-stats');
    const stats=[
      [corpus.pinned_source_responses,tr('Archived response bodies','استجابات أصلية محفوظة')],
      [corpus.units.product_versions,tr('Product versions in 3 event responses','نسخة منتج ضمن ٣ استجابات أحداث')],
      [corpus.units.revision_chains,tr('Same-product revision chains','سلاسل منتجات لها إصدارات سابقة')],
      [corpus.units.summary_features,tr('Rows in one weekly feed','سجلًا في خلاصة أسبوعية واحدة')],
      [evaluation.cases,tr('Frozen curator scenarios','حالة مرجعية مثبتة يدويًا')],
      [`${evaluation.mismatched_verdicts}/${evaluation.claim_judgments}`,tr('Observed label disagreements','خلافات بين المرجع والمحرك')]
    ];
    stats.forEach(([number,title])=>{
      const item=node('div','corpus-v2-stat');item.append(node('strong','',number),node('span','',title));inventory.append(item);
    });root.append(inventory);
    const caption=node('p','corpus-v2-method',tr(
      'Reference labels were frozen from inspecting original JSON fields and separately checked by a raw-pointer validator. Three underlying ComCat responses contribute the 16 correlated selection cases; this is a regression benchmark, not measured generalization accuracy.',
      'الملصقات المرجعية اتثبّتت بعد فحص حقول JSON الأصلية، وراجعها مدقّق منفصل يمشي على مؤشرات المصدر. الـ١٦ حالة مبنية على ٣ استجابات ComCat مترابطة؛ ده اختبار تراجع للكود، مش إثبات دقة عامة.'));
    root.append(caption);
    const details=node('details','corpus-v2-source-details');
    details.append(node('summary','',tr('Inspect each archived source and its exact fingerprint','افتح قائمة المصادر المحفوظة وبصمات كل ملف')));
    const list=node('div','corpus-v2-source-list');
    corpus.sources.forEach(source=>{
      const item=node('div','corpus-v2-source');
      item.append(node('strong','',source.source_key),node('small','',source.grain),
        node('code','',`SHA-256 ${source.raw_sha256}`));
      const link=node('a','',tr('Official query','استعلام المصدر الرسمي'));
      link.href=source.source_url;link.target='_blank';link.rel='noopener noreferrer';item.append(link);list.append(item);
    });details.append(list);root.append(details);
    const cases=node('details','corpus-v2-case-details');
    cases.append(node('summary','',tr('Inspect 16 reference cases and observed disagreements','راجع ١٦ حالة مرجعية وأي اختلافات')));
    const caseList=node('div','corpus-v2-cases');
    evaluation.case_results.forEach(item=>{
      const row=node('div',`corpus-v2-case ${item.error_count?'is-error':''}`);
      row.append(node('span','',item.case_id),node('strong','',item.error_count?
        tr(`${item.error_count} disagreements`,`${item.error_count} اختلافات`):tr('Matched','مطابق')));
      caseList.append(row);
    });cases.append(caseList);root.append(cases);
  }
  async function loadCorpus(){
    try {
      const [a,b]=await Promise.all([fetch('/api/research/corpus'),fetch('/api/research/claim-reference')]);
      if(!a.ok||!b.ok)throw Error('Evidence audit endpoint unavailable');
      [corpus,evaluation]=await Promise.all([a.json(),b.json()]);renderCorpus();
    }catch(err){failure(tr('Source audit is unavailable. The pinned files remain unchanged.',
      'فحص المصادر غير متاح حاليًا. الملفات المحفوظة لم تتغير.'));}
  }
  window.RivraqEvidenceV2={renderPassport,renderLanguage,
    ensureCorpus(){
      if(!corpusLoadPromise)corpusLoadPromise=loadCorpus();
      return corpusLoadPromise;
    }};
})();
