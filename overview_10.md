---

## File 1: `src/glossary/glossary_ur.py`

```python
# src/glossary/glossary_ur.py
# اردو — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "تعمیل", "definition": "قابل اطلاق قانون، قواعد اور پالیسی کی پیروی۔", "source": "ہماری تعریف"},
    "NORM": {"term": "معیار", "definition": "قانون، قاعدہ، پالیسی، معیار، معاہدہ — وہ اکائی جس کی پابندی ضروری ہے۔", "source": "ہماری تعریف"},
    "JURISDICTION": {"term": "دائرہ اختیار", "definition": "کس ملک / علاقے کا قانون لاگو ہوتا ہے۔ RU / EU / US / GLOBAL۔", "source": "ہماری تعریف"},
    "ANALYSIS_DEPTH": {"term": "تجزیے کی گہرائی", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT۔ زیادہ غیر یقینی = گہرا تجزیہ۔", "source": "ہمارا نظام"},
    "INFO_STATUS": {"term": "معلومات کی حالت", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED۔ کیا فیصلے کے لیے کافی ہے؟", "source": "ہمارا نظام"},
    "FACT_CHECK": {"term": "حقائق کی جانچ", "definition": "قابل تولید ثبوت سے قابل جانچ دعوے کو ریٹ کریں۔ کبھی پورا پیراگراف ریٹ نہ کریں۔", "source": "IFCN"},
    "VERDICT": {"term": "فیصلہ", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED۔ ClaimReview 1-5۔", "source": "ClaimReview"},
    "EVIDENCE": {"term": "ثبوت", "definition": "بنیادی > ثانوی > ثالثی۔ عین اقتباس، خلاصہ نہیں۔", "source": "IFCN"},
    "TRIANGULATION": {"term": "مثلثی تصدیق", "definition": "کم از کم 2 آزاد ذرائع، مختلف طریقے، محرکات، نقطہ نظر سے۔", "source": "OSINT"},
    "UNCERTAINTY": {"term": "غیر یقینی", "definition": "ہر تخمینہ = قدر + حد + اعتماد + کیوں نہیں جانتے۔", "source": "ہمارا نظام"},
    "SOURCE_CREDIBILITY": {"term": "ماخذ کی ساکھ", "definition": "فی ماخذ اسکور: ٹریک ریکارڈ، محرک، طریقہ، آزادی۔", "source": "ہمارا نظام"},
    "KNOWN_KNOWN": {"term": "معلوم معلوم", "definition": "ہم جانتے ہیں کہ ہم جانتے ہیں۔ اثر کی تصدیق ہو گئی۔", "source": "رمسفیلڈ میٹرکس"},
    "KNOWN_UNKNOWN": {"term": "معلوم نامعلوم", "definition": "ہم جانتے ہیں کہ ہم نہیں جانتے۔ ٹھوس سوال، کوئی جواب نہیں۔", "source": "رمسفیلڈ میٹرکس"},
    "UNKNOWN_KNOWN": {"term": "نامعلوم معلوم", "definition": "ہم نہیں جانتے کہ ہم جانتے ہیں۔ علم تنظیم میں ہے، ابھی ہم تک نہیں پہنچا۔", "source": "رمسفیلڈ میٹرکس"},
    "UNKNOWN_UNKNOWN": {"term": "نامعلوم نامعلوم", "definition": "ہم نہیں جانتے کہ ہم نہیں جانتے۔ اندھا نقطہ۔", "source": "رمسفیلڈ میٹرکس"},
    "EMERGENT": {"term": "ابھرتا ہوا", "definition": "حصوں کے تعامل کا نتیجہ، ایک حصے سے پیش گوئی ممکن نہیں۔", "source": "ہمارا نظام"},
    "RISK": {"term": "خطرہ", "definition": "مقاصد پر غیر یقینی کا اثر۔ خطرہ = امکان × شدت۔", "source": "ISO 31000"},
    "HARM": {"term": "نقصان", "definition": "ٹھوس نقصان: مالی، رازداری، حفاظت، قانونی، ساکھ۔", "source": "ہمارا نظام"},
    "SEVERITY": {"term": "شدت", "definition": "نقصان ہو تو کتنا برا: 1-5۔", "source": "ہمارا نظام"},
    "LIKELIHOOD": {"term": "امکان", "definition": "ہونے کا امکان۔", "source": "ISO 31000"},
    "MITIGATION": {"term": "تخفیف", "definition": "خطرہ کم کریں / ختم کریں / منتقل کریں / پتہ لگائیں۔", "source": "ہمارا نظام"},
    "REVERSIBILITY": {"term": "واپسی", "definition": "کیا نقصان واپس لیا جا سکتا ہے؟ مکمل / جزوی / ناقابل واپسی۔", "source": "ہمارا نظام"},
    "HAZARD_SOURCE": {"term": "خطرے کا ماخذ", "definition": "وہ چیز جو نقصان پہنچا سکتی ہے: انسان، ٹیکنالوجی، ڈیٹا، عمل، بیرونی، ساخت، معلومات۔", "source": "ہمارا نظام"},
    "HARM_CHAIN": {"term": "نقصان کی زنجیر", "definition": "ماخذ → محرک → راستہ → کمزوری → نقصان۔", "source": "ہمارا نظام"},
    "BREAKPOINT": {"term": "ٹوٹنے کا نقطہ", "definition": "زنجیر کو سب سے سستے کہاں توڑیں: ماخذ / محرک / راستہ / کمزوری۔", "source": "ہمارا نظام"},
    "CASCADE": {"term": "جھرنا", "definition": "ایک نقصان دوسرے کو کھینچتا ہے۔ نمائش: براہ راست / بالواسطہ / جمع / جھرنا۔", "source": "ہمارا نظام"},
    "BASE_RATE": {"term": "بنیادی شرح", "definition": "ثبوت سے پہلے کا امکان۔ عام طور پر یہ کتنی بار ہوتا ہے؟", "source": "بیز"},
    "BAYES_THEOREM": {"term": "بیز کا قضیہ", "definition": "پیشین → ثبوت → پسین۔ P(A|B) = P(B|A) × P(A) / P(B)۔", "source": "بیز"},
    "EXPECTED_VALUE": {"term": "متوقع قدر", "definition": "P × قدر۔ فیصلہ «P بڑا ہے» نہیں، «فائدہ > نقصان؟» ہے۔", "source": "ہمارا نظام"},
    "EXPECTED_LOSS": {"term": "متوقع نقصان", "definition": "P × اثر۔", "source": "ہمارا نظام"},
    "OPTIMISM_BIAS": {"term": "رجائیت کا تعصب", "definition": "خیال کا مالک P(کامیابی) کو حقیقت سے زیادہ آنکتا ہے۔ LR=0.7 سے کیلیبریٹ کریں۔", "source": "ہمارا نظام، N7"},
    "CRIMINAL_LIABILITY": {"term": "فوجداری ذمہ داری", "definition": "ریاست بمقابلہ شخص، سزا، جرم کے عناصر ضروری۔", "source": "ہماری تعریف"},
    "CIVIL_LIABILITY": {"term": "دیوانی ذمہ داری", "definition": "متاثرہ بمقابلہ شخص، معاوضہ / نقصانات۔", "source": "ہماری تعریف"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "ممنوعہ عمل / غفلت۔ عنصر C1-act۔", "source": "فوجداری قانون"},
    "MENS_REA": {"term": "Mens Rea", "definition": "ذہنی حالت: ارادی / غفلت / بے احتیاطی۔", "source": "فوجداری قانون"},
    "CAUSATION": {"term": "سببیت", "definition": "میرے عمل نے نقصان پہنچایا۔ براہ راست سببی ربط۔", "source": "ہماری تعریف"},
    "FORESEEABILITY": {"term": "پیش بینی", "definition": "کیا معقول شخص کے لیے نقصان پیش بینی کے قابل تھا؟", "source": "ہماری تعریف، V5"},
    "DUTY": {"term": "فرض", "definition": "قانون، معاہدہ، کردار سے متاثرہ کے تئیں فرض تھا؟", "source": "ہماری تعریف، V1"},
    "CONTACT_PLAN": {"term": "رابطہ منصوبہ", "definition": "کس سے رابطہ کریں، کس ترتیب میں۔ MUST / SHOULD / OPTIONAL / DEFER / DO_NOT۔", "source": "ہمارا نظام"},
    "DECISION_MAKER": {"term": "فیصلہ ساز", "definition": "ان کے بغیر ہم عمل نہیں کر سکتے۔", "source": "ہمارا نظام"},
    "MEDIATOR": {"term": "ثالث", "definition": "تنازع میں غیر جانبدار ثالث۔ تنازع میں براہ راست بات خطرناک ہے۔", "source": "ہمارا نظام"},
    "REFERRAL": {"term": "حوالہ", "definition": "مقدمہ ایجنسی کو بھیجا گیا، فوری نوعیت، کیا منتقل کریں۔ EMERGENCY / URGENT / SOON / ROUTINE۔", "source": "ہمارا نظام"},
    "MANDATORY": {"term": "لازمی", "definition": "ضرور بھیجیں، اکیلے حل نہیں کر سکتے۔ انسان کو تصدیق کرنی چاہیے۔", "source": "ہمارا نظام"},
    "ADVERSARIAL": {"term": "مخالفانہ", "definition": "اپنے ہی نتیجے کو توڑنے کی کوشش کریں۔ بالکل 3 جوابی دلائل۔", "source": "ہمارا نظام"},
    "BIAS": {"term": "تعصب", "definition": "جانچنے والے کی جانچ کریں۔ انتخاب / ماخذ / دائرہ اختیار / تصدیق / رجائیت۔", "source": "ہمارا نظام"},
    "HUMAN_IN_LOOP": {"term": "لوپ میں انسان", "definition": "کیا انسان کو سنبھالنا چاہیے؟ AUTO / HUMAN_REVIEW / STOP۔", "source": "ہمارا نظام"},
    "EXPLAINABILITY": {"term": "وضاحت", "definition": "کیا انسان اسے 1 پیراگراف میں سمجھ سکتا ہے؟ اگر نہیں — زنجیر ٹوٹی ہے۔", "source": "ہمارا نظام"},
    "AUDIT": {"term": "آڈٹ", "definition": "ناقابل تبدیل لاگ۔ کبھی اوور رائٹ نہ کریں۔", "source": "ہمارا نظام"},
    "PRECEDENT": {"term": "نظیر", "definition": "ماضی کے مقدمات سے ہم نے کیا سیکھا؟ تاریخ سے حقیقی بنیادی شرح۔", "source": "ہمارا نظام"},
    "SCENARIO": {"term": "منظرنامہ", "definition": "اگر ہم غلط ہوں تو؟ عمل+درست / عمل+غلط / عمل نہیں+غلط۔", "source": "ہمارا نظام"},
    "FALSE_POSITIVE": {"term": "غلط مثبت", "definition": "ہم نے عمل کیا، لیکن فیصلہ FALSE تھا۔ ساکھ کا نقصان، قانونی خطرہ۔", "source": "ہمارا نظام"},
    "FALSE_NEGATIVE": {"term": "غلط منفی", "definition": "ہم نے عمل نہیں کیا، لیکن فیصلہ TRUE تھا۔ نقصان ہوا۔", "source": "ہمارا نظام"},
}
```

