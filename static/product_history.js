"use strict";

/* ComCat product histories are real source objects. This deliberately never
   calls the main event comparison renderer or invents prior event snapshots. */
(() => {
  const $ = id => document.getElementById(id);
  if (!$('product-history')) return;
  const state = {cases:[], report:null, selectedCaseKey:null, chosenChain:0,
    selectedVersion:null, epoch:0, claimEpoch:0, replayEpoch:0,
    replayField:'depth', replayData:null, replayHost:null, criticalityData:null, claimDigest:null};
  const text = (id,value) => { $(id).textContent = value === undefined || value === null ? '—' : String(value); };
  function element(name, cls='', value) {
    const node = document.createElement(name);
    if (cls) node.className = cls;
    if (value !== undefined) node.textContent = String(value);
    return node;
  }
  function message(value,error=false) {
    text('version-feedback',value);
    $('version-feedback').classList.toggle('error',error);
  }
  function date(value) {
    const parsed=new Date(value);
    return Number.isNaN(parsed.getTime()) ? String(value || 'Not reported') :
      parsed.toISOString().replace('T',' · ').replace(/\.\d{3}Z$/,' UTC').replace(/Z$/,' UTC');
  }
  async function fetchJSON(url, options={}) {
    const response=await fetch(url,options);
    let payload;
    try {payload=await response.json();}
    catch {throw Error('The archive service did not return a valid JSON response.');}
    if(!response.ok)throw Error(payload.detail||`Source request returned HTTP ${response.status}`);
    return payload;
  }
  function renderCaseCards() {
    const root=$('version-cases');root.replaceChildren();
    state.cases.forEach((item,position)=>{
      const button=element('button','version-case');button.type='button';
      button.dataset.eventId=item.event_id;
      const key=`${item.is_local?'local':'curated'}:${item.event_id}`;
      button.setAttribute('aria-pressed',String(key===state.selectedCaseKey));
      button.append(element('span','version-case-index',item.is_local?'SAVED OFFICIAL CAPTURE · LOCAL':`CASE ${String(position+1).padStart(2,'0')} · PRESERVED SOURCE`));
      button.append(element('strong','',item.is_local?`Captured ${item.event_id}`:item.place));
      const meta=element('span','version-case-meta');
      if(item.is_local)meta.append(element('b','',`${item.unique_raw_responses} locally saved response${item.unique_raw_responses===1?'':'s'}`));
      else meta.append(element('b','',`${item.genuine_version_chains} lineages`),
        element('span','',`${item.superseded_product_versions} previous versions`));
      button.append(meta,element('small','',item.event_id));
      button.addEventListener('click',()=>loadCase(item));root.append(button);
    });
  }
  function chainName(chain) {
    return chain.type.replaceAll('-',' ').replace(/\b\w/g,c=>c.toUpperCase());
  }
  function readable(value) {
    return String(value).replaceAll('_',' ').replace(/\b\w/g,c=>c.toUpperCase());
  }
  function reportedFieldState(version,field) {
    // Older server responses and frozen test fixtures predate v3 field-state
    // metadata. Reconstruct only the PRESENT/NULL/ABSENT distinction from
    // their actual reported property objects, never default supplied data to
    // ABSENT just because the metadata contract is missing.
    const supplied=version.reported_field_states?.[field];
    if(supplied)return supplied;
    const props=version.reported_properties||{};
    if(!Object.prototype.hasOwnProperty.call(props,field))return 'ABSENT';
    return props[field]===null?'NULL':'PRESENT';
  }
  const replayFields=['magnitude','depth','latitude','longitude'];
  const replayTranslation={
    magnitude:['Magnitude','المقدار'],depth:['Depth','العمق'],
    latitude:['Latitude','خط العرض'],longitude:['Longitude','خط الطول'],
    BASELINE_OBSERVATION:['First included value','أول قيمة متاحة في السجل'],
    AGREES_WITH_BASELINE:['Still agrees with first value','ما زالت مطابقة للقيمة الأولى'],
    REPORTED_VALUE_DIFFERS:['Reported value changed','القيمة المُبلّغ عنها تغيّرت'],
    INCOMPARABLE_METHOD:['Methods not comparable','طريقة القياس مختلفة أو غير مكتملة'],
    INSUFFICIENT_EVIDENCE:['Evidence insufficient','الأدلة غير كافية للمقارنة'],
    WITHDRAWN_PRODUCT:['Product withdrawn','تم سحب إصدار المنتج']
  };
  const rtl=()=>document.documentElement.lang==='ar';
  const tr=(en,ar)=>rtl()?ar:en;
  function replayLabel(value){const entries=replayTranslation[value];return entries?entries[rtl()?1:0]:readable(value);}
  function showReplay(host,result){
    host.replaceChildren();state.replayData=result;state.replayHost=host;
    const header=element('div','assertion-replay-head');
    const title=element('div');
    title.append(element('span','assertion-replay-kicker','CLAIM SURVIVAL / SOURCE REPLAY'),
      element('h5','',tr('Does the later record still agree?', 'هل ما زال الإصدار الأحدث يوافق القيمة الأولى؟')));
    header.append(title,element('span','assertion-replay-count',`${result.versions.length} ${tr('included product version(s)','إصدارًا مُدرجًا للمنتج')}`));
    host.append(header);
    if(!result.applicable){host.append(element('p','assertion-replay-disclaimer',tr(
      'This inspection is for origin records only. Other products cannot be relabelled as earthquake-origin estimates.',
      'الفحص مخصص لسجلات أصل الزلزال فقط؛ لا يجوز معاملة المنتجات الأخرى كقياسات أصل الزلزال.')));return;}
    const versionCount=result.versions.length;
    if(versionCount===1)host.append(element('p','assertion-replay-hint',tr(
      'Only one product version is included. There is no previous included value to compare.',
      'المصدر يحتوي على إصدار واحد فقط؛ لا توجد قيمة سابقة مُدرجة نستطيع المقارنة معها.')));
    else host.append(element('p','assertion-replay-hint',tr(
      'The first INCLUDED product version is the fixed baseline. Select a reported field to examine the complete observed sequence.',
      'أول إصدار مُدرج هو نقطة المقارنة الثابتة. اختار حقلًا لرؤية القيم المُبلّغ عنها عبر جميع الإصدارات الموجودة.')));
    const choices=element('div','assertion-replay-choices');
    for(const field of replayFields){
      const item=element('button','assertion-replay-choice',replayLabel(field));item.type='button';
      item.setAttribute('aria-pressed',String(field===state.replayField));
      item.addEventListener('click',()=>{state.replayField=field;showReplay(host,result);});
      choices.append(item);
    }
    host.append(choices);
    const path=element('ol','assertion-replay-path');
    result.versions.forEach((version,index)=>{
      const assertion=version.field_assertions.find(row=>row.field===state.replayField);
      const row=element('li','assertion-replay-moment');
      const head=element('div','assertion-replay-moment-head');
      head.append(element('span','',`${tr('Version','الإصدار')} ${index+1}`),element('time','',date(version.update_time)));
      const value=assertion.current_reported;
      row.append(head,element('strong','assertion-replay-value',value===null||value===undefined?
        tr('Not reported','غير مذكورة'):String(value)));
      const tag=element('span',`assertion-replay-state state-${assertion.status.toLowerCase()}`,replayLabel(assertion.status));
      row.append(tag);path.append(row);
    });
    host.append(path);
    const latest=result.versions[versionCount-1].field_assertions.find(row=>row.field===state.replayField);
    const method=latest.current_method;
    if(state.replayField==='magnitude' && (method || latest.baseline_method)){
      host.append(element('p','assertion-replay-method',tr('Reported magnitude method: ','طريقة قياس المقدار المذكورة: ')+
        `${latest.baseline_method||'—'} → ${method||'—'}`));
    }
    host.append(element('p','assertion-replay-disclaimer',tr(
      'This is agreement between source-reported product values — not physical earthquake movement, verified publisher signing, or statistical significance. An included first version is not necessarily the first version ever issued.',
      'هذه مقارنة للقيم المُبلّغ عنها في إصدارات المنتج، وليست إثباتًا لحركة الزلزال أو لتوقيع الناشر أو لدلالة إحصائية. أول إصدار مُدرج ليس بالضرورة أول إصدار نُشر تاريخيًا.')));
  }
  async function loadReplay(host,chain){
    const epoch=++state.replayEpoch;
    state.replayData=null;state.replayHost=null;
    host.replaceChildren(element('p','assertion-replay-hint',tr('Checking the retained original source…','بنفحص المصدر الأصلي المحفوظ…')));
    const view=state.selectedCaseKey?.startsWith('curated:')?'curated':'latest';
    const query=new URLSearchParams({view,source:chain.source,product_type:chain.type,code:chain.code}).toString();
    try{
      const result=await fetchJSON(`/api/comcat/replay/${encodeURIComponent(state.report.event_id)}?${query}`);
      if(epoch===state.replayEpoch&&host.isConnected)showReplay(host,result);
    }catch(error){
      if(epoch===state.replayEpoch&&host.isConnected)host.replaceChildren(element('p','assertion-replay-disclaimer',
        tr('Replay unavailable: ','تعذّر فحص الإصدارات: ')+error.message));
    }
  }
  const criticalityClaimNames={
    same_product_revision:['Earlier included version exists','يوجد إصدار أقدم مُدرج'],
    tracked_property_revision:['Tracked property changed','تغيّرت خاصية متتبعة'],
    origin_estimate_revision:['Comparable origin estimate changed','تغير تقدير قابل للمقارنة']
  };
  const criticalityStates={SUPPORTED:['Supported','مدعوم'],NOT_OBSERVED:['Not observed','لم يُرصد'],
    INSUFFICIENT_EVIDENCE:['Evidence insufficient','الأدلة غير كافية'],
    NOT_APPLICABLE:['Not applicable','لا ينطبق'],WITHHELD:['Withheld','محجوب']};
  function showCriticality(result){
    const root=$('criticality-results');if(!root)return;
    root.replaceChildren();state.criticalityData=result;
    const metrics=element('div','criticality-metrics');
    const scenarios=element('div','criticality-metric');
    scenarios.append(element('strong','',String(result.scenarios_tested)),element('span','',tr('controlled removal checks','اختبار حذف افتراضي')));
    const impacts=element('div','criticality-metric');
    impacts.append(element('strong','',String(result.supported_claims_sensitive.length)),
      element('span','',tr('claim types lose support in at least one test','أنواع استنتاجات فقدت الدعم في اختبار واحد على الأقل')));
    metrics.append(scenarios,impacts);root.append(metrics);
    if(!result.scenarios.length){root.append(element('p','criticality-empty',tr(
      'No earlier included product: these removal tests are not assessable for this selection.',
      'مفيش إصدار أقدم مُدرج؛ مش ممكن ننفذ اختبارات الحذف على الاختيار ده.')));return;}
    const statement=element('p','criticality-reading',result.supported_claims_sensitive.length?
      tr('Some conclusions rely on evidence that can be removed. Open a test to see exactly which claim changes.',
        'بعض الاستنتاجات تعتمد على دليل محدد. افتح الاختبار عشان تشوف بالضبط إيه اللي بيتغير.'):
      tr('No supported claim lost support in these limited tests. This does not prove overall robustness.',
        'مفيش استنتاج مدعوم فقد دعمه في الاختبارات المحدودة دي؛ ده مش ضمان للموثوقية في كل الحالات.'));
    root.append(statement);
    const list=element('div','criticality-list');root.append(list);
    result.scenarios.forEach((scenario,index)=>{
      const details=element('details','criticality-test');if(index===0)details.open=true;
      const summary=element('summary','criticality-test-heading');
      const title=element('span','criticality-test-title');
      const context=scenario.kind==='REMOVE_PRIOR_PRODUCT'?tr('Remove earlier included version','احذف الإصدار السابق المُدرج'):
        tr('Remove ','احذف ')+(scenario.removed_field||'')+tr(' from ',' من ')+
        (scenario.kind==='REMOVE_PRIOR_FIELD'?tr('earlier product','الإصدار السابق'):tr('selected product','الإصدار المختار'));
      title.append(element('strong','',context),element('small','',tr('Hypothetical source-data knockout','اختبار افتراضي لنقص بيانات المصدر')));
      const critical=scenario.supported_claims_lost.length;
      const badge=element('span',`criticality-result ${critical?'criticality-loss':'criticality-stable'}`,
        scenario.status==='UNASSESSABLE'?tr('Cannot assess','لا يمكن تقييمه'):
        critical?tr(`${critical} claim(s) affected`,`${critical} استنتاج تأثر`):tr('No support lost','لم يُفقد دعم'));
      summary.append(title,badge);details.append(summary);
      const body=element('div','criticality-test-body');
      const rows=element('div','criticality-verdicts');
      for(const [id,previousVerdict] of Object.entries(result.original_verdicts)){
        const actual=scenario.simulated_verdicts[id];if(!actual||previousVerdict!=='SUPPORTED')continue;
        const item=element('div','criticality-verdict-line');
        item.append(element('strong','',criticalityClaimNames[id]?.[rtl()?1:0]||readable(id)),
          element('span','',`${criticalityStates[previousVerdict]?.[rtl()?1:0]||previousVerdict} → ${criticalityStates[actual]?.[rtl()?1:0]||actual}`));
        if(previousVerdict!==actual)item.classList.add('criticality-verdict-lost');
        rows.append(item);
      }
      if(rows.childNodes.length)body.append(rows);
      else body.append(element('p','',scenario.status==='UNASSESSABLE'?tr(
        'The simulated version could not be evaluated; no conclusion was assigned.',
        'مش ممكن تقييم النسخة الافتراضية؛ ما صدرش استنتاج جديد.'):
        tr('There were no initially supported claims within this test to lose support.',
          'مفيش استنتاج مدعوم في نطاق الاختبار ده فقد دعمه.')));
      body.append(element('code','criticality-source-pointer',scenario.original_json_pointer+
        (scenario.removed_field?` / properties / ${scenario.removed_field}`:'')));
      details.append(body);list.append(details);
    });
    root.append(element('p','criticality-source-note',tr(
      'The source fingerprint refers to the ORIGINAL bytes; simulated copies are never saved, signed or exported.',
      'بصمة المصدر تخص البايتات الأصلية فقط؛ النسخ الافتراضية لا تُحفظ ولا تُوقّع ولا تُصدّر.')));
  }
  function displaySourceBoundCriticality(){
    if(!state.criticalityData||!state.claimDigest)return;
    if(state.criticalityData.original_source_sha256!==state.claimDigest){
      state.criticalityData=null;
      $('criticality-results').replaceChildren(element('p','criticality-empty',tr(
        'Source changed between inspections. Choose the source again before comparing evidence.',
        'المصدر اتغير بين عمليتي الفحص. اختار المصدر مرة تانية قبل مقارنة الأدلة.')));
      return;
    }
    showCriticality(state.criticalityData);
  }
  async function loadCriticality(query,epoch){
    const root=$('criticality-results');if(!root)return;
    root.replaceChildren(element('p','criticality-empty',tr('Running controlled evidence-removal tests…','بننفذ اختبارات حذف دليل افتراضية…')));
    try{
      const data=await fetchJSON(`/api/passport/criticality/${encodeURIComponent(state.report.event_id)}?${query}`);
      if(epoch===state.claimEpoch){state.criticalityData=data;displaySourceBoundCriticality();}
    }catch(error){
      if(epoch===state.claimEpoch)root.replaceChildren(element('p','criticality-empty',tr(
        'Evidence-removal test is unavailable: ','اختبار حذف الأدلة غير متاح: ')+error.message));
    }
  }
  window.RivraqClaimReplay={renderLanguage(){
    if(state.replayData&&state.replayHost?.isConnected)showReplay(state.replayHost,state.replayData);
    if(state.criticalityData)displaySourceBoundCriticality();
  }};
  function renderPassport(passport,query) {
    $('passport-stage').hidden=false;
    text('passport-subject-name',`${readable(passport.subject.product_type)} · ${passport.subject.source} / ${passport.subject.code}`);
    text('passport-subject-time',`Selected ${date(passport.subject.selected_update_time)} · ${passport.subject.earlier_included_update_time?'Earlier included version available':'No earlier included version proven'}`);
    text('passport-supported',passport.verdict_counts.SUPPORTED);
    text('passport-unobserved',(passport.verdict_counts.NOT_OBSERVED||0)+(passport.verdict_counts.NOT_APPLICABLE||0));
    text('passport-withheld',(passport.verdict_counts.WITHHELD||0)+(passport.verdict_counts.INSUFFICIENT_EVIDENCE||0));
    const root=$('passport-claims');root.replaceChildren();
    passport.claims.forEach((claim,index)=>{
      const details=element('details',`passport-claim passport-${claim.verdict.toLowerCase().replaceAll('_','-')}`);
      if(index===1)details.open=true;
      const summary=element('summary','passport-claim-summary');
      const name=element('span','passport-claim-name');
      name.append(element('strong','',claim.title),element('small','',claim.id.replaceAll('_',' ')));
      summary.append(name,element('span','passport-verdict',claim.verdict.replaceAll('_',' ')));
      details.append(summary);
      const body=element('div','passport-claim-body');
      body.append(element('p','',claim.explanation));
      const list=element('div','passport-rule-list');
      for(const [key,present] of Object.entries(claim.required_checks)){
        const line=element('div',`passport-rule ${present?'rule-present':'rule-missing'}`);
        line.append(element('span','passport-rule-symbol',present?'✓':'—'),
          element('span','',readable(key)),element('strong','',present?'PRESENT':'NOT ESTABLISHED'));
        list.append(line);
      }
      body.append(list);
      if(claim.missing_prerequisites?.length){
        const missing=element('p','passport-missing','Still required: ');
        missing.append(element('strong','',claim.missing_prerequisites.join(' · ')));
        body.append(missing);
      }
      if(claim.evidence_gap){
        const guidance=element('div','passport-gap-action');
        guidance.append(element('strong','',claim.evidence_gap.is_unverified_or_missing?'Evidence needed next':'Interpretation boundary'),
          element('p','',claim.evidence_gap.is_unverified_or_missing?claim.evidence_gap.next_action:claim.evidence_gap.why_it_matters));
        body.append(guidance);
      }
      if(claim.evidence?.length){
        const proof=element('div','passport-proof-lines');
        proof.append(element('strong','','Exact original-response references'));
        for(const ref of claim.evidence){
          if(ref.json_pointer)proof.append(element('code','',`${ref.json_pointer} · ${ref.update_time}`));
          else if(ref.source_sha256)proof.append(element('code','',`SHA-256 ${ref.source_sha256}`));
        }
        body.append(proof);
      }
      details.append(body);root.append(details);
    });
    $('passport-json-link').href=`/api/passport/${encodeURIComponent(passport.subject.event_id)}?${query}`;
    $('passport-bundle-link').href=`/api/passport/bundle/${encodeURIComponent(passport.subject.event_id)}?${query}`;
    text('passport-status','Claims are computed from the same retained raw source bytes; no unsupported trust score was added.');
    window.RivraqHuman?.renderPassport(passport);
    window.RivraqEvidenceV2?.renderPassport(passport);
    state.claimDigest=passport.original_response?.sha256||null;
    displaySourceBoundCriticality();
  }
  async function loadPassport(){
    const chain=state.report?.chains[state.chosenChain];
    const epoch=++state.claimEpoch;
    if(!chain){$('passport-stage').hidden=true;state.criticalityData=null;state.claimDigest=null;return;}
    const update=chain.versions[state.selectedVersion??chain.versions.length-1];
    const view=state.selectedCaseKey?.startsWith('curated:')?'curated':'latest';
    const query=new URLSearchParams({view,source:chain.source,product_type:chain.type,
      code:chain.code,update_millis:String(update.update_millis),passport_version:'4'}).toString();
    // Prevent stale evidence exports while the selected source/version changes.
    $('passport-stage').hidden=false;
    state.claimDigest=null;
    state.criticalityData=null;
    $('passport-claims').replaceChildren(element('p','passport-updating','Re-evaluating the selected source version…'));
    $('passport-json-link').removeAttribute('href');
    $('passport-bundle-link').removeAttribute('href');
    text('passport-status','Inspecting the claim prerequisites for this selected source product…');
    void loadCriticality(query,epoch);
    try{
      const passport=await fetchJSON(`/api/passport/${encodeURIComponent(state.report.event_id)}?${query}`);
      if(epoch===state.claimEpoch)renderPassport(passport,query);
    }catch(error){
      if(epoch===state.claimEpoch){$('passport-stage').hidden=false;
        text('passport-status',`Claim inspection unavailable: ${error.message}`);
        $('passport-claims').replaceChildren();
        $('criticality-results').replaceChildren(element('p','criticality-empty',tr(
          'Original source claim inspection failed; sensitivity results cannot be source-bound.',
          'فشل فحص الاستنتاج الأصلي؛ مش ممكن ربط اختبار الحساسية ببصمة المصدر.')));
        $('passport-json-link').removeAttribute('href');
        $('passport-bundle-link').removeAttribute('href');}
    }
  }
  function chainButton(chain,index) {
    const button=element('button','version-chain');button.type='button';
    button.setAttribute('aria-pressed',String(index===state.chosenChain));
    const top=element('span','version-chain-top');
    top.append(element('strong','',chainName(chain)),element('span','version-chain-badge',`${chain.versions.length} ${chain.versions.length===1?'version':'versions'}`));
    button.append(top,element('span','version-chain-key',`${chain.source} / ${chain.code}`));
    button.addEventListener('click',()=>{state.chosenChain=index;state.selectedVersion=null;renderChains();renderInspector();});
    return button;
  }
  function renderChains() {
    const report=state.report;if(!report)return;
    const root=$('version-chain-list');root.replaceChildren();
    const historical=[],single=[];
    report.chains.forEach((chain,index)=>{
      (chain.genuine_product_version_chain?historical:single).push({chain,index});
    });
    for(const {chain,index} of historical)root.append(chainButton(chain,index));
    if(single.length){
      const more=element('details','version-singletons');
      const summary=element('summary','',`${single.length} additional products · one listed version each`);
      more.append(summary);
      const list=element('div','version-singleton-list');
      for(const {chain,index} of single)list.append(chainButton(chain,index));
      more.append(list);root.append(more);
      if(single.some(({index})=>index===state.chosenChain))more.open=true;
    }
    if(!historical.length&&!single.length)root.append(element('p','version-no-chains','No valid product versions appeared in the captured response.'));
    text('version-list-total',`${historical.length} version chains · ${single.length} single-version products${report.chains_omitted?` · ${report.chains_omitted} omitted`:''}`);
  }
  function renderInspector() {
    const root=$('version-inspector');root.replaceChildren();
    const chain=state.report?.chains[state.chosenChain];
    if(!chain){root.append(element('p','','No inspectable product chain in this source.'));return;}
    const selected=Math.min(state.selectedVersion??chain.versions.length-1,chain.versions.length-1);
    state.selectedVersion=selected;
    root.append(element('span','small-caption','OFFICIAL PRODUCT VERSION TIMELINE'));
    root.append(element('h4','',chainName(chain)));
    root.append(element('p','version-inspector-description',
      `Contributor ${chain.source} · product code ${chain.code} · ${chain.versions.length} distinct listed version${chain.versions.length===1?'':'s'}.`));
    const track=element('div','version-version-track');
    chain.versions.forEach((version,index)=>{
      const button=element('button','version-version-step');button.type='button';
      button.setAttribute('aria-pressed',String(index===selected));
      button.append(element('span','version-step-index',String(index+1).padStart(2,'0')),
        element('span','version-step-time',date(version.update_time)),
        element('small','',version.status));
      button.addEventListener('click',()=>{state.selectedVersion=index;renderInspector();});
      track.append(button);
    });
    root.append(track);
    const version=chain.versions[selected], prior=selected?chain.versions[selected-1]:null;
    const comparison=element('div','version-field-comparison');
    comparison.append(element('span','small-caption', prior ? 'WHAT THE SOURCE PRODUCT PROPERTY FIELDS SHOW' : 'EARLIEST INCLUDED PRODUCT VERSION'));
    if(!prior){
      comparison.append(element('p','version-interpretation',
        'This is the first product version returned in this particular response. It does not prove there was never an earlier version elsewhere.'));
    }else{
      const transition=chain.adjacent_transitions[selected-1];
      const fields=transition.reported_property_changes;
      const compared=transition.reported_measured_value_changes||[];
      const qualified=transition.reported_qualified_estimate_value_changes;
      const availability=transition.reported_field_availability_changes||[];
      comparison.append(element('p','version-interpretation',fields.length?
        `${fields.length} tracked ${chain.type} product propert${fields.length===1?'y':'ies'} differ; ${qualified?qualified.length:compared.length} ${qualified?'qualified scientific estimate':'present scalar'} change(s). ${chain.type==='origin'?'These are reported origin fields, not a statistically tested earthquake relocation.':'This is not a primary earthquake-origin estimate.'}`:
        'No tracked product-property values differ. The update may involve other metadata or externally linked contents, which were not downloaded.'));
      if(availability.length){
        comparison.append(element('p','version-interpretation',
          `${availability.length} tracked field availability state${availability.length===1?'':'s'} changed (absent, null, present, or unsupported). Newly supplied information is NOT automatically evidence that an earlier numeric estimate differed.`));
      }
      if(transition.status_transition?.deleted_version_involved){
        comparison.append(element('p','version-interpretation-limit',
          'This transition involves a deleted product version. Status evidence must not be interpreted as a changed measured earthquake location.'));
      }
      if(transition.reported_magnitude_method_comparison){
        const magMethod=transition.reported_magnitude_method_comparison;
        const changes=transition.reported_measurement_method_changes||[];
        const qualified=transition.reported_qualified_estimate_value_changes||[];
        const blocked=transition.reported_blocked_estimate_value_changes||[];
        comparison.append(element('p','version-interpretation',
          `Scientific gate V4 · ${qualified.length} qualified estimate change(s) · ${blocked.length} blocked/incomparable · ${changes.length} source method-field change(s). Magnitude method relation: ${magMethod.relation.replaceAll('_',' ').toLowerCase()}.`));
        if(changes.length){
          const methods=element('p','version-interpretation-limit');
          methods.append(element('strong','','Reported processing/method changes: '),
            element('span','',changes.map(c=>`${c.field}: ${c.before??'not provided'} → ${c.after??'not provided'}`).join(' · ')));
          comparison.append(methods);
        }
        if(blocked.length){
          comparison.append(element('p','version-interpretation-limit',
            'Scientific comparability withheld for: '+blocked.map(c=>`${c.field} (${c.why_not_comparable})`).join(', ')+
            '. Different or unreported magnitude methods cannot establish a comparable numeric revision.'));
        }
      }
      if(transition.reported_origin_separation){
        const metric=transition.reported_origin_separation;
        const lens=element('div','version-geodesic-lens');
        lens.append(element('span','small-caption','REPORTED ORIGIN GEOMETRY · DESCRIPTIVE ONLY'),
          element('strong','',`${Number(metric.reported_surface_separation_km).toFixed(2)} km`),
          element('span','',`Surface separation between the two reported point estimates · ${metric.distance_model}.`),
          element('small','', 'No covariance supplied for these paired estimates. This is not measured physical movement, a confidence interval, or statistically significant relocation.'));
        comparison.append(lens);
      }
      const table=element('div','version-diff-table');
      const heading=element('div','version-diff-row version-diff-head');
      heading.append(element('span','','SOURCE FIELD'),element('span','','EARLIER PRODUCT'),element('span','','SELECTED PRODUCT'));
      table.append(heading);
      for(const entry of fields){
        const line=element('div','version-diff-row');
        const beforeState=reportedFieldState(prior,entry.field);
        const afterState=reportedFieldState(version,entry.field);
        line.append(element('span','version-diff-key',entry.field),
          element('span','version-diff-older',beforeState==='PRESENT'?entry.before:`Not supplied (${beforeState.toLowerCase()})`),
          element('span','version-diff-newer',afterState==='PRESENT'?entry.after:`Not supplied (${afterState.toLowerCase()})`));
        if ([prior,version].some(item=>item.display_truncated_fields?.includes(entry.field))) {
          line.append(element('small','','Display value truncated; inspect the original source. Scientific comparison withheld.'));
        }
        table.append(line);
      }
      if(fields.length)comparison.append(table);
    }
    const disclaimer=element('p','version-interpretation-limit',
      'Earlier and later values are product-level source properties. Referenced ShakeMap, PAGER or other binary contents were not fetched. No old whole-event GeoJSON is reconstructed.');
    comparison.append(disclaimer);root.append(comparison);
    const replay=element('section','assertion-replay');
    replay.setAttribute('aria-label','Source-reported claim survival replay');
    root.append(replay);loadReplay(replay,chain);
    // Claim gates are calculated on the backend from the retained original
    // response, not reverse-inferred from whichever DOM values happen to show.
    loadPassport();
    document.dispatchEvent(new CustomEvent('rivraq:product-selection'));
  }
  function renderReport(report, selectedCaseKey) {
    state.report=report;state.selectedCaseKey=selectedCaseKey;
    state.chosenChain=0;state.selectedVersion=null;state.replayField='depth';
    $('version-evidence').hidden=false;
    text('version-case-title',report.place);
    text('version-case-subtitle',`${report.event_id} · ${report.distinct_product_chains} distinct source/type/code lineages`);
    text('version-evidence-origin',report.provenance==='official-api'?'FETCHED OFFICIAL API · LOCALLY SAVED':'PRESERVED OFFICIAL-SOURCE BYTES');
    text('version-count-chains',report.genuine_version_chains);
    text('version-count-superseded',report.superseded_product_versions);
    text('version-count-objects',report.distinct_product_versions);
    text('version-source-hash',report.raw_sha256);
    text('version-capture-clock',`Saved locally: ${date(report.captured_at)} · ${report.raw_byte_count.toLocaleString('en-US')} original bytes`);
    $('version-original-link').href=report.source_url;
    $('version-raw-link').href=`/api/comcat/raw/${encodeURIComponent(report.event_id)}${selectedCaseKey?.startsWith('curated:')?'?view=curated':''}`;
    $('version-event-id').value=report.event_id;
    renderCaseCards();renderChains();renderInspector();
    message(`${report.genuine_version_chains} genuine same-product version chains were found in this retained USGS response. Nothing has been reconstructed as a previous full-event record.`);
  }
  async function loadCase(item) {
    const eventId=item.event_id,sourceKey=`${item.is_local?'local':'curated'}:${eventId}`;
    const epoch=++state.epoch;
    message(`Opening preserved source product history for ${eventId}…`);
    try{
      const report=await fetchJSON(`/api/comcat/case/${encodeURIComponent(eventId)}${item.is_local?'':'?view=curated'}`);
      if(epoch===state.epoch)renderReport(report,sourceKey);
    }catch(error){if(epoch===state.epoch){message(error.message,true);document.dispatchEvent(new CustomEvent('rivraq:product-error',{detail:error.message}));}}
  }
  async function loadCases() {
    try {
      const result=await fetchJSON('/api/comcat/cases');
      state.cases=[...(result.curated_cases||[]),...(result.locally_captured_events||[]).map(item=>({...item,is_local:true}))];
      renderCaseCards();
      if(state.cases.length)await loadCase(state.cases[0]);
      else message('No real-source cases are packaged with this installation. Fetch a USGS event to start.',true);
    }catch(error){message(error.message,true);document.dispatchEvent(new CustomEvent('rivraq:product-error',{detail:error.message}));}
  }
  $('version-fetch').addEventListener('click',async()=>{
    const eventId=$('version-event-id').value.trim();
    if(!/^[A-Za-z0-9_-]{3,48}$/.test(eventId)){
      message('Enter only a valid USGS event identifier (3–48 letters, numbers, underscores or hyphens).',true);return;
    }
    const button=$('version-fetch');button.disabled=true;
    const epoch=++state.epoch;message(`Requesting the actual ComCat product record for ${eventId}…`);
    try{
      const result=await fetchJSON('/api/comcat/fetch',{
        method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({event_id:eventId})
      });
      if(epoch!==state.epoch)return;
      const report=result.report;
      const existing=state.cases.find(item=>item.event_id===eventId&&item.is_local);
      if(existing)existing.unique_raw_responses=report.durable_history.unique_source_responses_saved;
      else state.cases.push({event_id:eventId,is_local:true,
        unique_raw_responses:report.durable_history.unique_source_responses_saved});
      renderReport(report,`local:${eventId}`);
      message(result.new_raw_response ?
        `A new official HTTPS response was captured and retained locally. ${report.genuine_version_chains} genuine product lineages contain earlier versions.`:
        'Identical raw response already saved locally. No duplicate capture was invented.');
    }catch(error){if(epoch===state.epoch)message(`Official capture unavailable: ${error.message}. Earlier preserved cases are unchanged.`,true);}
    finally{button.disabled=false;}
  });
  $('version-event-id').addEventListener('keydown',event=>{
    if(event.key==='Enter'){event.preventDefault();$('version-fetch').click();}
  });
  $('passport-file').addEventListener('change',async event=>{
    const file=event.target.files?.[0];if(!file)return;
    const status=$('passport-verification-result');
    if(file.size>10_000_000){status.textContent='Rejected: passport ZIP exceeds the 10 MB upload limit.';return;}
    status.textContent='Checking source bytes, Ed25519 signature and independently recomputed claims…';
    try{
      const bytes=await file.arrayBuffer();
      const result=await fetchJSON('/api/passport/verify',{
        method:'POST',headers:{'Content-Type':'application/zip'},body:bytes
      });
      status.textContent=`VERIFIED · ${result.claims_checked} claims re-derived from original bytes · signature valid · local signer anchor ${result.signer_trusted_by_local_anchor?'MATCHED':'NOT PINNED'}. USGS signature NOT verified.`;
    }catch(error){status.textContent=`VERIFICATION REJECTED · ${error.message}`;}
    finally{event.target.value='';}
  });
  window.RivraqProductHistory={
    reload:loadCases,
    context:()=>({...state}),
    selectCase(eventId,isLocal=false){const item=state.cases.find(c=>c.event_id===eventId&&Boolean(c.is_local)===isLocal);if(item)return loadCase(item);},
    selectChain(index){if(!state.report?.chains[index])return;state.chosenChain=index;state.selectedVersion=null;renderChains();renderInspector();},
    selectVersion(index){if(!state.report?.chains[state.chosenChain]?.versions[index])return;state.selectedVersion=index;renderInspector();}
  };
  loadCases();
})();
