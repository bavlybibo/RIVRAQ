"use strict";

/* Human Experience: factual reporting stays in dashboard.js / the Python
   scientific core. This layer translates presentation only; it never invents
   an observed revision, a confidence value, or scientific measurements. */
(() => {
  const $ = id => document.getElementById(id);
  const en = {}, ar = {
    skip:"اذهب مباشرة للنتيجة",nav_answer:"الخلاصة",nav_explore:"استكشف",nav_compare:"المقارنة",nav_history:"سجل النسخ",nav_passport:"جواز الدليل",nav_lab:"معمل البيانات",nav_verify:"التحقق",nav_research:"المنهج العلمي",
    rail_question:"سؤال واحد في كل مرة.",rail_source:"كل إجابة وراها مصدر.",rail_local:"الأدلة بتفضل محليًا",rail_no_fabrication:"مفيش بيانات تاريخية متخيّلة",
    paths_kicker:"اختار خطوتك الجاية",paths_heading:"مصدر واحد. أكتر من طريقة تفهمه.",paths_hint:"اختار اللي محتاجه، من غير تمرير طويل.",
    path_map:"استكشف الموقع",path_map_desc:"إحداثيات حقيقية، وسياق وطريقة قياس.",path_map_cta:"افتح الخريطة",
    path_history:"راجع النسخ المرصودة",path_history_desc:"نسخ منتجات ComCat السابقة وسجل مصدرها.",path_history_cta:"شوف التغييرات الحقيقية",
    path_passport:"اختبر كل ادعاء",path_passport_desc:"إيه مثبت، وإيه ناقص، وإيه تقدر تتحقق منه.",path_passport_cta:"افتح جواز الدليل",
    path_lab:"افحص البيانات",path_lab_desc:"تغطية الحقول والقيم المفقودة و٨٦ سجلًا حقيقيًا.",path_lab_cta:"افتح معمل البيانات",
    local_label:"أدلة محفوظة محليًا · الخريطة التفصيلية تحتاج إنترنت",top_cta:"شوف الخلاصة",
    hero_eyebrow:"علم مبني على المصدر والدليل",hero_truth:"الحقيقة محتاجة",hero_trail:"مسار دليل.",
    hero_description:"احتفظ بالمصدر الأصلي، وافحص ما تثبته البيانات فعلًا، وخُد معاك ملف دليل تقدر تتحقق منه حتى بدون إنترنت.",
    hero_action:"شوف النتيجة الأول",hero_reassurance:"بيانات حقيقية. من غير اختراع نسخ قديمة.",
    step_capture:"احفظ",step_capture_small:"اختار مصدر البيانات",step_understand:"افهم",step_understand_small:"إيه اللي اتغير فعلًا؟",step_verify:"اتحقق",step_verify_small:"راجع الأدلة بدون إنترنت",
    answer_kicker:"الخلاصة · قبل التفاصيل التقنية",reading_time:"قراءة في نحو ٢٠ ثانية",answer_title:"إيه اللي نقدر نستنتجه فعلًا؟",
    answer_record:"الحدث المختار",answer_versions:"اللقطات المحفوظة",answer_limit:"اللي مش مثبت",answer_map:"شوف الموقع على الخريطة",answer_why:"ليه وصلنا للنتيجة دي؟",answer_history:"استكشف تاريخ النسخ الحقيقي",
    explainer_kicker:"٣ أسئلة مهمة",explainer_one:"البيانات جت منين؟",explainer_one_small:"افتح الاستجابة الأصلية المحفوظة.",
    explainer_two:"إيه اللي اتغير فعلًا؟",explainer_two_small:"فرق بين تغيّر الملف وتغيّر القياسات.",
    explainer_three:"أقدر أتأكد بنفسي؟",explainer_three_small:"نزّل جواز الدليل وتحقّق منه محليًا.",
    explore_title:"استكشف الحدث",explore_intro:"ابدأ بمصدر حقيقي محفوظ، أو جرّب مثالًا افتراضيًا مُعلَّمًا بوضوح.",workspace:"مساحة عمل تستند إلى المصدر",
    source_saved:"سجل USGS حقيقي",source_saved_hint:"محفوظ ويعمل بدون إنترنت",source_demo:"مثال لتغيّر النسخ",source_demo_hint:"محاكاة واضحة لنسختين",source_live:"حمّل حدثًا مباشرًا",source_live_hint:"واجهة USGS الرسمية · يتطلب إنترنت",source_import:"استورد بياناتك",source_import_hint:"GeoJSON · أصل الملف غير موثق",
    map_context:"الموقع الجغرافي · إحداثيات المصدر",map_atlas:"خريطة تفصيلية",map_streets:"شوارع وأسماء",map_relief:"تضاريس",map_alternate:"خريطة OSM بديلة",map_raster:"شوارع بدون كرت شاشة",map_offline:"حدود جغرافية بدون إنترنت",
    map_loading_note:"الخريطة التفصيلية تستخدم خدمات خرائط خارجية. وضع عدم الاتصال يعرض سواحل Natural Earth الحقيقية المبسطة.",
    map_privacy_title:"الخريطة بتتصل بالإنترنت لما تفتح صفحة الاستكشاف.",
    map_privacy_body:"فتح الصفحة بيطلب بلاطات المنطقة الظاهرة من OpenFreeMap أو VersaTiles أو Mapterhorn أو OpenStreetMap. مزود الخدمة يقدر يشوف عنوان IP والمنطقة المطلوبة، لكن ملفات الدليل تفضل عندك. اختار وضع عدم الاتصال لإيقاف أي طلبات تالية.",
    map_connection:"تفاصيل اتصال الخريطة",map_retry:"أعد تشغيل الخريطة ↻",reported_mag:"القوة المُبلَّغ عنها",official_source:"افتح المصدر الرسمي ↗",
    download_capsule:"نزّل حزمة الدليل",download_receipt:"نزّل سجل الاستنتاج والمصدر",
    compare_title:"إيه اللي اتغير، وإيه اللي نقدر نقوله؟",compare_intro:"الإجابة الواضحة أولًا، مع القيود العلمية المرتبطة بكل دليل.",
    history_heading:"المراجعة أكتر من مجرد",history_heading_accent:"توقيت.",
    history_intro:"شوف نسخ منتجات المصدر القديمة التي أعادها USGS بالفعل، وافحص قيمها، مع حفظ الاستجابة الأصلية. دي تواريخ منتجات،",history_limit:"مش نسخ كاملة قديمة أعيد بناء الحدث منها.",
    history_event:"افحص معرّف حدث رسمي آخر",history_capture:"احفظ تاريخ المنتجات الرسمي",history_capture_note:"الزر بيطلب سجل ComCat الرسمي عند الحاجة. الاستجابات الأصلية تُحفَظ محليًا ولا تُستبدَل ببيانات تجريبية عند الفشل.",
    passport_heading:"كل استنتاج عليه",passport_heading_accent:"عبء إثبات.",passport_intro:"نسخة محددة من منتج المصدر، وثمانية استنتاجات يمكن فحص أدلتها وشروطها وما ينقصها.",
    passport_first:"اقرأ النتيجة الأول.",passport_guidance:"افتح أي استنتاج لتشوف شروطه ومؤشره في JSON والأدلة الناقصة. تغيير قيم منتج المصدر لا يعني وقوع تغير مادي في الزلزال.",
    passport_take:"خُد الاستدلال معاك.",passport_export_note:"ملف ZIP يحتوي استجابة ComCat الأصلية وجواز أدلة، وتوقيع Ed25519 محلي ومفتاحه العلني. التوقيع مش تصديق من USGS.",
    passport_json:"جواز الدليل · JSON",passport_zip:"نزّل جواز الدليل الموقّع ZIP",
    passport_kicker:"محرك الادعاء والدليل · قواعد علمية محلية",passport_next:"عاوز تراجع منتج مصدر حقيقي تاني؟",
    passport_choose_case:"اختار حالة من صفحة تاريخ النسخ",
    impact_eyebrow:"خريطة تأثير الأدلة · شروط وليست علاقات سببية",impact_title:"ما الأدلة اللازمة لكل استنتاج؟",
    impact_intro:"اختار استنتاجًا لتعرف الأدلة التي يعتمد عليها وما الذي ما زال ناقصًا.",
    impact_label:"اختار الاستنتاج",impact_note:"الأسهم تعني شروطًا موثقة للقواعد، ولا تعني سببية زلزالية أو احتمالية أو إثبات هوية الناشر.",
    criticality_eyebrow:"اختبار تحمل الدليل · حالة افتراضية",criticality_title:"إيه اللي يحصل لو دليل واحد اختفى؟",
    criticality_intro:"بنحذف حقلًا من نسخة افتراضية مؤقتة، ونعيد تشغيل القواعد العلمية؛ عشان نعرف هل استنتاج مدعوم هيفقد دعمه.",
    criticality_flag:"محاكاة فقط",criticality_disclosure:"سجل USGS الأصلي لا يتغير. غياب البيانات في الاختبار مش ملاحظة تاريخية أو دليلًا سببيًا أو مصدرًا موقعًا. المقارنة محدودة بثلاثة أنواع من الاستنتاجات.",
    capture_eyebrow:"سجل الالتقاط · النسخة ٢",capture_title:"اعرف البيانات الوصفية المحفوظة فعلًا.",
    passport_verify_note:"تحقق محلي يعمل بدون إنترنت: يعيد فحص البايتات الأصلية والتوقيع وكل استنتاج محسوب.",
    corpus_eyebrow:"متن علمي بمصادر موثقة",corpus_title:"مصادر أصلية. وحدات مختلفة. قياس واضح للأخطاء.",
    corpus_intro:"ملفات USGS محفوظة ومرجع يدوي مثبت وتعدادات لأخطاء المقارنة. ده اختبار تطوير وليس اعتمادًا علميًا خارجيًا.",
    corpus_limit:"نسخ المنتجات داخل الاستجابة الواحدة بيانات مترابطة. صفر اختلاف في مرجع صغير أعده المطوّر مش إثبات دقة عامة أو مراجعة خبراء مستقلة.",
    validation_kicker:"التقييم الخارجي · لقطة الإصدار بتاريخ ٣٠ نوفمبر",validation_title:"إيه اللي اتأكدنا منه فعلًا؟",
    validation_intro:"اختبارات التطوير مهمة، لكن تقييم الدقة المستقل محتاج ملفات مصدر جديدة ومراجعين ما شاركوش في بناء المحرك.",
    validation_saved:"استجابات أحداث محفوظة",validation_saved_detail:"٣ أمثلة لها بصمة محلية؛ من غير سجل HTTP أصلي محفوظ أو توقيع من USGS.",
    validation_recapture:"إعادة التقاط مباشر عبر HTTP لعينة الاستكشاف الثابتة (٢٤ حدثًا)",
    validation_recapture_detail:"٢٤ تطابقًا في محتوى JSON، وصفر تطابق كبايتات خام. الأرشيف الأصلي منفصل؛ مش توقيع من USGS ولا إثبات لدقة المحرك.",
    validation_human:"أحداث راجعها خبراء مستقلون نهائيًا",validation_human_detail:"لسه مفيش تسميات بشرية مستقلة أو قياس دقة قابل للتعميم.",
    validation_method_title:"الحسبة الصحيحة في المرحلة الجاية",
    validation_method_detail:"بعد مراجعين مستقلين ومحكّم ثالث: نحسب الاستنتاجات غير المدعومة داخل كل حدث، ونسبة الأحداث المتأثرة، واتفاق المراجعين كتصنيفات اسمية. من غير مجالات ثقة زائفة لصفوف ادعاءات مترابطة.",
    validation_method_source:"Cohen (1960) · قياس الاتفاق الاسمي ↗",
    verify_kicker:"٠٣ / تحقق بدون إنترنت",verify_title:"افصل الإنترنت. افحص. اتأكد.",verify_intro:"اختار حزمة من جهازك؛ RIVRAQ يفحص التوقيع وبصمات المصدر وهوية الحدث ويعيد الحسابات محليًا.",
    verify_key:"صدّر مفتاح التوقيع العام ↗",verify_select:"اختار حزمة RIVRAQ",verify_zip_hint:"ZIP · حزمة أدلة موقّعة · حتى ١٠ ميجابايت",verify_empty:"ما تمش فحص أي حزمة لسه.",
    verify_tamper:"جرّب رفض ملف تم العبث به",verify_tamper_hint:"اختبار اختياري بحدث خيالي واضح، من غير تغيير سجل زلزال حقيقي أو ملفاتك.",verify_challenge:"شغّل اختبار سلامة البيانات ↗",
    research_title:"للي عاوز التفاصيل",research_intro:"المنهج العلمي والبيانات الأصلية موجودين هنا لما تحتاجهم، بعيد عن الرحلة الرئيسية للمستخدم."
  };
  for (const node of document.querySelectorAll('[data-i18n]')) {
    const key=node.dataset.i18n;
    if (!(key in en)) en[key]=node.textContent;
  }
  // Additional static leaf labels are translated without rewriting their
  // ancestors or replacing interactive descendants, map layers, or code.
  const literalAr={
    'Independent reference examples; changing case never replaces the event in Explore.':'أمثلة مرجعية منفصلة؛ تغيير الحالة هنا لا يستبدل الحدث المعروض في صفحة الاستكشاف.',
    'One earthquake has its own provenance. A separate captured feed tells us what fields are available across observed events — without turning that sample into a worldwide claim.':'للزلزال الواحد سجل مصدره الخاص. وتوضح لقطة تغذية منفصلة الحقول المتاحة عبر الأحداث المرصودة، دون تعميم هذه العينة على العالم.',
    'SAMPLE VALIDATION / EXACT COUNTS, NOT A QUALITY SCORE':'فحوص العينة / أعداد محددة وليست درجة جودة',
    'What survived the source checks?':'ما السجلات التي اجتازت فحوص المصدر؟',
    'Computed directly from the archived feed, with a denominator for every check. This audit does not validate USGS instrumentation or establish global data completeness.':'حسابات مباشرة من التغذية المحفوظة، مع مقام لكل فحص. لا تثبت هذه المراجعة صحة أجهزة USGS أو اكتمال البيانات عالميًا.',
    'EVIDENCE CONTINUITY':'استمرارية الدليل','ORIGINAL BYTES':'الملف الأصلي','LOCAL PROOF':'دليل محلي',
    'EARTH · SOURCE CONTEXT':'الأرض · سياق المصدر','SOURCE RECORD LOADING':'جاري تحميل المصدر',
    'Waiting for captured evidence':'في انتظار بيانات المصدر','REPORTED MAGNITUDE':'القوة المبلّغ عنها',
    'Only observed evidence is displayed':'البيانات المرصودة فقط',
    'REAL COASTLINE · NATURAL EARTH 1:50M':'سواحل حقيقية · Natural Earth 1:50M',
    'SOURCE-AWARE WORKSPACE':'مساحة عمل تستند إلى المصدر','OFFICIAL USGS EVENT ID':'معرّف الحدث لدى USGS',
    'Capture event →':'احفظ الحدث ←','RESUME LOCAL HISTORY':'استرجع السجل المحلي',
    'LOCAL USGS-STYLE GEOJSON':'ملف GeoJSON محلي بتنسيق USGS',
    'We cannot independently authenticate user-imported source content.':'لا يمكننا تأكيد ناشر البيانات التي استوردها المستخدم.',
    'The selected workflow is not the same as a verified data source.':'اختيار طريقة جلب البيانات لا يثبت أصالتها.',
    'OFFLINE COASTLINE':'سواحل بدون إنترنت','PREPARING DETAILED ATLAS':'تجهيز الخريطة التفصيلية',
    'Local engine · live OSM tiles':'محرك محلي · بلاطات OSM من الإنترنت',
    'Scale: estimating…':'حساب مقياس الرسم…','Location marker ≠ shaking footprint':'علامة الموقع ≠ مساحة الاهتزاز',
    'Return to evidence event ↺':'ارجع لحدث الدليل ↺','Raster tile policy ↗':'سياسة بلاطات الخرائط ↗',
    'Map connection details':'تفاصيل اتصال الخريطة','Starting map…':'جارٍ تشغيل الخريطة…',
    'Checking local renderer and geographic tile service.':'فحص محرك العرض وخدمة الخرائط.',
    'OFFLINE COASTLINE · NO TERRAIN OR HAZARD':'سواحل بدون تفاصيل تضاريس أو مخاطر',
    'Offline coastline · no terrain or hazard':'سواحل مبسطة · ليست خريطة تضاريس أو مخاطر',
    'SAVED OFFICIAL-SOURCE DATA':'بيانات مصدر رسمي محفوظة','Loading source data…':'جاري تحميل بيانات المصدر…',
    'Coordinates and values will come from captured bytes.':'الإحداثيات والقيم من ملف المصدر المحفوظ.',
    'DEPTH':'العمق','REVIEW STATUS':'حالة المراجعة','EVENT TIME · UTC':'وقت الحدث · UTC',
    'SOURCE UPDATE · UTC':'تحديث المصدر · UTC','TIME FROM EVENT TO SAVED SOURCE UPDATE':'الفترة بين الحدث وتحديث المصدر المحفوظ',
    'Not a publication delay, prediction, or proof of a revision.':'مش وقت تأخير النشر ولا تنبؤ ولا دليل مراجعة.',
    'Includes original bytes + signed manifest. Signed by your local RIVRAQ key, not USGS.':'تحتوي البايتات الأصلية وبيانًا موقّعًا بمفتاح RIVRAQ المحلي، مش USGS.',
    'OBSERVATION CONTEXT':'سياق الرصد','What the source actually reports.':'ماذا يقول المصدر فعلًا؟',
    'No invented accuracy score or confidence interval.':'بدون اختراع درجة دقة أو مجال ثقة.',
    'STATIONS':'محطات الرصد','Source-reported count':'عدد مُبلَّغ عنه من المصدر','AZIMUTHAL GAP':'الفجوة الزاوية',
    'Degrees, not uncertainty':'بالدرجات · ليست قيمة عدم يقين','TRAVEL-TIME RMS':'متوسط مربع بواقي زمن الانتقال',
    'Seconds, not magnitude error':'بالثواني · مش خطأ القوة','Copy capture reference':'انسخ مرجع المصدر',
    'Measurement method, source & reported uncertainty':'طريقة القياس والمصدر وعدم اليقين المبلَّغ عنه',
    'Show what was provided, what is missing, and why those distinctions matter.':'اعرف المتاح والناقص وليه الفرق مهم.',
    'MAGNITUDE METHOD':'طريقة حساب القوة','MAGNITUDE ERROR':'خطأ تقدير القوة',
    'MAGNITUDE STATIONS':'محطات تقدير القوة','HORIZONTAL ERROR':'الخطأ الأفقي','DEPTH ERROR':'خطأ العمق',
    'NETWORK / CONTRIBUTOR':'الشبكة / الجهة المساهمة','LOCATION SOLUTION SOURCE':'مصدر تقدير الموقع',
    'MAGNITUDE SOLUTION SOURCE':'مصدر تقدير القوة',
    'ARCHIVED USGS OBSERVATIONS / REAL SOURCE BYTES':'رصد محفوظ من USGS / بايتات مصدر حقيقية',
    'Read the evidence at two scales.':'اقرأ الدليل بمستويين.',
    'LOCAL CATALOG SAMPLE':'عينة فهرس محفوظة','unique events in one archived rolling week':'أحداث فريدة في أسبوع أرشيفي واحد',
    '01 / MAGNITUDE DISTRIBUTION':'٠١ / توزيع القوة','02 / METHOD MIX':'٠٢ / تنوّع طرق القياس',
    '03 / DATA COVERAGE':'٠٣ / تغطية البيانات','Method matters':'طريقة القياس مهمة','Missing ≠ zero':'الناقص لا يساوي صفر',
    'OPEN ARCHIVED SOURCE EXPLORER':'افتح مستكشف المصادر المحفوظة',
    'SOURCE PRODUCT':'منتج المصدر','ORIGINAL RESPONSE SHA-256':'بصمة الاستجابة الأصلية SHA-256',
    'RAW DIFF':'اختلاف البايتات','SEMANTIC DIFF':'اختلاف المعنى العلمي',
    'Raw Diff':'اختلاف الملف (Raw Diff)','Semantic Diff':'اختلاف القياسات (Semantic Diff)',
    'Exact original bytes, even whitespace and untracked properties.':'البايتات الأصلية كاملة، حتى المسافات والحقول غير المتتبَّعة.',
    'Declared scientific, method, uncertainty, attribution and review fields.':'حقول القياسات والمنهج وعدم اليقين والمصدر وحالة المراجعة.',
    'Inspect independent fingerprints':'افحص البصمات المستقلة',
    'OBSERVED CHANGE':'التغيّر المرصود','No earlier version captured.':'لم تُحفظ نسخة أقدم كاملة.',
    'EARLIER MAGNITUDE':'القوة السابقة','LATEST MAGNITUDE':'القوة الأخيرة',
    'MAGNITUDE CHANGE':'فرق المقدار','SEISMIC MOMENT ESTIMATE RATIO':'نسبة تقدير العزم الزلزالي',
    'DEPTH DIFFERENCE':'فرق العمق','SURFACE LOCATION SHIFT':'فرق الموقع على السطح',
    'SCIENTIFIC CHANGE PASSPORT':'جواز التغير العلمي','PROOF BOUNDARIES':'حدود الإثبات',
    'NO COMBINED TRUST SCORE':'بدون درجة ثقة مختلقة',
    'Three different questions.':'٣ أسئلة مختلفة.','Three honest answers.':'٣ إجابات صريحة.',
    'Can the record be fingerprinted?':'ممكن نحسب بصمة الملف؟',
    'Who signs an exported capsule?':'مين يوقّع الحزمة المصدّرة؟',
    'Did USGS sign these bytes?':'هل وقّعت USGS على البايتات؟',
    'Genuine ComCat product versions':'نسخ منتجات ComCat حقيقية',
    'THREE PRESERVED REAL-SOURCE CASES':'٣ حالات حقيقية محفوظة',
    'Choose a product lineage':'اختار سلسلة منتجات',
    'PRODUCT CHAINS WITH EARLIER VERSIONS':'سلاسل لها نسخ أقدم','PREVIOUS PRODUCT VERSIONS':'نسخ منتجات سابقة',
    'DISTINCT PRODUCT VERSION OBJECTS':'عدد كائنات نسخ المنتجات الفريدة',
    'SELECT ONE PRODUCT CHAIN':'اختار سلسلة منتج','Inspect its real version timeline':'افحص خط النسخ الحقيقي',
    'Official source query':'استعلام المصدر الرسمي','Download original bytes':'نزّل الاستجابة الأصلية',
    'SUPPORTED':'مثبت','NOT OBSERVED / NOT APPLICABLE':'غير مرصود / لا ينطبق',
    'WITHHELD / INSUFFICIENT':'غير مثبت / دليل غير كافٍ',
    'CURRENT PRODUCT SELECTION':'المنتج المختار الآن','Claim states, not a trust score':'حالات استنتاج مش درجة ثقة',
    'ORIGINAL SOURCE':'المصدر الأصلي','TEST THE RULE':'اختبر القاعدة','HONEST VERDICT':'نتيجة بأمانة',
    'Verify a saved Evidence Passport ZIP':'تحقق من ملف جواز دليل محفوظ ZIP',
    'No passport verified yet.':'لم يتم فحص أي جواز دليل بعد.',
    'Source product lineage · ComCat records':'تاريخ منتجات المصدر · سجلات ComCat',
    'Scientific assumptions and limitations':'الافتراضات والقيود العلمية',
    'Raw provenance and capture details':'مصدر البيانات وتفاصيل الحفظ',
    'Data quality · archived USGS sample':'جودة البيانات · عينة USGS المحفوظة',
    'Evidence gates · which claims are allowed?':'شروط الإثبات · أي استنتاجات مسموحة؟',
    'Reproducibility · source-to-claim method':'إعادة الإنتاج · من المصدر للاستنتاج',
    'Scientific literature & source boundaries':'الأبحاث العلمية وحدود المصدر',
    'Not a warning or hazard service.':'دي مش خدمة إنذار أو تقييم مخاطر.'
  };
  const originalLiteralNodes=new WeakMap();
  function translateLiteralNodes(target) {
    const walker=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
    let node;
    while((node=walker.nextNode())) {
      const container=node.parentElement;
      if(!container||container.closest('[data-i18n],code,pre,script,style,.maplibre-layer,.leaflet-layer'))continue;
      const raw=node.nodeValue||'',trimmed=raw.trim();
      if(target==='ar'&&literalAr[trimmed]) {
        if(!originalLiteralNodes.has(node)) originalLiteralNodes.set(node,raw);
        node.nodeValue=raw.replace(trimmed,literalAr[trimmed]);
      } else if(target==='en'&&originalLiteralNodes.has(node)) {
        const original=originalLiteralNodes.get(node),word=original.trim();
        if(raw.trim()===literalAr[word])node.nodeValue=original;
      }
    }
  }
  let language='en', report=null, passport=null, englishClaim=null,
      pendingMode=document.documentElement.dataset.sourceState || null;
  const arabicClaimTitles = {
    raw_body_integrity:"يمكن حساب بصمة للاستجابة الأصلية",
    same_product_revision:"نسختان محفوظتان من المنتج نفسه",
    tracked_property_revision:"اختلفت خصائص المنتج المتتبَّعة",
    origin_estimate_revision:"تغيّر تقدير مُبلَّغ عنه في منتج أصل الزلزال",
    reconstructed_whole_event_history:"أُعيد بناء حالة كاملة قديمة للحدث",
    statistically_significant_relocation:"تغيّر الموقع ذو دلالة إحصائية",
    upstream_publisher_authentication:"صدّقت USGS رقميًا على هذه الاستجابة",
    linked_product_contents_analysed:"تم تحليل ملفات المنتجات المرتبطة"
  };
  const statusArabic={SUPPORTED:"مثبت",WITHHELD:"غير مثبت",INSUFFICIENT_EVIDENCE:"الأدلة غير كافية",NOT_OBSERVED:"غير مرصود",NOT_APPLICABLE:"لا ينطبق"};
  const checksArabic={
    original_raw_bytes_retained:"الاحتفاظ بالبايتات الأصلية",sha256_matches_retained_bytes:"تطابق بصمة SHA-256 مع الأصل",
    same_source_type_code:"تطابق المصدر والنوع والمعرّف",distinct_reported_update_time:"وقت تحديث مختلف مُبلَّغ عنه",
    adjacent_product_versions_available:"وجود نسختين متتاليتين",tracked_scalar_difference_observed:"رصد تغيّر في القيم المتتبَّعة",
    product_is_origin:"المنتج من نوع تحديد الموقع",prior_same_product_version:"وجود نسخة أقدم من المنتج نفسه",
    tracked_origin_estimate_difference:"رصد اختلاف تقدير أصل الزلزال",archived_complete_prior_event_response:"وجود استجابة كاملة محفوظة لحدث سابق",
    validated_joint_location_covariance_model:"نموذج تغاير مشترك معتمد لأخطاء الموقع",pre_registered_relocation_test:"اختبار انتقال مُعلن مسبقًا",
    upstream_signed_attestation_verified:"توقيع ناشر المصدر تم التحقق منه",referenced_product_content_downloaded:"تم جلب الملفات المرتبطة"
  };
  function explanationAr(claim) {
    const n=claim.explanation.match(/^\d+/)?.[0] || '0';
    switch(claim.id){
      case 'raw_body_integrity':return 'تُعرّف SHA-256 البايتات المحفوظة بدقة، لكنها لا تثبت أن USGS هو الذي نشرها.';
      case 'same_product_revision':return claim.verdict==='SUPPORTED'?'نسخة أقدم للمصدر والنوع والمعرّف نفسه موجودة ضمن استجابة المصدر.':'لم تثبت نسخة أقدم متاحة لهذا الاختيار في الاستجابة المحفوظة.';
      case 'tracked_property_revision':return claim.verdict==='SUPPORTED'?`${n} من خصائص المصدر المتتبَّعة اختلفت (بما فيها الحقول الوصفية) بين النسختين المحفوظتين.`:
        claim.verdict==='NOT_OBSERVED'?'لم يُرصد اختلاف في الخصائص المتتبَّعة بين النسختين؛ قد توجد تغييرات في حقول غير متتبَّعة أو ملفات مرتبطة.':'لا توجد نسخة سابقة مُدرجة تسمح بمقارنة خصائص المنتج المختار.';
      case 'origin_estimate_revision':{
        if(claim.verdict==='NOT_APPLICABLE')return 'المنتج ليس من نوع origin؛ تحديث منتج ShakeMap أو منتج أثر آخر لا يثبت تغييرًا في تقديرات origin.';
        const observed=passport?.observations||{};
        const qualified=observed.reported_qualified_estimate_value_changes;
        const blocked=observed.reported_blocked_estimate_value_changes||[];
        if(claim.verdict==='SUPPORTED')return `${Array.isArray(qualified)?qualified.length:n} حقل مؤهل من تقديرات منتج origin اختلف (قد يكون المقدار أو العمق أو الإحداثيات أو الزمن). هذا اختلاف مُبلَّغ عنه، وليس حركة الزلزال أو دلالة إحصائية.`;
        if(claim.verdict==='NOT_OBSERVED')return 'لم يُرصد اختلاف مؤهل في قيم تقديرات origin القابلة للمقارنة. اختلاف طريقة القياس وحده أو تنسيق الرقم لا يثبت تغير التقدير.';
        if(!passport?.subject?.earlier_included_update_time)return 'لا توجد نسخة أقدم مُدرجة من منتج origin المختار تسمح بالمقارنة.';
        if(blocked.length)return `${blocked.length} فرق في حقول التقدير لم يستوفِ شروط المقارنة بسبب نقص قيمة أو عدم صلاحيتها أو حذف المنتج أو اختلاف طريقة القياس. النسخة السابقة موجودة، لكن الاستنتاج العددي غير مدعوم.`;
        return 'نسختا المنتج موجودتان، لكن شروط مقارنة التقديرات لم تكتمل؛ لا يجوز اعتبار اختلاف الحقول دليلًا علميًا كافيًا.';
      }
      case 'reconstructed_whole_event_history':return 'مجموعة المنتجات المستبدَلة في ComCat ليست استجابة GeoJSON كاملة محفوظة لحالة قديمة للحدث.';
      case 'statistically_significant_relocation':return 'اختلاف الإحداثيات المبلَّغ عنها لا يثبت انتقالًا ماديًا أو دلالة إحصائية.';
      case 'upstream_publisher_authentication':return 'رابط المصدر والبصمة المحلية معلومات عن المنشأ وليسا توقيعًا رقميًا موثقًا من USGS.';
      case 'linked_product_contents_analysed':return 'تم تحليل خصائص GeoJSON المدرجة فقط؛ لم تُنزَّل ملفات ShakeMap أو XML أو الشبكات أو PDF المرتبطة.';
      default:return claim.explanation;
    }
  }
  function claimAr() {
    const gates=(report?.scientific_core_v3 || report?.scientific_core_v2)?.claim_gates || {};
    if(report?.synthetic)return ['دي محاكاة، مش مراجعة حقيقية لزلزال.','النسختان تجريبيتان لاختبار الحسابات والواجهة، ولا يجوز اعتبار التغيّر فيهما صادرًا عن USGS.'];
    if(!report?.comparison)return ['عندنا لقطة مصدر واحدة؛ مفيش مراجعة سابقة كاملة مثبتة.','تقدر تفحص اللقطة الحالية وتتحقق منها. اجمع استجابة أحدث لنفس الحدث للمقارنة بدون اختراع قيم قديمة.'];
    if(gates.measured_estimate_change_observed?.admissible)return ['اتسجل تغيير مُثبت في تقدير المصدر المبلَّغ عنه.','المقارنة بين استجابات أصلية محفوظة. اختلاف التقدير لا يعني أن الزلزال الماضي اتحرك فعليًا.'];
    if(gates.publisher_record_update_observed?.admissible)return ['المصدر اتحدّث، لكن لم يثبت تغيّر عددي متوافق في التقدير.','قد تختلف البيانات الوصفية أو طرق القياس؛ لا يوجد تغيير عددي اجتاز شروط المقارنة العلمية.'];
    return ['يوجد اختلاف في السجلات، لكن المراجعة الرسمية غير مثبتة.','نُظهر اختلاف البايتات والحقول كلًّا على حدة. اختلاف الملفات وحده لا يثبت مراجعة رسمية أو دلالة علمية.'];
  }
  function applyPassport() {
    if(!passport)return;
    const cards=Array.from(document.querySelectorAll('#passport-claims .passport-claim'));
    passport.claims.forEach((claim,i)=>{
      const card=cards[i];if(!card)return;
      const name=card.querySelector('.passport-claim-name strong');
      const verdict=card.querySelector('.passport-verdict');
      const explain=card.querySelector('.passport-claim-body > p:first-child');
      if(name)name.textContent=language==='ar'?(arabicClaimTitles[claim.id]||claim.title):claim.title;
      if(verdict)verdict.textContent=language==='ar'?(statusArabic[claim.verdict]||claim.verdict):claim.verdict.replaceAll('_',' ');
      if(explain)explain.textContent=language==='ar'?explanationAr(claim):claim.explanation;
      card.querySelectorAll('.passport-rule').forEach((row,j)=>{
        const key=Object.keys(claim.required_checks)[j],label=row.querySelector('span:nth-child(2)'),status=row.querySelector('strong');
        if(label)label.textContent=language==='ar'?(checksArabic[key]||key):key.replaceAll('_',' ').replace(/\b\w/g,c=>c.toUpperCase());
        if(status)status.textContent=language==='ar'?(claim.required_checks[key]?'موجود':'غير مثبت'):(claim.required_checks[key]?'PRESENT':'NOT ESTABLISHED');
      });
      const missing=card.querySelector('.passport-missing');
      if(missing&&language==='ar')missing.firstChild.textContent='ما زال مطلوبًا: ';
      if(missing&&language==='en')missing.firstChild.textContent='Still required: ';
      const proof=card.querySelector('.passport-proof-lines > strong');
      if(proof)proof.textContent=language==='ar'?'مراجع دقيقة داخل الاستجابة الأصلية':'Exact original-response references';
    });
    if(language==='ar')$('passport-status').textContent='كل استنتاج محسوب من نفس بايتات المصدر المحفوظة، بدون إضافة درجة ثقة غير مبررة.';
    else $('passport-status').textContent='Claims are computed from the same retained raw source bytes; no unsupported trust score was added.';
  }
  function applyReport() {
    if(!report) {
      if(pendingMode) {
        $('human-verdict').textContent=language==='ar'?'لا يوجد سجل مصدر نشط.':'No source record is active.';
        $('human-reason').textContent=language==='ar'?'اختار سجلًا أو احفظ استجابة مصدر قبل استنتاج أي نتيجة.':'Choose or capture a source record before drawing a conclusion.';
        $('human-event').textContent='—';
        $('human-views').textContent=language==='ar'?'٠ لقطات نشطة':'0 active captures';
        $('human-limit').textContent=language==='ar'?'لم يُقيَّم أي استنتاج':'No claim evaluated';
        $('human-source-state').textContent=language==='ar'?'في انتظار سجل المصدر':'AWAITING SOURCE RECORD';
        $('human-source-state').parentElement.classList.remove('synthetic');
        if(pendingMode==='loading' || pendingMode==='unavailable') {
          const loading=pendingMode==='loading';
          $('human-verdict').textContent=language==='ar'?(loading?'جارٍ تحميل سجل المصدر…':'سجل المصدر غير متاح.'):(loading?'Loading source record…':'Source record unavailable.');
          $('human-reason').textContent=language==='ar'?'لا توجد نتيجة حتى يكتمل تحميل مصدر صالح. أعد المحاولة من صفحة الاستكشاف.':'No conclusion is available until a valid source loads. Retry from Explore.';
          $('human-source-state').textContent=language==='ar'?(loading?'جارٍ التحميل':'المصدر غير متاح'):(loading?'LOADING SOURCE':'SOURCE UNAVAILABLE');
        }
        $('claim-headline').textContent=$('human-verdict').textContent;
        $('claim-summary').textContent=$('human-reason').textContent;
      }
      return;
    }
    const latest=report.snapshots[report.snapshots.length-1];
    const original=englishClaim || {title:'Source-backed status unavailable',detail:'Only observed evidence can be displayed.'};
    const translation=claimAr();
    const title=language==='ar'?translation[0]:original.title;
    const detail=language==='ar'?translation[1]:original.detail;
    $('human-verdict').textContent=title;
    $('human-reason').textContent=detail;
    $('claim-headline').textContent=title;
    $('claim-summary').textContent=detail;
    $('human-event').textContent=`${latest.place || latest.id} · ${latest.id}`;
    $('human-views').textContent=language==='ar'?`${report.snapshots.length} محفوظة`:`${report.snapshots.length} captured`;
    $('human-limit').textContent=language==='ar'?'لا توقيع من الناشر أو دلالة انتقال مؤكدة':'No publisher signature or proven relocation significance';
    const isSaved=latest.provenance==='official-curated';
    const isLive=latest.provenance==='official-api';
    const stateText=language==='ar'?(report.synthetic?'مثال تجريبي · ليس زلزالًا حقيقيًا':isSaved?'استجابة من USGS محفوظة محليًا':isLive?'استجابة عبر USGS API': 'بيانات مستوردة · الأصل غير موثَّق'):
      (report.synthetic?'SIMULATION · NOT A REAL EVENT':isSaved?'SAVED USGS-SOURCE RESPONSE':isLive?'LIVE USGS API RESPONSE':'USER-IMPORTED · ORIGIN NOT VERIFIED');
    $('human-source-state').textContent=stateText;
    $('human-source-state').parentElement.classList.toggle('synthetic',!!report.synthetic);
    const gates=(report.scientific_core_v3 || report.scientific_core_v2)?.claim_gates || {};
    const qualified=gates.publisher_record_update_observed?.admissible;
    const qualifiedMeasured=gates.measured_estimate_change_observed?.admissible;
    const heroSourceAr=report.synthetic?'مثال علمي افتراضي':isSaved?'سجل مصدر USGS محفوظ':isLive?'مصدر USGS مباشر':'ملف مستورد · الأصل غير موثّق';
    const heroSourceEn=report.synthetic?'FICTIONAL RESEARCH EXERCISE':isSaved?'SAVED USGS-SOURCE RECORD':isLive?'USGS API · LIVE SOURCE':'USER IMPORT · ORIGIN UNVERIFIED';
    $('hero-source-kind').textContent=language==='ar'?heroSourceAr:heroSourceEn;
    $('hero-version-count').textContent=language==='ar'?`${report.snapshots.length} لقطة محفوظة`:
      `${report.snapshots.length} captured ${report.snapshots.length===1?'view':'views'}`;
    $('hero-revision-status').textContent=language==='ar'?(report.synthetic?'نسخ محاكاة · ليست تاريخ USGS':
      qualified?(qualifiedMeasured?'تغيّر مُبلّغ عنه في تقدير المصدر':'تحديث المصدر؛ لا تغيّر عددي متوافق مُثبت'):'لا توجد مراجعة حقيقية سابقة كاملة مثبتة'):
      (report.synthetic?'Simulated versions — NOT USGS history':qualified?
        (qualifiedMeasured?'Observed source-estimate update':'Source updated · no qualified numeric revision'):'Earlier real revision not established');
    $('loaded-source-text').textContent=language==='ar'?`${stateText} · ${latest.id}`:
      `DISPLAYING ${report.synthetic?'SIMULATED / NOT A REAL EVENT':isSaved?'REAL USGS SOURCE · SAVED':isLive?'LIVE USGS HTTPS CAPTURE':'USER-IMPORTED / UNVERIFIED'} · ${latest.id}`;
    $('provenance-pill').textContent=language==='ar'?(report.synthetic?'محاكاة · مش حدث حقيقي':isSaved?'بيانات مصدر USGS محفوظة':isLive?'بيانات USGS مباشرة':'ملف مستورد · أصله غير موثّق'):
      (report.synthetic?'SIMULATED / NOT A REAL EVENT':isSaved?'REAL USGS SOURCE · SAVED':isLive?'LIVE USGS HTTPS CAPTURE':'USER-IMPORTED / UNVERIFIED');
    const context=$('context-note')?.querySelector('p');
    if(context)context.textContent=language==='ar'?(report.synthetic?'ده مثال افتراضي فيه نسختان لاختبار التحليل؛ مش حدث زلزالي من USGS.':
      !report.comparison?'عندنا نسخة مصدر واحدة. التغيرات التاريخية والدلالة الإحصائية مجهولة؛ لا نختلقها.':
      'بنقارن القيم المرصودة فقط؛ اختلاف تقدير المصدر لا يعني إن الزلزال القديم تغيّر ماديًا.'):
      (report.synthetic?'This is a synthetic revision exercise, not a USGS earthquake. Two fake versions are intentionally provided to test our analysis.':
        !report.comparison?"One captured source version. Historical changes and statistical significance are unknown — RIVRAQ won't invent them.":
        'Only the observed captured values are compared. A changed scientific estimate does not mean the past event changed physically.');
    $('map-title').textContent=language==='ar'?(report.synthetic?'أرض حقيقية · موضع تجريبي غير حقيقي':'إحداثيات حقيقية من المصدر'):
      (report.synthetic?'Real land · fictional event position':'Real world coordinates');
    const subtitle=language==='ar'?(report.synthetic?'مثال افتراضي بالكامل للاختبار':'بيانات الحدث المُبلَّغ عنها في GeoJSON المحفوظ'):
      (report.synthetic?'A controlled, entirely fictional example':'Reported event information from captured GeoJSON');
    $('event-subtitle').textContent=subtitle;
    if (!document.documentElement.hasAttribute('data-evidence-atlas')) {
      $('map-legend-text').textContent=language==='ar'?(report.synthetic?'علامة تجريبية · ليست بيانات USGS':latest.provenance==='user-provided'?'موقع من ملف استورده المستخدم':'مركز الزلزال المُبلَّغ عنه لدى USGS'):
        (report.synthetic?'Fictional marker · NOT USGS data':latest.provenance==='user-provided'?'User-imported event position':'USGS-reported epicenter');
    }
  }
  function translate(lang) {
    language=lang==='ar'?'ar':'en';
    document.documentElement.lang=language;
    document.documentElement.dir=language==='ar'?'rtl':'ltr';
    for (const node of document.querySelectorAll('[data-i18n]')) {
      const key=node.dataset.i18n;
      if(key in en)node.textContent=language==='ar'?(ar[key]||en[key]):en[key];
    }
    translateLiteralNodes(language);
    const button=$('language-toggle');
    button.setAttribute('aria-pressed',String(language==='ar'));
    button.setAttribute('aria-label',language==='ar'?'Switch interface language to English':'تغيير لغة الواجهة إلى العربية');
    button.textContent=language==='ar'?'◎ English':'◎ العربية';
    const claimSelect=$('impact-claim-select');
    if(claimSelect)claimSelect.setAttribute('aria-label',language==='ar'?'اختار استنتاجًا لفحص أدلته':'Choose a claim to inspect');
    const passportFile=$('passport-file');
    if(passportFile)passportFile.setAttribute('aria-label',language==='ar'?'اختار جواز دليل موقّعًا للفحص':'Select a signed RIVRAQ Evidence Passport ZIP');
    document.title=language==='ar'?'RIVRAQ — الدليل يستمر حتى بدون إنترنت':'RIVRAQ — Evidence Survives the Disconnect';
    const verify=$('verification-result');
    if (verify && ['No capsule checked yet.','ما تمش فحص أي حزمة لسه.'].includes(verify.textContent))
      verify.textContent=language==='ar'?ar.verify_empty: 'No capsule checked yet.';
    const mapNote=$('map-loading-note');
    if (mapNote && [en.map_loading_note,ar.map_loading_note].includes(mapNote.textContent))
      mapNote.textContent=language==='ar'?ar.map_loading_note:en.map_loading_note;
    applyReport();applyPassport();
    window.RivraqEvidenceV2?.renderLanguage();
    window.RivraqClaimReplay?.renderLanguage?.();
    try {localStorage.setItem('rivraq-ui-language',language);} catch {};
    // Re-measure the map after a direction switch without changing coordinates.
    if (typeof window.RivraqAtlas?.resize==='function') window.RivraqAtlas.resize();
    window.RivraqPages?.refresh?.();
  }
  $('language-toggle').addEventListener('click',()=>translate(language==='en'?'ar':'en'));
  window.RivraqHuman={
    renderReport(value){
      report=value;
      pendingMode=null;
      englishClaim={title:$('claim-headline').textContent,detail:$('claim-summary').textContent};
      applyReport();
    },
    clearReport(mode){report=null;englishClaim=null;pendingMode=mode;applyReport();},
    renderPassport(value){passport=value;applyPassport();},
    setLanguage:translate,
    getLanguage:()=>language
  };
  let savedLanguage='en';
  try {savedLanguage=localStorage.getItem('rivraq-ui-language')||'en';} catch {}
  translate(savedLanguage);
})();