---

## File 2: `src/glossary/glossary_bn.py`

```python
# src/glossary/glossary_bn.py
# বাংলা — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "সম্মতি", "definition": "প্রযোজ্য আইন, নিয়ম, নীতি মেনে চলা।", "source": "আমাদের সংজ্ঞা"},
    "NORM": {"term": "নিয়ম", "definition": "আইন, নিয়ম, নীতি, মান, চুক্তি — মেনে চলার একক।", "source": "আমাদের সংজ্ঞা"},
    "JURISDICTION": {"term": "এখতিয়ার", "definition": "কোন দেশ / অঞ্চলের আইন প্রযোজ্য। RU / EU / US / GLOBAL।", "source": "আমাদের সংজ্ঞা"},
    "ANALYSIS_DEPTH": {"term": "বিশ্লেষণের গভীরতা", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT। বেশি অনিশ্চয়তা = গভীর বিশ্লেষণ।", "source": "আমাদের সিস্টেম"},
    "INFO_STATUS": {"term": "তথ্যের অবস্থা", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED। সিদ্ধান্তের জন্য যথেষ্ট কি?", "source": "আমাদের সিস্টেম"},
    "FACT_CHECK": {"term": "তথ্য যাচাই", "definition": "পুনরুৎপাদনযোগ্য প্রমাণ দিয়ে যাচাইযোগ্য দাবিকে রেট করুন। কখনো অনুচ্ছেদ রেট করবেন না।", "source": "IFCN"},
    "VERDICT": {"term": "রায়", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED। ClaimReview 1-5।", "source": "ClaimReview"},
    "EVIDENCE": {"term": "প্রমাণ", "definition": "প্রাথমিক > মাধ্যমিক > তৃতীয়। সঠিক উদ্ধৃতি, সারাংশ নয়।", "source": "IFCN"},
    "TRIANGULATION": {"term": "ত্রিভুজীকরণ", "definition": "কমপক্ষে 2টি স্বতন্ত্র উৎস, ভিন্ন পদ্ধতি, প্রণোদনা, দৃষ্টিভঙ্গি থেকে।", "source": "OSINT"},
    "UNCERTAINTY": {"term": "অনিশ্চয়তা", "definition": "প্রতিটি অনুমান = মান + পরিসর + আস্থা + কেন জানি না।", "source": "আমাদের সিস্টেম"},
    "SOURCE_CREDIBILITY": {"term": "উৎসের বিশ্বাসযোগ্যতা", "definition": "প্রতি উৎসে স্কোর: ট্র্যাক রেকর্ড, প্রণোদনা, পদ্ধতি, স্বাধীনতা।", "source": "আমাদের সিস্টেম"},
    "KNOWN_KNOWN": {"term": "জানা জানা", "definition": "আমরা জানি যে আমরা জানি। প্রভাব যাচাই করা হয়েছে।", "source": "রামসফেল্ড ম্যাট্রিক্স"},
    "KNOWN_UNKNOWN": {"term": "জানা অজানা", "definition": "আমরা জানি যে আমরা জানি না। সুনির্দিষ্ট প্রশ্ন, কোনো উত্তর নেই।", "source": "রামসফেল্ড ম্যাট্রিক্স"},
    "UNKNOWN_KNOWN": {"term": "অজানা জানা", "definition": "আমরা জানি না যে আমরা জানি। জ্ঞান সংস্থায় আছে, এখনো আমাদের কাছে আসেনি।", "source": "রামসফেল্ড ম্যাট্রিক্স"},
    "UNKNOWN_UNKNOWN": {"term": "অজানা অজানা", "definition": "আমরা জানি না যে আমরা জানি না। অন্ধ দাগ।", "source": "রামসফেল্ড ম্যাট্রিক্স"},
    "EMERGENT": {"term": "উদ্ভূত", "definition": "অংশগুলির মিথস্ক্রিয়ার ফলাফল, একটি অংশ থেকে অনুমানযোগ্য নয়।", "source": "আমাদের সিস্টেম"},
    "RISK": {"term": "ঝুঁকি", "definition": "লক্ষ্যের উপর অনিশ্চয়তার প্রভাব। ঝুঁকি = সম্ভাবনা × তীব্রতা।", "source": "ISO 31000"},
    "HARM": {"term": "ক্ষতি", "definition": "সুনির্দিষ্ট ক্ষতি: আর্থিক, গোপনীয়তা, নিরাপত্তা, আইনি, খ্যাতি।", "source": "আমাদের সিস্টেম"},
    "SEVERITY": {"term": "তীব্রতা", "definition": "ক্ষতি হলে কতটা খারাপ: 1-5।", "source": "আমাদের সিস্টেম"},
    "LIKELIHOOD": {"term": "সম্ভাবনা", "definition": "ঘটার সম্ভাবনা।", "source": "ISO 31000"},
    "MITIGATION": {"term": "প্রশমন", "definition": "ঝুঁকি কমান / দূর করুন / স্থানান্তর করুন / শনাক্ত করুন।", "source": "আমাদের সিস্টেম"},
    "REVERSIBILITY": {"term": "প্রত্যাবর্তনযোগ্যতা", "definition": "ক্ষতি কি পূর্বাবস্থায় ফেরানো যায়? সম্পূর্ণ / আংশিক / অপরিবর্তনীয়।", "source": "আমাদের সিস্টেম"},
    "HAZARD_SOURCE": {"term": "বিপদের উৎস", "definition": "যা ক্ষতি করতে পারে: মানুষ, প্রযুক্তি, ডেটা, প্রক্রিয়া, বাহ্যিক, কাঠামো, তথ্য।", "source": "আমাদের সিস্টেম"},
    "HARM_CHAIN": {"term": "ক্ষতির শৃঙ্খল", "definition": "উৎস → ট্রিগার → পথ → দুর্বলতা → ক্ষতি।", "source": "আমাদের সিস্টেম"},
    "BREAKPOINT": {"term": "ব্রেকপয়েন্ট", "definition": "শৃঙ্খল কোথায় সবচেয়ে সস্তায় ভাঙবেন: উৎস / ট্রিগার / পথ / দুর্বলতা।", "source": "আমাদের সিস্টেম"},
    "CASCADE": {"term": "ক্যাসকেড", "definition": "একটি ক্ষতি আরেকটি টানে। এক্সপোজার: প্রত্যক্ষ / পরোক্ষ / সঞ্চয়ী / ক্যাসকেড।", "source": "আমাদের সিস্টেম"},
    "BASE_RATE": {"term": "ভিত্তি হার", "definition": "প্রমাণের আগে সম্ভাবনা। সাধারণত এটি কত ঘন ঘন ঘটে?", "source": "বেইস"},
    "BAYES_THEOREM": {"term": "বেইসের উপপাদ্য", "definition": "পূর্ব → প্রমাণ → পরবর্তী। P(A|B) = P(B|A) × P(A) / P(B)।", "source": "বেইস"},
    "EXPECTED_VALUE": {"term": "প্রত্যাশিত মান", "definition": "P × মান। সিদ্ধান্ত «P বড়» নয়, «লাভ > ক্ষতি?»।", "source": "আমাদের সিস্টেম"},
    "EXPECTED_LOSS": {"term": "প্রত্যাশিত ক্ষতি", "definition": "P × প্রভাব।", "source": "আমাদের সিস্টেম"},
    "OPTIMISM_BIAS": {"term": "আশাবাদ পক্ষপাত", "definition": "ধারণার মালিক P(সাফল্য)কে বাস্তবের চেয়ে বেশি মূল্যায়ন করেন। LR=0.7 দিয়ে ক্যালিব্রেট করুন।", "source": "আমাদের সিস্টেম, N7"},
    "CRIMINAL_LIABILITY": {"term": "ফৌজদারি দায়", "definition": "রাষ্ট্র বনাম ব্যক্তি, শাস্তি, অপরাধের উপাদান প্রয়োজন।", "source": "আমাদের সংজ্ঞা"},
    "CIVIL_LIABILITY": {"term": "দেওয়ানি দায়", "definition": "ভুক্তভোগী বনাম ব্যক্তি, ক্ষতিপূরণ / ক্ষতি।", "source": "আমাদের সংজ্ঞা"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "নিষিদ্ধ কাজ / নিষ্ক্রিয়তা। উপাদান C1-act।", "source": "ফৌজদারি আইন"},
    "MENS_REA": {"term": "Mens Rea", "definition": "মানসিক অবস্থা: ইচ্ছাকৃত / অবহেলা / বেপরোয়া।", "source": "ফৌজদারি আইন"},
    "CAUSATION": {"term": "কার্যকারণ", "definition": "আমার কাজ ক্ষতি এনেছে। সরাসরি কার্যকারণ সংযোগ।", "source": "আমাদের সংজ্ঞা"},
    "FORESEEABILITY": {"term": "পূর্বানুমানযোগ্যতা", "definition": "একজন যুক্তিসঙ্গত ব্যক্তির কাছে ক্ষতি কি পূর্বানুমেয় ছিল?", "source": "আমাদের সংজ্ঞা, V5"},
    "DUTY": {"term": "দায়িত্ব", "definition": "আইন, চুক্তি, ভূমিকা অনুযায়ী ভুক্তভোগীর প্রতি দায়িত্ব ছিল কি?", "source": "আমাদের সংজ্ঞা, V1"},
    "CONTACT_PLAN": {"term": "যোগাযোগ পরিকল্পনা", "definition": "কার সাথে, কোন ক্রমে যোগাযোগ করবেন। MUST / SHOULD / OPTIONAL / DEFER / DO_NOT।", "source": "আমাদের সিস্টেম"},
    "DECISION_MAKER": {"term": "সিদ্ধান্ত গ্রহণকারী", "definition": "তাদের ছাড়া আমরা কাজ করতে পারি না।", "source": "আমাদের সিস্টেম"},
    "MEDIATOR": {"term": "মধ্যস্থতাকারী", "definition": "বিরোধে নিরপেক্ষ মধ্যস্থতাকারী। বিরোধে সরাসরি কথা বিপজ্জনক।", "source": "আমাদের সিস্টেম"},
    "REFERRAL": {"term": "রেফারেল", "definition": "মামলা সংস্থায় পাঠানো হয়েছে, জরুরি, কী স্থানান্তর করবেন। EMERGENCY / URGENT / SOON / ROUTINE।", "source": "আমাদের সিস্টেম"},
    "MANDATORY": {"term": "বাধ্যতামূলক", "definition": "অবশ্যই পাঠাতে হবে, একা সমাধান করতে পারব না। মানুষকে নিশ্চিত করতে হবে।", "source": "আমাদের সিস্টেম"},
    "ADVERSARIAL": {"term": "প্রতিকূল", "definition": "নিজের সিদ্ধান্ত ভাঙার চেষ্টা করুন। ঠিক 3টি পাল্টা যুক্তি।", "source": "আমাদের সিস্টেম"},
    "BIAS": {"term": "পক্ষপাত", "definition": "পরীক্ষককে পরীক্ষা করুন। নির্বাচন / উৎস / এখতিয়ার / নিশ্চিতকরণ / আশাবাদ।", "source": "আমাদের সিস্টেম"},
    "HUMAN_IN_LOOP": {"term": "লুপে মানুষ", "definition": "মানুষের কি দায়িত্ব নেওয়া উচিত? AUTO / HUMAN_REVIEW / STOP।", "source": "আমাদের সিস্টেম"},
    "EXPLAINABILITY": {"term": "ব্যাখ্যাযোগ্যতা", "definition": "মানুষ কি এটি 1 অনুচ্ছেদে বুঝতে পারে? না হলে — শৃঙ্খল ভাঙা।", "source": "আমাদের সিস্টেম"},
    "AUDIT": {"term": "অডিট", "definition": "অপরিবর্তনীয় লগ। কখনো ওভাররাইট করবেন না।", "source": "আমাদের সিস্টেম"},
    "PRECEDENT": {"term": "নজির", "definition": "অতীতের মামলা থেকে আমরা কী শিখেছি? ইতিহাস থেকে প্রকৃত ভিত্তি হার।", "source": "আমাদের সিস্টেম"},
    "SCENARIO": {"term": "পরিস্থিতি", "definition": "আমরা ভুল হলে? কাজ+সঠিক / কাজ+ভুল / কাজ না+ভুল।", "source": "আমাদের সিস্টেম"},
    "FALSE_POSITIVE": {"term": "মিথ্যা ইতিবাচক", "definition": "আমরা কাজ করেছি, কিন্তু রায় FALSE ছিল। খ্যাতির ক্ষতি, আইনি ঝুঁকি।", "source": "আমাদের সিস্টেম"},
    "FALSE_NEGATIVE": {"term": "মিথ্যা নেতিবাচক", "definition": "আমরা কাজ করিনি, কিন্তু রায় TRUE ছিল। ক্ষতি হয়েছে।", "source": "আমাদের সিস্টেম"},
}
```

---

## File 3: `src/glossary/glossary_ta.py`

```python
# src/glossary/glossary_ta.py
# தமிழ் — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "இணக்கம்", "definition": "பொருந்தும் சட்டம், விதிகள், கொள்கையைப் பின்பற்றுதல்.", "source": "எங்கள் வரையறை"},
    "NORM": {"term": "விதிமுறை", "definition": "சட்டம், விதி, கொள்கை, தரநிலை, ஒப்பந்தம் — பின்பற்ற வேண்டிய அலகு.", "source": "எங்கள் வரையறை"},
    "JURISDICTION": {"term": "அதிகார வரம்பு", "definition": "எந்த நாடு / பகுதியின் சட்டம் பொருந்தும். RU / EU / US / GLOBAL.", "source": "எங்கள் வரையறை"},
    "ANALYSIS_DEPTH": {"term": "பகுப்பாய்வு ஆழம்", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. அதிக நிச்சயமின்மை = ஆழமான பகுப்பாய்வு.", "source": "எங்கள் அமைப்பு"},
    "INFO_STATUS": {"term": "தகவல் நிலை", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. முடிவு செய்ய போதுமானதா?", "source": "எங்கள் அமைப்பு"},
    "FACT_CHECK": {"term": "உண்மை சரிபார்ப்பு", "definition": "மீண்டும் உருவாக்கக்கூடிய ஆதாரத்துடன் சரிபார்க்கக்கூடிய கூற்றை மதிப்பிடுக. ஒரு பத்தியை மதிப்பிடாதீர்கள்.", "source": "IFCN"},
    "VERDICT": {"term": "தீர்ப்பு", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "ஆதாரம்", "definition": "முதன்மை > இரண்டாம் நிலை > மூன்றாம் நிலை. சரியான மேற்கோள், சுருக்கம் அல்ல.", "source": "IFCN"},
    "TRIANGULATION": {"term": "முக்கோணமாக்கல்", "definition": "குறைந்தது 2 சுதந்திர மூலங்கள், வெவ்வேறு முறைகள், ஊக்கங்கள், பார்வைகளுடன்.", "source": "OSINT"},
    "UNCERTAINTY": {"term": "நிச்சயமின்மை", "definition": "ஒவ்வொரு மதிப்பீடும் = மதிப்பு + வரம்பு + நம்பிக்கை + ஏன் தெரியாது.", "source": "எங்கள் அமைப்பு"},
    "SOURCE_CREDIBILITY": {"term": "மூல நம்பகத்தன்மை", "definition": "ஒவ்வொரு மூலத்திற்கும் மதிப்பெண்: பதிவு, ஊக்கம், முறை, சுதந்திரம்.", "source": "எங்கள் அமைப்பு"},
    "KNOWN_KNOWN": {"term": "அறியப்பட்ட அறியப்பட்டது", "definition": "நமக்குத் தெரியும் என்று நமக்குத் தெரியும். தாக்கம் சரிபார்க்கப்பட்டது.", "source": "ரம்ஸ்ஃபெல்ட் மேட்ரிக்ஸ்"},
    "KNOWN_UNKNOWN": {"term": "அறியப்பட்ட அறியாதது", "definition": "நமக்குத் தெரியாது என்று நமக்குத் தெரியும். குறிப்பிட்ட கேள்வி, பதில் இல்லை.", "source": "ரம்ஸ்ஃபெல்ட் மேட்ரிக்ஸ்"},
    "UNKNOWN_KNOWN": {"term": "அறியாத அறியப்பட்டது", "definition": "நமக்குத் தெரியும் என்று நமக்குத் தெரியாது. அறிவு அமைப்பில் உள்ளது, இன்னும் நம்மிடம் வரவில்லை.", "source": "ரம்ஸ்ஃபெல்ட் மேட்ரிக்ஸ்"},
    "UNKNOWN_UNKNOWN": {"term": "அறியாத அறியாதது", "definition": "நமக்குத் தெரியாது என்று நமக்குத் தெரியாது. குருட்டுப் புள்ளி.", "source": "ரம்ஸ்ஃபெல்ட் மேட்ரிக்ஸ்"},
    "EMERGENT": {"term": "வெளிப்படும்", "definition": "பகுதிகளின் தொடர்பின் விளைவு, ஒரு பகுதியிலிருந்து கணிக்க முடியாது.", "source": "எங்கள் அமைப்பு"},
    "RISK": {"term": "ஆபத்து", "definition": "இலக்குகளில் நிச்சயமின்மையின் விளைவு. ஆபத்து = நிகழ்தகவு × தீவிரம்.", "source": "ISO 31000"},
    "HARM": {"term": "தீங்கு", "definition": "குறிப்பிட்ட சேதம்: நிதி, தனியுரிமை, பாதுகாப்பு, சட்டம், நற்பெயர்.", "source": "எங்கள் அமைப்பு"},
    "SEVERITY": {"term": "தீவிரம்", "definition": "தீங்கு நடந்தால் எவ்வளவு மோசம்: 1-5.", "source": "எங்கள் அமைப்பு"},
    "LIKELIHOOD": {"term": "நிகழ்தகவு", "definition": "நடக்கும் வாய்ப்பு.", "source": "ISO 31000"},
    "MITIGATION": {"term": "தணிப்பு", "definition": "ஆபத்தைக் குறை / நீக்கு / மாற்று / கண்டறி.", "source": "எங்கள் அமைப்பு"},
    "REVERSIBILITY": {"term": "மீள்தன்மை", "definition": "தீங்கைத் திரும்பப் பெற முடியுமா? முழுமையாக / ஓரளவு / மீளமுடியாது.", "source": "எங்கள் அமைப்பு"},
    "HAZARD_SOURCE": {"term": "ஆபத்து மூலம்", "definition": "தீங்கு விளைவிக்கக்கூடியது: மனிதன், தொழில்நுட்பம், தரவு, செயல்முறை, வெளிப்புறம், கட்டமைப்பு, தகவல்.", "source": "எங்கள் அமைப்பு"},
    "HARM_CHAIN": {"term": "தீங்கு சங்கிலி", "definition": "மூலம் → தூண்டுதல் → பாதை → பாதிப்பு → தீங்கு.", "source": "எங்கள் அமைப்பு"},
    "BREAKPOINT": {"term": "முறிவுப் புள்ளி", "definition": "சங்கிலியை மலிவாக எங்கே உடைப்பது: மூலம் / தூண்டுதல் / பாதை / பாதிப்பு.", "source": "எங்கள் அமைப்பு"},
    "CASCADE": {"term": "அடுக்கு", "definition": "ஒரு தீங்கு மற்றொன்றை இழுக்கிறது. வெளிப்பாடு: நேரடி / மறைமுக / குவிப்பு / அடுக்கு.", "source": "எங்கள் அமைப்பு"},
    "BASE_RATE": {"term": "அடிப்படை விகிதம்", "definition": "ஆதாரத்திற்கு முன் நிகழ்தகவு. பொதுவாக இது எவ்வளவு அடிக்கடி நடக்கிறது?", "source": "பேயஸ்"},
    "BAYES_THEOREM": {"term": "பேயஸ் தேற்றம்", "definition": "முன் → ஆதாரம் → பின். P(A|B) = P(B|A) × P(A) / P(B).", "source": "பேயஸ்"},
    "EXPECTED_VALUE": {"term": "எதிர்பார்க்கப்படும் மதிப்பு", "definition": "P × மதிப்பு. முடிவு «P பெரியது» அல்ல, «நன்மை > இழப்பா?»", "source": "எங்கள் அமைப்பு"},
    "EXPECTED_LOSS": {"term": "எதிர்பார்க்கப்படும் இழப்பு", "definition": "P × தாக்கம்.", "source": "எங்கள் அமைப்பு"},
    "OPTIMISM_BIAS": {"term": "நம்பிக்கை சார்பு", "definition": "யோசனையின் உரிமையாளர் P(வெற்றி)யை உண்மையை விட அதிகமாக மதிப்பிடுகிறார். LR=0.7 உடன் அளவிடுக.", "source": "எங்கள் அமைப்பு, N7"},
    "CRIMINAL_LIABILITY": {"term": "குற்றவியல் பொறுப்பு", "definition": "அரசு vs நபர், தண்டனை, குற்றக் கூறுகள் தேவை.", "source": "எங்கள் வரையறை"},
    "CIVIL_LIABILITY": {"term": "சிவில் பொறுப்பு", "definition": "பாதிக்கப்பட்டவர் vs நபர், இழப்பீடு / சேதம்.", "source": "எங்கள் வரையறை"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "தடைசெய்யப்பட்ட செயல் / செயலற்ற தன்மை. உறுப்பு C1-act.", "source": "குற்றவியல் சட்டம்"},
    "MENS_REA": {"term": "Mens Rea", "definition": "மன நிலை: வேண்டுமென்றே / கவனக்குறைவு / பொறுப்பற்றது.", "source": "குற்றவியல் சட்டம்"},
    "CAUSATION": {"term": "காரணம்", "definition": "என் செயல் தீங்கைக் கொண்டு வந்தது. நேரடி காரணத் தொடர்பு.", "source": "எங்கள் வரையறை"},
    "FORESEEABILITY": {"term": "முன்கணிப்பு", "definition": "நியாயமான நபருக்கு தீங்கு முன்கணிக்கக்கூடியதா?", "source": "எங்கள் வரையறை, V5"},
    "DUTY": {"term": "கடமை", "definition": "சட்டம், ஒப்பந்தம், பங்கு மூலம் பாதிக்கப்பட்டவருக்கு கடமை இருந்ததா?", "source": "எங்கள் வரையறை, V1"},
    "CONTACT_PLAN": {"term": "தொடர்புத் திட்டம்", "definition": "யாரை, எந்த வரிசையில் தொடர்பு கொள்வது. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "எங்கள் அமைப்பு"},
    "DECISION_MAKER": {"term": "முடிவெடுப்பவர்", "definition": "அவர்கள் இல்லாமல் நாம் செயல்பட முடியாது.", "source": "எங்கள் அமைப்பு"},
    "MEDIATOR": {"term": "மத்தியஸ்தர்", "definition": "சர்ச்சையில் நடுநிலை மத்தியஸ்தர். சர்ச்சையில் நேரடிப் பேச்சு ஆபத்தானது.", "source": "எங்கள் அமைப்பு"},
    "REFERRAL": {"term": "பரிந்துரை", "definition": "வழக்கு நிறுவனத்திற்கு அனுப்பப்பட்டது, அவசரம், என்ன மாற்றுவது. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "எங்கள் அமைப்பு"},
    "MANDATORY": {"term": "கட்டாயம்", "definition": "கட்டாயம் அனுப்ப வேண்டும், தனியாக தீர்க்க முடியாது. மனிதர் உறுதிப்படுத்த வேண்டும்.", "source": "எங்கள் அமைப்பு"},
    "ADVERSARIAL": {"term": "எதிர்ப்பு", "definition": "நம் முடிவை உடைக்க முயற்சி செய்யுங்கள். சரியாக 3 எதிர் வாதங்கள்.", "source": "எங்கள் அமைப்பு"},
    "BIAS": {"term": "சார்பு", "definition": "சரிபார்ப்பவரை சரிபார்க்கவும். தேர்வு / மூலம் / அதிகார வரம்பு / உறுதிப்படுத்தல் / நம்பிக்கை.", "source": "எங்கள் அமைப்பு"},
    "HUMAN_IN_LOOP": {"term": "சுழற்சியில் மனிதர்", "definition": "மனிதர் பொறுப்பேற்க வேண்டுமா? AUTO / HUMAN_REVIEW / STOP.", "source": "எங்கள் அமைப்பு"},
    "EXPLAINABILITY": {"term": "விளக்கக்கூடிய தன்மை", "definition": "மனிதர் இதை 1 பத்தியில் புரிந்து கொள்ள முடியுமா? இல்லையெனில் — சங்கிலி உடைந்தது.", "source": "எங்கள் அமைப்பு"},
    "AUDIT": {"term": "தணிக்கை", "definition": "மாற்ற முடியாத பதிவு. ஒருபோதும் மேலெழுத வேண்டாம்.", "source": "எங்கள் அமைப்பு"},
    "PRECEDENT": {"term": "முன்னுதாரணம்", "definition": "கடந்த வழக்குகளிலிருந்து நாம் என்ன கற்றோம்? வரலாற்றிலிருந்து உண்மையான அடிப்படை விகிதம்.", "source": "எங்கள் அமைப்பு"},
    "SCENARIO": {"term": "காட்சி", "definition": "நாம் தவறாக இருந்தால்? செயல்+சரி / செயல்+தவறு / செயல் இல்லை+தவறு.", "source": "எங்கள் அமைப்பு"},
    "FALSE_POSITIVE": {"term": "தவறான நேர்மறை", "definition": "நாம் செயல்பட்டோம், ஆனால் தீர்ப்பு FALSE. நற்பெயர் சேதம், சட்ட ஆபத்து.", "source": "எங்கள் அமைப்பு"},
    "FALSE_NEGATIVE": {"term": "தவறான எதிர்மறை", "definition": "நாம் செயல்படவில்லை, ஆனால் தீர்ப்பு TRUE. தீங்கு நடந்தது.", "source": "எங்கள் அமைப்பு"},
}
```

---

## File 4: `src/glossary/glossary_th.py`

```python
# src/glossary/glossary_th.py
# ไทย — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "การปฏิบัติตาม", "definition": "ปฏิบัติตามกฎหมาย กฎ นโยบายที่บังคับใช้", "source": "นิยามของเรา"},
    "NORM": {"term": "บรรทัดฐาน", "definition": "กฎหมาย กฎ นโยบาย มาตรฐาน สัญญา — หน่วยที่ต้องปฏิบัติตาม", "source": "นิยามของเรา"},
    "JURISDICTION": {"term": "เขตอำนาจศาล", "definition": "กฎหมายของประเทศ / ภูมิภาคใดใช้บังคับ RU / EU / US / GLOBAL", "source": "นิยามของเรา"},
    "ANALYSIS_DEPTH": {"term": "ความลึกของการวิเคราะห์", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT ยิ่งไม่แน่ใจ = วิเคราะห์ยิ่งลึก", "source": "ระบบของเรา"},
    "INFO_STATUS": {"term": "สถานะข้อมูล", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED มีพอจะตัดสินใจไหม?", "source": "ระบบของเรา"},
    "FACT_CHECK": {"term": "ตรวจสอบข้อเท็จจริง", "definition": "ให้คะแนนข้อกล่าวอ้างที่ตรวจสอบได้ด้วยหลักฐานที่ทำซ้ำได้ อย่าให้คะแนนทั้งย่อหน้า", "source": "IFCN"},
    "VERDICT": {"term": "คำตัดสิน", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED ClaimReview 1-5", "source": "ClaimReview"},
    "EVIDENCE": {"term": "หลักฐาน", "definition": "ปฐมภูมิ > ทุติยภูมิ > ตติยภูมิ คำพูดตรง ไม่ใช่สรุป", "source": "IFCN"},
    "TRIANGULATION": {"term": "การตรวจสอบสามเส้า", "definition": "แหล่งอิสระอย่างน้อย 2 แหล่ง วิธี แรงจูงใจ มุมมองต่างกัน", "source": "OSINT"},
    "UNCERTAINTY": {"term": "ความไม่แน่นอน", "definition": "ทุกการประมาณ = ค่า + ช่วง + ความมั่นใจ + ทำไมไม่รู้", "source": "ระบบของเรา"},
    "SOURCE_CREDIBILITY": {"term": "ความน่าเชื่อถือของแหล่ง", "definition": "คะแนนต่อแหล่ง: ประวัติ แรงจูงใจ วิธี ความเป็นอิสระ", "source": "ระบบของเรา"},
    "KNOWN_KNOWN": {"term": "รู้ว่ารู้", "definition": "เรารู้ว่าเรารู้ ผลกระทบได้รับการยืนยันแล้ว", "source": "เมทริกซ์รัมส์เฟลด์"},
    "KNOWN_UNKNOWN": {"term": "รู้ว่าไม่รู้", "definition": "เรารู้ว่าเราไม่รู้ มีคำถามเฉพาะ ยังไม่มีคำตอบ", "source": "เมทริกซ์รัมส์เฟลด์"},
    "UNKNOWN_KNOWN": {"term": "ไม่รู้ว่ารู้", "definition": "เราไม่รู้ว่าเรารู้ ความรู้มีในองค์กร แต่ยังมาไม่ถึงเรา", "source": "เมทริกซ์รัมส์เฟลด์"},
    "UNKNOWN_UNKNOWN": {"term": "ไม่รู้ว่าไม่รู้", "definition": "เราไม่รู้ว่าเราไม่รู้ จุดบอด", "source": "เมทริกซ์รัมส์เฟลด์"},
    "EMERGENT": {"term": "อุบัติขึ้น", "definition": "ผลจากการปฏิสัมพันธ์ของส่วนต่างๆ คาดเดาจากส่วนเดียวไม่ได้", "source": "ระบบของเรา"},
    "RISK": {"term": "ความเสี่ยง", "definition": "ผลของความไม่แน่นอนต่อเป้าหมาย ความเสี่ยง = โอกาส × ความรุนแรง", "source": "ISO 31000"},
    "HARM": {"term": "อันตราย", "definition": "ความเสียหายเฉพาะ: การเงิน ความเป็นส่วนตัว ความปลอดภัย กฎหมาย ชื่อเสียง", "source": "ระบบของเรา"},
    "SEVERITY": {"term": "ความรุนแรง", "definition": "ถ้าอันตรายเกิด แย่แค่ไหน: 1-5", "source": "ระบบของเรา"},
    "LIKELIHOOD": {"term": "โอกาส", "definition": "โอกาสที่จะเกิด", "source": "ISO 31000"},
    "MITIGATION": {"term": "การบรรเทา", "definition": "ลด / กำจัด / โอน / ตรวจจับความเสี่ยง", "source": "ระบบของเรา"},
    "REVERSIBILITY": {"term": "ความย้อนกลับได้", "definition": "อันตรายย้อนกลับได้ไหม? กลับได้ทั้งหมด / บางส่วน / ย้อนกลับไม่ได้", "source": "ระบบของเรา"},
    "HAZARD_SOURCE": {"term": "แหล่งอันตราย", "definition": "สิ่งที่ก่ออันตรายได้: คน เทคโนโลยี ข้อมูล กระบวนการ ภายนอก โครงสร้าง ข้อมูล", "source": "ระบบของเรา"},
    "HARM_CHAIN": {"term": "ห่วงโซ่อันตราย", "definition": "แหล่ง → ตัวกระตุ้น → เส้นทาง → ช่องโหว่ → อันตราย", "source": "ระบบของเรา"},
    "BREAKPOINT": {"term": "จุดตัด", "definition": "ตัดโซ่ที่ไหนถูกที่สุด: แหล่ง / ตัวกระตุ้น / เส้นทาง / ช่องโหว่", "source": "ระบบของเรา"},
    "CASCADE": {"term": "ลูกโซ่", "definition": "อันตรายหนึ่งดึงอีกอัน การเปิดรับ: ตรง / ทางอ้อม / สะสม / ลูกโซ่", "source": "ระบบของเรา"},
    "BASE_RATE": {"term": "อัตราพื้นฐาน", "definition": "ความน่าจะเป็นก่อนหลักฐาน โดยทั่วไปเกิดบ่อยแค่ไหน?", "source": "เบส์"},
    "BAYES_THEOREM": {"term": "ทฤษฎีบทเบส์", "definition": "ก่อน → หลักฐาน → หลัง P(A|B) = P(B|A) × P(A) / P(B)", "source": "เบส์"},
    "EXPECTED_VALUE": {"term": "มูลค่าคาดหวัง", "definition": "P × มูลค่า การตัดสินใจไม่ใช่ «P ใหญ่» แต่คือ «ประโยชน์ > ขาดทุน?»", "source": "ระบบของเรา"},
    "EXPECTED_LOSS": {"term": "ขาดทุนคาดหวัง", "definition": "P × ผลกระทบ", "source": "ระบบของเรา"},
    "OPTIMISM_BIAS": {"term": "อคติมองโลกในแง่ดี", "definition": "เจ้าของไอเดียประเมิน P(สำเร็จ) สูงกว่าความจริง ปรับด้วย LR=0.7", "source": "ระบบของเรา, N7"},
    "CRIMINAL_LIABILITY": {"term": "ความรับผิดทางอาญา", "definition": "รัฐ vs บุคคล การลงโทษ ต้องมีองค์ประกอบความผิด", "source": "นิยามของเรา"},
    "CIVIL_LIABILITY": {"term": "ความรับผิดทางแพ่ง", "definition": "เหยื่อ vs บุคคล ค่าชดเชย / ความเสียหาย", "source": "นิยามของเรา"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "การกระทำต้องห้าม / การละเว้น องค์ประกอบ C1-act", "source": "กฎหมายอาญา"},
    "MENS_REA": {"term": "Mens Rea", "definition": "สภาพจิตใจ: เจตนา / ประมาท / สะเพร่า", "source": "กฎหมายอาญา"},
    "CAUSATION": {"term": "เหตุภาพ", "definition": "การกระทำของฉันนำอันตรายมา ความเชื่อมโยงเหตุโดยตรง", "source": "นิยามของเรา"},
    "FORESEEABILITY": {"term": "ความคาดการณ์ได้", "definition": "คนมีเหตุผลคาดการณ์อันตรายได้ไหม?", "source": "นิยามของเรา, V5"},
    "DUTY": {"term": "หน้าที่", "definition": "ตามกฎหมาย สัญญา บทบาท — มีหน้าที่ต่อเหยื่อไหม?", "source": "นิยามของเรา, V1"},
    "CONTACT_PLAN": {"term": "แผนติดต่อ", "definition": "ติดต่อใคร ตามลำดับใด MUST / SHOULD / OPTIONAL / DEFER / DO_NOT", "source": "ระบบของเรา"},
    "DECISION_MAKER": {"term": "ผู้ตัดสินใจ", "definition": "ไม่มีพวกเขา เราทำไม่ได้", "source": "ระบบของเรา"},
    "MEDIATOR": {"term": "ผู้ไกล่เกลี่ย", "definition": "ผู้ไกล่เกลี่ยเป็นกลางในข้อพิพาท คุยตรงในข้อพิพาทอันตราย", "source": "ระบบของเรา"},
    "REFERRAL": {"term": "การส่งต่อ", "definition": "คดีส่งไปหน่วยงาน ความเร่งด่วน ส่งอะไร EMERGENCY / URGENT / SOON / ROUTINE", "source": "ระบบของเรา"},
    "MANDATORY": {"term": "บังคับ", "definition": "ต้องส่งต่อ แก้เองไม่ได้ มนุษย์ต้องยืนยันก่อนส่ง", "source": "ระบบของเรา"},
    "ADVERSARIAL": {"term": "ฝ่ายตรงข้าม", "definition": "พยายามทำลายข้อสรุปของตัวเอง ตรง 3 ข้อโต้แย้ง", "source": "ระบบของเรา"},
    "BIAS": {"term": "อคติ", "definition": "ตรวจสอบผู้ตรวจสอบ การเลือก / แหล่ง / เขตอำนาจ / การยืนยัน / มองโลกในแง่ดี", "source": "ระบบของเรา"},
    "HUMAN_IN_LOOP": {"term": "มนุษย์ในวง", "definition": "มนุษย์ควรรับช่วงไหม? AUTO / HUMAN_REVIEW / STOP", "source": "ระบบของเรา"},
    "EXPLAINABILITY": {"term": "ความอธิบายได้", "definition": "มนุษย์เข้าใจใน 1 ย่อหน้าได้ไหม? ถ้าไม่ — โซ่ขาด", "source": "ระบบของเรา"},
    "AUDIT": {"term": "การตรวจสอบ", "definition": "บันทึกไม่เปลี่ยนรูป ห้ามเขียนทับเด็ดขาด", "source": "ระบบของเรา"},
    "PRECEDENT": {"term": "บรรทัดฐาน", "definition": "เราเรียนรู้อะไรจากคดีก่อน? อัตราพื้นฐานจริงจากประวัติ", "source": "ระบบของเรา"},
    "SCENARIO": {"term": "สถานการณ์", "definition": "ถ้าเราผิดล่ะ? ทำ+ถูก / ทำ+ผิด / ไม่ทำ+ผิด", "source": "ระบบของเรา"},
    "FALSE_POSITIVE": {"term": "บวกเท็จ", "definition": "เราทำ แต่คำตัดสินคือ FALSE เสียชื่อเสียง เสี่ยงกฎหมาย", "source": "ระบบของเรา"},
    "FALSE_NEGATIVE": {"term": "ลบเท็จ", "definition": "เราไม่ทำ แต่คำตัดสินคือ TRUE อันตรายเกิด", "source": "ระบบของเรา"},
}
```

---

## File 5: `src/glossary/glossary_fil.py`

```python
# src/glossary/glossary_fil.py
# Filipino — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "Pagsunod", "definition": "Pagsunod sa naaangkop na batas, patakaran, polisiya.", "source": "Aming kahulugan"},
    "NORM": {"term": "Pamantayan", "definition": "Batas, patakaran, polisiya, pamantayan, kontrata — yunit na dapat sundin.", "source": "Aming kahulugan"},
    "JURISDICTION": {"term": "Huridisdiksyon", "definition": "Batas ng aling bansa / rehiyon ang nalalapat. RU / EU / US / GLOBAL.", "source": "Aming kahulugan"},
    "ANALYSIS_DEPTH": {"term": "Lalim ng Pagsusuri", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. Mas hindi sigurado = mas malalim na pagsusuri.", "source": "Aming sistema"},
    "INFO_STATUS": {"term": "Katayuan ng Impormasyon", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. Sapat na ba para magdesisyon?", "source": "Aming sistema"},
    "FACT_CHECK": {"term": "Fact Check", "definition": "I-rate ang na-verify na pahayag gamit ang ebidensyang maaring ulitin. Huwag i-rate ang talata.", "source": "IFCN"},
    "VERDICT": {"term": "Hatol", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "Ebidensya", "definition": "Pangunahin > Pangalawa > Pangatlo. Eksaktong sipi, hindi buod.", "source": "IFCN"},
    "TRIANGULATION": {"term": "Triangulation", "definition": "Hindi bababa sa 2 independiyenteng pinagmulan, magkaibang pamamaraan, insentibo, pananaw.", "source": "OSINT"},
    "UNCERTAINTY": {"term": "Kawalang-katiyakan", "definition": "Bawat pagtatantya = Halaga + Saklaw + Kumpiyansa + Bakit Hindi Alam.", "source": "Aming sistema"},
    "SOURCE_CREDIBILITY": {"term": "Kredibilidad ng Pinagmulan", "definition": "Iskor bawat pinagmulan: track record, insentibo, pamamaraan, kalayaan.", "source": "Aming sistema"},
    "KNOWN_KNOWN": {"term": "Alam na Alam", "definition": "Alam nating alam natin. Na-verify ang epekto.", "source": "Rumsfeld Matrix"},
    "KNOWN_UNKNOWN": {"term": "Alam na Hindi Alam", "definition": "Alam nating hindi natin alam. May konkretong tanong, walang sagot.", "source": "Rumsfeld Matrix"},
    "UNKNOWN_KNOWN": {"term": "Hindi Alam na Alam", "definition": "Hindi natin alam na alam natin. Nasa org ang kaalaman, hindi pa dumarating sa atin.", "source": "Rumsfeld Matrix"},
    "UNKNOWN_UNKNOWN": {"term": "Hindi Alam na Hindi Alam", "definition": "Hindi natin alam na hindi natin alam. Blind spot.", "source": "Rumsfeld Matrix"},
    "EMERGENT": {"term": "Lumitaw", "definition": "Resulta ng interaksyon ng mga bahagi, hindi mahuhulaan mula sa isang bahagi.", "source": "Aming sistema"},
    "RISK": {"term": "Panganib", "definition": "Epekto ng kawalang-katiyakan sa mga layunin. Panganib = Posibilidad × Tindi.", "source": "ISO 31000"},
    "HARM": {"term": "Pinsala", "definition": "Konkretong pinsala: Pinansyal, Privacy, Kaligtasan, Legal, Reputasyon.", "source": "Aming sistema"},
    "SEVERITY": {"term": "Tindi", "definition": "Gaano kalala kung mangyari ang pinsala: 1-5.", "source": "Aming sistema"},
    "LIKELIHOOD": {"term": "Posibilidad", "definition": "Tsansa na mangyari.", "source": "ISO 31000"},
    "MITIGATION": {"term": "Pagpapagaan", "definition": "Bawasan / Alisin / Ilipat / Tuklasin ang panganib.", "source": "Aming sistema"},
    "REVERSIBILITY": {"term": "Mababawi", "definition": "Mababawi ba ang pinsala? Lubos / Bahagya / Hindi Mababawi.", "source": "Aming sistema"},
    "HAZARD_SOURCE": {"term": "Pinagmulan ng Panganib", "definition": "Bagay na maaaring magdulot ng pinsala: Tao, Teknolohiya, Data, Proseso, Panlabas, Istruktura, Impormasyon.", "source": "Aming sistema"},
    "HARM_CHAIN": {"term": "Kadena ng Pinsala", "definition": "Pinagmulan → Trigger → Daan → Kahinaan → Pinsala.", "source": "Aming sistema"},
    "BREAKPOINT": {"term": "Breakpoint", "definition": "Saan pinakamura putulin ang kadena: pinagmulan / trigger / daan / kahinaan.", "source": "Aming sistema"},
    "CASCADE": {"term": "Cascade", "definition": "Isang pinsala humihila ng isa pa. Exposure: Direkta / Hindi Direkta / Naiipon / Cascade.", "source": "Aming sistema"},
    "BASE_RATE": {"term": "Base Rate", "definition": "Prior probability bago ang ebidensya. Gaano kadalas ito nangyayari sa pangkalahatan?", "source": "Bayes"},
    "BAYES_THEOREM": {"term": "Teorema ni Bayes", "definition": "Prior → Ebidensya → Posterior. P(A|B) = P(B|A) × P(A) / P(B).", "source": "Bayes"},
    "EXPECTED_VALUE": {"term": "Inaasahang Halaga", "definition": "P × Halaga. Ang desisyon ay hindi «P ay malaki», kundi «Benepisyo > Pagkawala?».", "source": "Aming sistema"},
    "EXPECTED_LOSS": {"term": "Inaasahang Pagkawala", "definition": "P × Epekto.", "source": "Aming sistema"},
    "OPTIMISM_BIAS": {"term": "Optimism Bias", "definition": "Ang may-ari ng ideya ay nag-rate ng P(tagumpay) na mas mataas kaysa realidad. Calibrate LR=0.7.", "source": "Aming sistema, N7"},
    "CRIMINAL_LIABILITY": {"term": "Pananagutang Kriminal", "definition": "Estado vs tao, parusa, kailangan ng elemento ng krimen.", "source": "Aming kahulugan"},
    "CIVIL_LIABILITY": {"term": "Pananagutang Sibil", "definition": "Biktima vs tao, kabayaran / danyos.", "source": "Aming kahulugan"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "Ipinagbabawal na gawa / pagliban. Elemento C1-act.", "source": "Batas kriminal"},
    "MENS_REA": {"term": "Mens Rea", "definition": "Estado ng pag-iisip: Sinadya / Pabaya / Walang-ingat.", "source": "Batas kriminal"},
    "CAUSATION": {"term": "Sanhi", "definition": "Ang aking gawa ay nagdala ng pinsala. Direktang sanhi.", "source": "Aming kahulugan"},
    "FORESEEABILITY": {"term": "Maaaring Mahulaan", "definition": "Naaasahan ba ng makatwirang tao ang pinsala?", "source": "Aming kahulugan, V5"},
    "DUTY": {"term": "Tungkulin", "definition": "Sa batas, kontrata, tungkulin — may tungkulin ba sa biktima?", "source": "Aming kahulugan, V1"},
    "CONTACT_PLAN": {"term": "Plano ng Pakikipag-ugnayan", "definition": "Sino ang kokontakin, sa anong pagkakasunod. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "Aming sistema"},
    "DECISION_MAKER": {"term": "Tagapagdesisyon", "definition": "Kung wala sila, hindi tayo makakakilos.", "source": "Aming sistema"},
    "MEDIATOR": {"term": "Tagapamagitan", "definition": "Neutral na tagapamagitan sa alitan. Mapanganib ang direktang usapan sa alitan.", "source": "Aming sistema"},
    "REFERRAL": {"term": "Referral", "definition": "Kaso ipinadala sa ahensya, pagkaapurahan, ano ang ililipat. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "Aming sistema"},
    "MANDATORY": {"term": "Sapilitan", "definition": "Dapat i-refer, hindi natin kayang lutasin mag-isa. Dapat kumpirmahin ng tao.", "source": "Aming sistema"},
    "ADVERSARIAL": {"term": "Adversarial", "definition": "Subukang sirain ang sariling konklusyon. Eksaktong 3 kontra-argumento.", "source": "Aming sistema"},
    "BIAS": {"term": "Bias", "definition": "Suriin ang tagasuri. Pagpili / Pinagmulan / Huridisdiksyon / Pagkumpirma / Optimismo.", "source": "Aming sistema"},
    "HUMAN_IN_LOOP": {"term": "Tao sa Loop", "definition": "Dapat bang saluhin ng tao? AUTO / HUMAN_REVIEW / STOP.", "source": "Aming sistema"},
    "EXPLAINABILITY": {"term": "Maipaliwanag", "definition": "Maiintindihan ba ng tao ito sa 1 talata? Kung hindi — sira ang kadena.", "source": "Aming sistema"},
    "AUDIT": {"term": "Audit", "definition": "Hindi nababagong log. Huwag kailanman i-overwrite.", "source": "Aming sistema"},
    "PRECEDENT": {"term": "Precedent", "definition": "Ano ang natutunan natin mula sa nakaraang kaso? Tunay na base rate mula sa kasaysayan.", "source": "Aming sistema"},
    "SCENARIO": {"term": "Scenario", "definition": "Paano kung mali tayo? Kumilos+Tama / Kumilos+Mali / Hindi Kumilos+Mali.", "source": "Aming sistema"},
    "FALSE_POSITIVE": {"term": "Maling Positibo", "definition": "Kumilos tayo, pero FALSE ang hatol. Pinsala sa reputasyon, legal na panganib.", "source": "Aming sistema"},
    "FALSE_NEGATIVE": {"term": "Maling Negatibo", "definition": "Hindi tayo kumilos, pero TRUE ang hatol. Nangyari ang pinsala.", "source": "Aming sistema"},
}
```

---

## File 6: `src/glossary/glossary_ha.py`

```python
# src/glossary/glossary_ha.py
# Hausa — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "Bin Dokoki", "definition": "Bin doka, ƙa'ida, manufofin da suka shafi.", "source": "Ma'anarmu"},
    "NORM": {"term": "Ƙa'ida", "definition": "Doka, ƙa'ida, manufa, ma'auni, kwangila — abin da za a bi.", "source": "Ma'anarmu"},
    "JURISDICTION": {"term": "Ikon Kotu", "definition": "Dokan wace ƙasa / yanki ne ke aiki. RU / EU / US / GLOBAL.", "source": "Ma'anarmu"},
    "ANALYSIS_DEPTH": {"term": "Zurfin Bincike", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. Rashin tabbas ya fi yawa = bincike mai zurfi.", "source": "Tsarinmu"},
    "INFO_STATUS": {"term": "Matsayin Bayani", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. Shin mun isa don yanke shawara?", "source": "Tsarinmu"},
    "FACT_CHECK": {"term": "Duba Gaskiya", "definition": "Yi wa da'awar da za a iya tantancewa maki da shaidar da za a iya maimaitawa. Kada ka yi wa sakin layi maki.", "source": "IFCN"},
    "VERDICT": {"term": "Hukunci", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "Shaida", "definition": "Na Farko > Na Biyu > Na Uku. Cikakken zance, ba taƙaitawa ba.", "source": "IFCN"},
    "TRIANGULATION": {"term": "Tabbatarwa Uku", "definition": "Aƙalla majiyoyi 2 masu zaman kansu, da hanyoyi, ƙarfafawa, ra'ayoyi daban-daban.", "source": "OSINT"},
    "UNCERTAINTY": {"term": "Rashin Tabbas", "definition": "Kowane ƙiyasta = Daraja + Iyaka + Amincewa + Me ya sa ba mu sani ba.", "source": "Tsarinmu"},
    "SOURCE_CREDIBILITY": {"term": "Amincewar Madogara", "definition": "Maki ga kowace madogara: tarihi, ƙarfafawa, hanya, 'yanci.", "source": "Tsarinmu"},
    "KNOWN_KNOWN": {"term": "Sanannen Sananne", "definition": "Mun san cewa mun sani. An tabbatar da tasiri.", "source": "Matrix na Rumsfeld"},
    "KNOWN_UNKNOWN": {"term": "Sanannen Ba a Sani ba", "definition": "Mun san cewa ba mu sani ba. Akwai takamaiman tambaya, babu amsa.", "source": "Matrix na Rumsfeld"},
    "UNKNOWN_KNOWN": {"term": "Ba a Sanannen Sananne", "definition": "Ba mu san cewa mun sani ba. Ilimi yana cikin ƙungiya, bai zo mana ba tukuna.", "source": "Matrix na Rumsfeld"},
    "UNKNOWN_UNKNOWN": {"term": "Ba a Sanannen Ba a Sani ba", "definition": "Ba mu san cewa ba mu sani ba. Makaho.", "source": "Matrix na Rumsfeld"},
    "EMERGENT": {"term": "Mai Fitowa", "definition": "Sakamakon hulɗar sassa, ba za a iya hasashen shi daga sashe ɗaya ba.", "source": "Tsarinmu"},
    "RISK": {"term": "Haɗari", "definition": "Tasirin rashin tabbas a kan manufofi. Haɗari = Yiwuwar × Tsanani.", "source": "ISO 31000"},
    "HARM": {"term": "Cutarwa", "definition": "Lalacewa ta gaske: Kuɗi, Sirri, Tsaro, Doka, Suna.", "source": "Tsarinmu"},
    "SEVERITY": {"term": "Tsanani", "definition": "Idan cutarwa ta faru, mara kyau nawa: 1-5.", "source": "Tsarinmu"},
    "LIKELIHOOD": {"term": "Yiwuwar", "definition": "Damar faruwa.", "source": "ISO 31000"},
    "MITIGATION": {"term": "Ragewa", "definition": "Rage / Kawar / Canja / Gano haɗari.", "source": "Tsarinmu"},
    "REVERSIBILITY": {"term": "Za a Iya Juyawa", "definition": "Za a iya juyar da cutarwa? Cikakke / Sashe / Ba Za a Iya Juyawa ba.", "source": "Tsarinmu"},
    "HAZARD_SOURCE": {"term": "Madogaran Haɗari", "definition": "Abu da zai iya cutarwa: Mutum, Fasaha, Bayani, Tsari, Waje, Tsari, Bayani.", "source": "Tsarinmu"},
    "HARM_CHAIN": {"term": "Sarkar Cutarwa", "definition": "Madogara → Mai Tayatawa → Hanya → Rauni → Cutarwa.", "source": "Tsarinmu"},
    "BREAKPOINT": {"term": "Wurin Karya", "definition": "Ina za a karya sarkar da arha: madogara / mai tayatawa / hanya / rauni.", "source": "Tsarinmu"},
    "CASCADE": {"term": "Zubewa", "definition": "Cutarwa ɗaya tana jan wata. Bayyanawa: Kai Tsaye / Ba Kai Tsaye Ba / Tattarawa / Zubewa.", "source": "Tsarinmu"},
    "BASE_RATE": {"term": "Ƙimar Tushe", "definition": "Yiwuwar kafin shaida. Sau nawa wannan ke faruwa gaba ɗaya?", "source": "Bayes"},
    "BAYES_THEOREM": {"term": "Ka'idar Bayes", "definition": "Kafin → Shaida → Bayan. P(A|B) = P(B|A) × P(A) / P(B).", "source": "Bayes"},
    "EXPECTED_VALUE": {"term": "Darajar da Ake Tsammani", "definition": "P × Daraja. Shawara ba «P babba» ba ce, «Riba > Asara?»", "source": "Tsarinmu"},
    "EXPECTED_LOSS": {"term": "Asarar da Ake Tsammani", "definition": "P × Tasiri.", "source": "Tsarinmu"},
    "OPTIMISM_BIAS": {"term": "Son Zuciya na Kyautatawa", "definition": "Mai ra'ayi yana ƙididdige P(nasarar) sama da gaskiya. Daidaita LR=0.7.", "source": "Tsarinmu, N7"},
    "CRIMINAL_LIABILITY": {"term": "Alhakin Laifi", "definition": "Jiha vs mutum, hukunci, yana buƙatar abubuwan laifi.", "source": "Ma'anarmu"},
    "CIVIL_LIABILITY": {"term": "Alhakin Farar Hula", "definition": "Wanda aka cuta vs mutum, diyya / lalacewa.", "source": "Ma'anarmu"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "Aikin da aka hana / rashin aiki. Kashi C1-act.", "source": "Dokar laifi"},
    "MENS_REA": {"term": "Mens Rea", "definition": "Yanayin hankali: Da gangan / Sakaci / Rashin kulawa.", "source": "Dokar laifi"},
    "CAUSATION": {"term": "Sanadi", "definition": "Aikina ya kawo cutarwa. Dangantaka kai tsaye.", "source": "Ma'anarmu"},
    "FORESEEABILITY": {"term": "Ana Iya Hasashe", "definition": "Shin mutum mai hankali zai iya hasashen cutarwa?", "source": "Ma'anarmu, V5"},
    "DUTY": {"term": "Aiki", "definition": "Ta doka, kwangila, rawa — shin akwai aiki ga wanda aka cuta?", "source": "Ma'anarmu, V1"},
    "CONTACT_PLAN": {"term": "Tsarin Tuntuɓa", "definition": "Wanene za a tuntuɓa, a wane tsari. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "Tsarinmu"},
    "DECISION_MAKER": {"term": "Mai Yanke Shawara", "definition": "Ba tare da su ba, ba za mu iya aiki ba.", "source": "Tsarinmu"},
    "MEDIATOR": {"term": "Mai Sasanta", "definition": "Mai sasanta mai tsaka-tsaki a cikin jayayya. Magana kai tsaye a jayayya tana da haɗari.", "source": "Tsarinmu"},
    "REFERRAL": {"term": "Turawa", "definition": "An tura shari'a ga hukuma, gaggawa, me za a canja. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "Tsarinmu"},
    "MANDATORY": {"term": "Dole Ne", "definition": "Dole a tura, ba za mu iya warware shi kaɗai ba. Mutum dole ya tabbatar.", "source": "Tsarinmu"},
    "ADVERSARIAL": {"term": "Adawa", "definition": "Ƙoƙarin karya ƙarshen namu. Ainihin hujjoji 3 na adawa.", "source": "Tsarinmu"},
    "BIAS": {"term": "Son Zuciya", "definition": "Duba mai duba. Zaɓi / Madogara / Ikon Kotu / Tabbatarwa / Kyautatawa.", "source": "Tsarinmu"},
    "HUMAN_IN_LOOP": {"term": "Mutum a Cikin Madauki", "definition": "Shin mutum ya kamata ya karɓa? AUTO / HUMAN_REVIEW / STOP.", "source": "Tsarinmu"},
    "EXPLAINABILITY": {"term": "Za a Iya Bayyanawa", "definition": "Shin mutum zai iya fahimtar wannan a cikin sakin layi 1? Idan ba haka ba — sarkar ta karye.", "source": "Tsarinmu"},
    "AUDIT": {"term": "Binciken Kuɗi", "definition": "Rikodin da ba ya canzawa. Kada ka taɓa rubuta a kai.", "source": "Tsarinmu"},
    "PRECEDENT": {"term": "Misali", "definition": "Me muka koya daga shari'o'in da suka gabata? Ƙimar tushe ta gaskiya daga tarihi.", "source": "Tsarinmu"},
    "SCENARIO": {"term": "Yanayi", "definition": "Idan mun yi kuskure fa? Aiki+Daidai / Aiki+Kuskure / Babu Aiki+Kuskure.", "source": "Tsarinmu"},
    "FALSE_POSITIVE": {"term": "Tabbatacce na Ƙarya", "definition": "Mun yi aiki, amma hukunci FALSE ne. Lalacewar suna, haɗarin doka.", "source": "Tsarinmu"},
    "FALSE_NEGATIVE": {"term": "Korau na Ƙarya", "definition": "Ba mu yi aiki ba, amma hukunci TRUE ne. Cutarwa ta faru.", "source": "Tsarinmu"},
}
```

---

## Update `src/glossary/**init**.py` — Add These 6

```python
from .glossary_ur import GLOSSARY as GLOSSARY_UR
from .glossary_bn import GLOSSARY as GLOSSARY_BN
from .glossary_ta import GLOSSARY as GLOSSARY_TA
from .glossary_th import GLOSSARY as GLOSSARY_TH
from .glossary_fil import GLOSSARY as GLOSSARY_FIL
from .glossary_ha import GLOSSARY as GLOSSARY_HA

# In GLOSSARIES dict, add:
#   "ur": GLOSSARY_UR,
#   "bn": GLOSSARY_BN,
#   "ta": GLOSSARY_TA,
#   "th": GLOSSARY_TH,
#   "fil": GLOSSARY_FIL,
#   "ha": GLOSSARY_HA,

# In LANGUAGE_NAMES dict, add:
#   "ur": "اردو",
#   "bn": "বাংলা",
#   "ta": "தமிழ்",
#   "th": "ไทย",
#   "fil": "Filipino",
#   "ha": "Hausa",
```

Also update `src/llm/explain_llm.py` `lang_names` — add the 6 new ones:

```python
# Add to lang_names in explain_llm.py:
#   "ur": "Urdu (اردو)", "bn": "Bengali (বাংলা)", "ta": "Tamil (தமிழ்)",
#   "th": "Thai (ไทย)", "fil": "Filipino", "ha": "Hausa",
```

---

## Quick Test — 28 Languages

```python
# test_glossary28.py
from src.glossary import GLOSSARIES

print(f"Languages: {len(GLOSSARIES)} — should be 28")
base = set(GLOSSARIES["en"].keys())
for lang, gl in GLOSSARIES.items():
    missing = base - set(gl.keys())
    assert not missing, f"{lang} missing: {missing}"
    for k, v in gl.items():
        assert v["term"].strip() and v["definition"].strip(), f"{lang}:{k} empty"
print(f"All {len(GLOSSARIES)} glossaries have {len(base)} keys — PASS")

print("\nRISK in new 6:")
for lang in ["ur", "bn", "ta", "th", "fil", "ha"]:
    print(f"{lang}: {GLOSSARIES[lang]['RISK']['term']}")
```

---
