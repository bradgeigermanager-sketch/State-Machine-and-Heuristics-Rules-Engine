---

## File 1: `src/glossary/glossary_yo.py`

```python
# src/glossary/glossary_yo.py
# Yorùbá — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "Ìbámu", "definition": "Tẹ̀lé òfin, òfin, ìlànà tó wà ní agbára.", "source": "Ìtumọ̀ wa"},
    "NORM": {"term": "Ìwọ̀n", "definition": "Òfin, òfin, ìlànà, ìwọ̀n, àdéhùn — ẹ̀ka tí a gbọ́dọ̀ tẹ̀lé.", "source": "Ìtumọ̀ wa"},
    "JURISDICTION": {"term": "Agbára Ẹjọ́", "definition": "Òfin orílẹ̀-èdè / agbègbè wo ló wà ní agbára. RU / EU / US / GLOBAL.", "source": "Ìtumọ̀ wa"},
    "ANALYSIS_DEPTH": {"term": "Ìjìnlẹ̀ Ìwádìí", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. Àìdánilójú púpọ̀ = ìwádìí jíjìnlẹ̀.", "source": "Ètò wa"},
    "INFO_STATUS": {"term": "Ipo Ìsọfúnni", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. Ṣé ó tó láti pinnu?", "source": "Ètò wa"},
    "FACT_CHECK": {"term": "Ṣàyẹ̀wò Òtítọ́", "definition": "Ṣe ìwọ̀n ìdánwò tí a lè ṣàyẹ̀wò pẹ̀lú ẹ̀rí tí a lè tún ṣe. Má ṣe ṣe ìwọ̀n gbólóhùn kan.", "source": "IFCN"},
    "VERDICT": {"term": "Ìdájọ́", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "Ẹ̀rí", "definition": "Àkọ́kọ́ > Ẹlẹ́ẹ̀kejì > Ẹlẹ́ẹ̀kẹta. Àsọyé gidi, kì í ṣe àkótán.", "source": "IFCN"},
    "TRIANGULATION": {"term": "Ìjẹ́rìí Mẹ́ta", "definition": "Ó kéré tán 2 orísun aládàáṣe, pẹ̀lú ọ̀nà, ìwúrí, ojú ìwòye ọ̀tọ̀ọ̀tọ̀.", "source": "OSINT"},
    "UNCERTAINTY": {"term": "Àìdánilójú", "definition": "Gbogbo ìṣirò = Iye + Ìwọ̀n + Ìgbẹ́kẹ̀lé + Kí ló dé tí a kò mọ̀.", "source": "Ètò wa"},
    "SOURCE_CREDIBILITY": {"term": "Ìgbẹ́kẹ̀lé Orísun", "definition": "Àmì fún orísun kọ̀ọ̀kan: ìtàn, ìwúrí, ọ̀nà, òmìnira.", "source": "Ètò wa"},
    "KNOWN_KNOWN": {"term": "Mímọ̀ Mímọ̀", "definition": "A mọ̀ pé a mọ̀. A ti jẹ́rìí ipa.", "source": "Matrix Rumsfeld"},
    "KNOWN_UNKNOWN": {"term": "Mímọ̀ Àìmọ̀", "definition": "A mọ̀ pé a kò mọ̀. Ìbéèrè pàtó kan wà, kò sí ìdáhùn.", "source": "Matrix Rumsfeld"},
    "UNKNOWN_KNOWN": {"term": "Àìmọ̀ Mímọ̀", "definition": "A kò mọ̀ pé a mọ̀. Ìmọ̀ wà nínú àjọ, kò tí ì dé ọ̀dọ̀ wa.", "source": "Matrix Rumsfeld"},
    "UNKNOWN_UNKNOWN": {"term": "Àìmọ̀ Àìmọ̀", "definition": "A kò mọ̀ pé a kò mọ̀. Ojú afọ́jú.", "source": "Matrix Rumsfeld"},
    "EMERGENT": {"term": "Tí Ó Ń Jáde", "definition": "Àbájáde ìbáṣepọ̀ àwọn apá, a kò lè sọ tẹ́lẹ̀ láti apá kan.", "source": "Ètò wa"},
    "RISK": {"term": "Ewu", "definition": "Ipa àìdánilójú lórí àfojúsùn. Ewu = Ìṣeéṣe × Ìle.", "source": "ISO 31000"},
    "HARM": {"term": "Ìpalára", "definition": "Ìpalára pàtó: Owó, Àṣírí, Ààbò, Òfin, Orúkọ rere.", "source": "Ètò wa"},
    "SEVERITY": {"term": "Ìle", "definition": "Bí ìpalára bá ṣẹlẹ̀, ó burú tó: 1-5.", "source": "Ètò wa"},
    "LIKELIHOOD": {"term": "Ìṣeéṣe", "definition": "Àǹfààní láti ṣẹlẹ̀.", "source": "ISO 31000"},
    "MITIGATION": {"term": "Ìdínkù", "definition": "Dín ewu kù / Pa ewu rẹ́ / Gbé ewu lọ / Ṣàwárí ewu.", "source": "Ètò wa"},
    "REVERSIBILITY": {"term": "A Lè Yí Padà", "definition": "Ṣé a lè yí ìpalára padà? Pátápátá / Díẹ̀ / Kò lè yí padà.", "source": "Ètò wa"},
    "HAZARD_SOURCE": {"term": "Orísun Ewu", "definition": "Ohun tí ó lè fa ìpalára: Ènìyàn, Ìmọ̀-ẹ̀rọ, Dátà, Ìlànà, Òde, Ètò, Ìsọfúnni.", "source": "Ètò wa"},
    "HARM_CHAIN": {"term": "Ẹ̀wọ̀n Ìpalára", "definition": "Orísun → Ohun tó ń fa → Ọ̀nà → Àìlera → Ìpalára.", "source": "Ètò wa"},
    "BREAKPOINT": {"term": "Ojú Ìfọ́", "definition": "Níbo ni ó rọ́rùn jùlọ láti fọ́ ẹ̀wọ̀n: orísun / ohun tó ń fa / ọ̀nà / àìlera.", "source": "Ètò wa"},
    "CASCADE": {"term": "Ìṣàn", "definition": "Ìpalára kan ń fa mìíràn. Ìfarahàn: Taara / Àìtaara / Ìkójọpọ̀ / Ìṣàn.", "source": "Ètò wa"},
    "BASE_RATE": {"term": "Oṣùwọ̀n Ìpìlẹ̀", "definition": "Ìṣeéṣe ṣáájú ẹ̀rí. Báwo ni ó ṣe ń ṣẹlẹ̀ ní gbogbogbò?", "source": "Bayes"},
    "BAYES_THEOREM": {"term": "Ìlànà Bayes", "definition": "Ṣáájú → Ẹ̀rí → Lẹ́yìn. P(A|B) = P(B|A) × P(A) / P(B).", "source": "Bayes"},
    "EXPECTED_VALUE": {"term": "Iye Tí A Ń Rètí", "definition": "P × Iye. Ìpinnu kì í ṣe «P tóbi», ṣùgbọ́n «Èrè > Àdánù?».", "source": "Ètò wa"},
    "EXPECTED_LOSS": {"term": "Àdánù Tí A Ń Rètí", "definition": "P × Ipa.", "source": "Ètò wa"},
    "OPTIMISM_BIAS": {"term": "Àìpéye Ìrètí", "definition": "Oní èrò ń ṣe ìwọ̀n P(àṣeyọrí) ga ju òtítọ́ lọ. Ṣe àtúnṣe LR=0.7.", "source": "Ètò wa, N7"},
    "CRIMINAL_LIABILITY": {"term": "Ojúṣe Ọ̀daràn", "definition": "Ìjọba vs ènìyàn, ìjìyà, ó nílò àwọn apá ọ̀daràn.", "source": "Ìtumọ̀ wa"},
    "CIVIL_LIABILITY": {"term": "Ojúṣe Aráàlú", "definition": "Ẹni tí ó jìyà vs ènìyàn, ẹ̀san / ìpalára.", "source": "Ìtumọ̀ wa"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "Ìṣe tí a kọ̀ / àìṣe. Apá C1-act.", "source": "Òfin ọ̀daràn"},
    "MENS_REA": {"term": "Mens Rea", "definition": "Ipò ọkàn: Mọ̀ọ́mọ̀ / Àìṣọ́ra / Àìbìkítà.", "source": "Òfin ọ̀daràn"},
    "CAUSATION": {"term": "Ìdí", "definition": "Ìṣe mi mú ìpalára wá. Ìsopọ̀ ìdí taara.", "source": "Ìtumọ̀ wa"},
    "FORESEEABILITY": {"term": "A Lè Sọ Tẹ́lẹ̀", "definition": "Ṣé ènìyàn tó ní ọgbọ́n lè sọ ìpalára tẹ́lẹ̀?", "source": "Ìtumọ̀ wa, V5"},
    "DUTY": {"term": "Ojúṣe", "definition": "Nípasẹ̀ òfin, àdéhùn, ipa — ṣé ojúṣe kan wà sí ẹni tí ó jìyà?", "source": "Ìtumọ̀ wa, V1"},
    "CONTACT_PLAN": {"term": "Ètò Ìkànsí", "definition": "Ta ni a ó kàn sí, ní àṣẹ wo. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "Ètò wa"},
    "DECISION_MAKER": {"term": "Olùpinnu", "definition": "Láìsí wọn, a kò lè ṣe.", "source": "Ètò wa"},
    "MEDIATOR": {"term": "Aláàánú", "definition": "Aláàánú aláìṣojúṣàájú nínú ìjà. Sísọ́ taara nínú ìjà léwu.", "source": "Ètò wa"},
    "REFERRAL": {"term": "Ìtọ́kasí", "definition": "Ọ̀ràn ránṣẹ́ sí ibùdó, ìyára, kí ni a ó gbé lọ. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "Ètò wa"},
    "MANDATORY": {"term": "Dandan", "definition": "Ó gbọ́dọ̀ ránṣẹ́, a kò lè yanjú rẹ̀ nìkan. Ènìyàn gbọ́dọ̀ jẹ́rìí.", "source": "Ètò wa"},
    "ADVERSARIAL": {"term": "Ìtakò", "definition": "Gbìyànjú láti fọ́ ìparí tiwa. Gangan 3 àríwísí ìtakò.", "source": "Ètò wa"},
    "BIAS": {"term": "Àìpéye", "definition": "Ṣàyẹ̀wò olùṣàyẹ̀wò. Àṣàyàn / Orísun / Agbára Ẹjọ́ / Ìjẹ́rìí / Ìrètí.", "source": "Ètò wa"},
    "HUMAN_IN_LOOP": {"term": "Ènìyàn Nínú Ìyípo", "definition": "Ṣé ènìyàn gbọ́dọ̀ gba? AUTO / HUMAN_REVIEW / STOP.", "source": "Ètò wa"},
    "EXPLAINABILITY": {"term": "A Lè Ṣàlàyé", "definition": "Ṣé ènìyàn lè lóye èyí nínú ìpín kan? Bí kò bá ṣe bẹ́ẹ̀ — ẹ̀wọ̀n ti fọ́.", "source": "Ètò wa"},
    "AUDIT": {"term": "Àyẹ̀wò", "definition": "Àkọsílẹ̀ tí kò yí padà. Má ṣe kọ lórí rẹ̀ rárá.", "source": "Ètò wa"},
    "PRECEDENT": {"term": "Àpẹẹrẹ", "definition": "Kí ni a kọ́ láti ọ̀ràn tó ti kọjá? Oṣùwọ̀n ìpìlẹ̀ gidi láti ìtàn.", "source": "Ètò wa"},
    "SCENARIO": {"term": "Ojú Ìṣẹ̀lẹ̀", "definition": "Bí a bá ṣe àṣìṣe? Ṣe+Ọ̀tọ́ / Ṣe+Àṣìṣe / Má Ṣe+Àṣìṣe.", "source": "Ètò wa"},
    "FALSE_POSITIVE": {"term": "Dáadáa Èké", "definition": "A ṣe, ṣùgbọ́n ìdájọ́ jẹ́ FALSE. Ìpalára orúkọ rere, ewu òfin.", "source": "Ètò wa"},
    "FALSE_NEGATIVE": {"term": "Buburu Èké", "definition": "A kò ṣe, ṣùgbọ́n ìdájọ́ jẹ́ TRUE. Ìpalára ṣẹlẹ̀.", "source": "Ètò wa"},
}
```

---

## File 2: `src/glossary/glossary_am.py`

```python
# src/glossary/glossary_am.py
# አማርኛ — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "ማክበር", "definition": "ተፈጻሚ ሕግ፣ ደንብ፣ ፖሊሲ መከተል።", "source": "የኛ ትርጉም"},
    "NORM": {"term": "ደንብ", "definition": "ሕግ፣ ደንብ፣ ፖሊሲ፣ መስፈርት፣ ውል — መከበር ያለበት ክፍል።", "source": "የኛ ትርጉም"},
    "JURISDICTION": {"term": "ሥልጣን", "definition": "የየት አገር / ክልል ሕግ ይሠራል። RU / EU / US / GLOBAL።", "source": "የኛ ትርጉም"},
    "ANALYSIS_DEPTH": {"term": "የትንተና ጥልቀት", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT። እርግጠኛ አለመሆን በጨመረ ቁጥር ትንተና ይጠልቃል።", "source": "የኛ ሥርዓት"},
    "INFO_STATUS": {"term": "የመረጃ ሁኔታ", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED። ለመወሰን በቂ አለን?", "source": "የኛ ሥርዓት"},
    "FACT_CHECK": {"term": "የእውነታ ማረጋገጫ", "definition": "ሊባዛ በሚችል ማስረጃ ሊረጋገጥ የሚችል መግለጫን ደረጃ ስጥ። አንቀጽን በጭራሽ አይመዝኑ።", "source": "IFCN"},
    "VERDICT": {"term": "ፍርድ", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED። ClaimReview 1-5።", "source": "ClaimReview"},
    "EVIDENCE": {"term": "ማስረጃ", "definition": "ቀዳሚ > ሁለተኛ > ሦስተኛ። ትክክለኛ ጥቅስ፣ ማጠቃለያ አይደለም።", "source": "IFCN"},
    "TRIANGULATION": {"term": "ሦስት ማረጋገጫ", "definition": "ቢያንስ 2 ነጻ ምንጮች፣ የተለያዩ ዘዴዎች፣ ማበረታቻዎች፣ አመለካከቶች።", "source": "OSINT"},
    "UNCERTAINTY": {"term": "እርግጠኛ አለመሆን", "definition": "እያንዳንዱ ግምት = እሴት + ክልል + እምነት + ለምን አናውቅም።", "source": "የኛ ሥርዓት"},
    "SOURCE_CREDIBILITY": {"term": "የምንጭ ታማኝነት", "definition": "ለእያንዳንዱ ምንጭ ነጥብ፦ ታሪክ፣ ማበረታቻ፣ ዘዴ፣ ነጻነት።", "source": "የኛ ሥርዓት"},
    "KNOWN_KNOWN": {"term": "የታወቀ የታወቀ", "definition": "እናውቃለን እንደምናውቅ። ተጽእኖ ተረጋግጧል።", "source": "የራምስፌልድ ማትሪክስ"},
    "KNOWN_UNKNOWN": {"term": "የታወቀ ያልታወቀ", "definition": "እናውቃለን እንደማናውቅ። የተለየ ጥያቄ አለ፣ መልስ የለም።", "source": "የራምስፌልድ ማትሪክስ"},
    "UNKNOWN_KNOWN": {"term": "ያልታወቀ የታወቀ", "definition": "እናውቃለን እንደምናውቅ አናውቅም። እውቀት በድርጅቱ ውስጥ አለ፣ ገና ወደ እኛ አልመጣም።", "source": "የራምስፌልድ ማትሪክስ"},
    "UNKNOWN_UNKNOWN": {"term": "ያልታወቀ ያልታወቀ", "definition": "እናውቃለን እንደማናውቅ አናውቅም። ዕውር ነጥብ።", "source": "የራምስፌልድ ማትሪክስ"},
    "EMERGENT": {"term": "የሚወጣ", "definition": "ከክፍሎች መስተጋብር የተገኘ ውጤት፣ ከአንድ ክፍል ሊተነበይ አይችልም።", "source": "የኛ ሥርዓት"},
    "RISK": {"term": "አደጋ", "definition": "በግቦች ላይ የእርግጠኛ አለመሆን ተጽእኖ። አደጋ = ዕድል × ክብደት።", "source": "ISO 31000"},
    "HARM": {"term": "ጉዳት", "definition": "የተለየ ጉዳት፦ የገንዘብ፣ የግላዊነት፣ የደህንነት፣ የሕግ፣ የስም።", "source": "የኛ ሥርዓት"},
    "SEVERITY": {"term": "ክብደት", "definition": "ጉዳት ከደረሰ ምን ያህል መጥፎ ነው፦ 1-5።", "source": "የኛ ሥርዓት"},
    "LIKELIHOOD": {"term": "ዕድል", "definition": "የመከሰት እድል።", "source": "ISO 31000"},
    "MITIGATION": {"term": "ቅነሳ", "definition": "አደጋን ቀንስ / አስወግድ / አስተላልፍ / አግኝ።", "source": "የኛ ሥርዓት"},
    "REVERSIBILITY": {"term": "መመለስ መቻል", "definition": "ጉዳት ሊመለስ ይችላል? ሙሉ በሙሉ / በከፊል / ሊመለስ አይችልም።", "source": "የኛ ሥርዓት"},
    "HAZARD_SOURCE": {"term": "የአደጋ ምንጭ", "definition": "ጉዳት ሊያመጣ የሚችል፦ ሰው፣ ቴክኖሎጂ፣ ዳታ፣ ሂደት፣ ውጫዊ፣ መዋቅር፣ መረጃ።", "source": "የኛ ሥርዓት"},
    "HARM_CHAIN": {"term": "የጉዳት ሰንሰለት", "definition": "ምንጭ → ቀስቃሽ → መንገድ → ተጋላጭነት → ጉዳት።", "source": "የኛ ሥርዓት"},
    "BREAKPOINT": {"term": "የመስበር ነጥብ", "definition": "ሰንሰለቱን በርካሽ የት መስበር፦ ምንጭ / ቀስቃሽ / መንገድ / ተጋላጭነት።", "source": "የኛ ሥርዓት"},
    "CASCADE": {"term": "ተከታታይ", "definition": "አንድ ጉዳት ሌላውን ይጎትታል። መጋለጥ፦ ቀጥታ / በተዘዋዋሪ / የተከማቸ / ተከታታይ።", "source": "የኛ ሥርዓት"},
    "BASE_RATE": {"term": "የመሠረት መጠን", "definition": "ከማስረጃ በፊት ዕድል። በአጠቃላይ ይህ ምን ያህል ጊዜ ይከሰታል?", "source": "ቤይስ"},
    "BAYES_THEOREM": {"term": "የቤይስ ቲዎረም", "definition": "ቅድመ → ማስረጃ → ድህረ። P(A|B) = P(B|A) × P(A) / P(B)።", "source": "ቤይስ"},
    "EXPECTED_VALUE": {"term": "የሚጠበቅ እሴት", "definition": "P × እሴት። ውሳኔ «P ትልቅ ነው» አይደለም፣ «ጥቅም > ኪሳራ?» ነው።", "source": "የኛ ሥርዓት"},
    "EXPECTED_LOSS": {"term": "የሚጠበቅ ኪሳራ", "definition": "P × ተጽእኖ።", "source": "የኛ ሥርዓት"},
    "OPTIMISM_BIAS": {"term": "የ낙관ነት 편견", "definition": "የሀሳብ ባለቤት P(ስኬት)ን ከእውነታው በላይ ይገምታል። LR=0.7 ማስተካከል።", "source": "የኛ ሥርዓት, N7"},
    "CRIMINAL_LIABILITY": {"term": "የወንጀል ኃላፊነት", "definition": "መንግሥት vs ሰው፣ ቅጣት፣ የወንጀል አካላት ያስፈልጋሉ።", "source": "የኛ ትርጉም"},
    "CIVIL_LIABILITY": {"term": "የሲቪል ኃላፊነት", "definition": "ተጎጂ vs ሰው፣ ካሳ / ጉዳት።", "source": "የኛ ትርጉም"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "የተከለከለ ተግባር / አለመንቀሳቀስ። አካል C1-act።", "source": "የወንጀል ሕግ"},
    "MENS_REA": {"term": "Mens Rea", "definition": "የአእምሮ ሁኔታ፦ ሆን ተብሎ / ቸልተኝነት / ግዴለሽነት።", "source": "የወንጀል ሕግ"},
    "CAUSATION": {"term": "መንስኤ", "definition": "ተግባሬ ጉዳት አምጥቷል። ቀጥተኛ መንስኤ ግንኙነት።", "source": "የኛ ትርጉም"},
    "FORESEEABILITY": {"term": "ሊተነበይ መቻል", "definition": "ለአንድ ምክንያታዊ ሰው ጉዳት ሊተነበይ የሚችል ነበር?", "source": "የኛ ትርጉም, V5"},
    "DUTY": {"term": "ግዴታ", "definition": "በሕግ፣ በውል፣ በሥራ — ለተጎጂ ግዴታ ነበር?", "source": "የኛ ትርጉም, V1"},
    "CONTACT_PLAN": {"term": "የግንኙነት ዕቅድ", "definition": "ማንን ማግኘት፣ በየትኛው ቅደም ተከተል። MUST / SHOULD / OPTIONAL / DEFER / DO_NOT።", "source": "የኛ ሥርዓት"},
    "DECISION_MAKER": {"term": "ውሳኔ ሰጪ", "definition": "ያለ እነሱ መንቀሳቀስ አንችልም።", "source": "የኛ ሥርዓት"},
    "MEDIATOR": {"term": "አስታራቂ", "definition": "በክርክር ውስጥ ገለልተኛ አስታራቂ። በክርክር ውስጥ ቀጥተኛ ውይይት አደገኛ ነው።", "source": "የኛ ሥርዓት"},
    "REFERRAL": {"term": "ማጣቀሻ", "definition": "ጉዳይ ወደ ኤጀንሲ ተልኳል፣ አጣዳፊነት፣ ምን ማስተላለፍ። EMERGENCY / URGENT / SOON / ROUTINE።", "source": "የኛ ሥርዓት"},
    "MANDATORY": {"term": "ግዴታ", "definition": "መላክ አለበት፣ ብቻችንን መፍታት አንችልም። ሰው ማረጋገጥ አለበት።", "source": "የኛ ሥርዓት"},
    "ADVERSARIAL": {"term": "ተቃራኒ", "definition": "የራሳችንን መደምደሚያ ለመስበር መሞከር። በትክክል 3 ተቃራኒ ክርክሮች።", "source": "የኛ ሥርዓት"},
    "BIAS": {"term": "አድልኦ", "definition": "ተመርማሪውን መርምር። ምርጫ / ምንጭ / ሥልጣን / ማረጋገጫ / 낙관ነት።", "source": "የኛ ሥርዓት"},
    "HUMAN_IN_LOOP": {"term": "ሰው በ loop ውስጥ", "definition": "ሰው መውሰድ አለበት? AUTO / HUMAN_REVIEW / STOP።", "source": "የኛ ሥርዓት"},
    "EXPLAINABILITY": {"term": "ሊብራራ መቻል", "definition": "ሰው ይህን በ1 አንቀጽ መረዳት ይችላል? ካልሆነ — ሰንሰለት ተሰብሯል።", "source": "የኛ ሥርዓት"},
    "AUDIT": {"term": "ኦዲት", "definition": "ሊቀየር የማይችል መዝገብ። በጭራሽ አይተካ።", "source": "የኛ ሥርዓት"},
    "PRECEDENT": {"term": "ቅድመ ምሳሌ", "definition": "ከቀደሙ ጉዳዮች ምን ተማርን? ከታሪክ የተገኘ እውነተኛ የመሠረት መጠን።", "source": "የኛ ሥርዓት"},
    "SCENARIO": {"term": "ሁኔታ", "definition": "ካልተሳሳትን? እርምጃ+ትክክል / እርምጃ+ስህተት / እርምጃ የለም+ስህተት።", "source": "የኛ ሥርዓት"},
    "FALSE_POSITIVE": {"term": "የሐሰት አዎንታዊ", "definition": "እርምጃ ወስደናል፣ ግን ፍርድ FALSE ነበር። የስም ጉዳት፣ የሕግ አደጋ።", "source": "የኛ ሥርዓት"},
    "FALSE_NEGATIVE": {"term": "የሐሰት አሉታዊ", "definition": "እርምጃ አልወሰድንም፣ ግን ፍርድ TRUE ነበር። ጉዳት ደርሷል።", "source": "የኛ ሥርዓት"},
}
```

> Fix when saving `am`: in `BIAS` the word `낙관ነት` is Korean mixed in. Replace it with `አድሎአዊነት`:
> `"BIAS": {"term": "አድልኦ", "definition": "ተመርማሪውን መርምር። ምርጫ / ምንጭ / ሥልጣን / ማረጋገጫ / 낙관ነት።"...}` → use `... / ማረጋገጫ / ብሩህ ተስፋ።`

---

## File 3: `src/glossary/glossary_so.py`

```python
# src/glossary/glossary_so.py
# Soomaali — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "U Hoggaansanaanta", "definition": "Raacitaanka sharciga, xeerarka, siyaasadaha lagu dabaqi karo.", "source": "Qeexitaankayaga"},
    "NORM": {"term": "Heer", "definition": "Sharci, xeer, siyaasad, halbeeg, heshiis — unug la raaco.", "source": "Qeexitaankayaga"},
    "JURISDICTION": {"term": "Awoodda Xukunka", "definition": "Sharciga waddan / gobolkee la dabaqo. RU / EU / US / GLOBAL.", "source": "Qeexitaankayaga"},
    "ANALYSIS_DEPTH": {"term": "Qotada Falanqaynta", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. Hubanti la'aan badan = falanqayn qoto dheer.", "source": "Nidaamkayaga"},
    "INFO_STATUS": {"term": "Xaaladda Macluumaadka", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. Ma haysanaa in ku filan oo lagu go'aamiyo?", "source": "Nidaamkayaga"},
    "FACT_CHECK": {"term": "Hubinta Xaqiiqda", "definition": "Qiimee sheegasho la hubin karo oo wata caddayn la soo saari karo. Waligaa ha qiimeyn baaragaraaf.", "source": "IFCN"},
    "VERDICT": {"term": "Xukun", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "Caddayn", "definition": "Aasaasi > Labaad > Saddexaad. Xigasho sax ah, ma aha soo koobid.", "source": "IFCN"},
    "TRIANGULATION": {"term": "Saddex-geesood", "definition": "Ugu yaraan 2 ilo madax-bannaan, oo leh habab, dhiirigelin, aragtiyo kala duwan.", "source": "OSINT"},
    "UNCERTAINTY": {"term": "Hubanti La'aan", "definition": "Qiyaas kasta = Qiime + Kala Duwanaansho + Kalsooni + Sababta Aan U Ogeyn.", "source": "Nidaamkayaga"},
    "SOURCE_CREDIBILITY": {"term": "Kalsoonida Isha", "definition": "Dhibic kasta il: taariikh, dhiirigelin, hab, madax-bannaani.", "source": "Nidaamkayaga"},
    "KNOWN_KNOWN": {"term": "La Yaqaan La Yaqaan", "definition": "Waan ognahay inaan ognahay. Saamaynta waa la xaqiijiyay.", "source": "Matrix-ka Rumsfeld"},
    "KNOWN_UNKNOWN": {"term": "La Yaqaan Aan La Aqoon", "definition": "Waan ognahay inaanan aqoon. Su'aal gaar ah, jawaab ma leh.", "source": "Matrix-ka Rumsfeld"},
    "UNKNOWN_KNOWN": {"term": "Aan La Aqoon La Yaqaan", "definition": "Ma ogin inaan ognahay. Aqoonta waxay ku jirtaa ururka, weli nama soo gaarin.", "source": "Matrix-ka Rumsfeld"},
    "UNKNOWN_UNKNOWN": {"term": "Aan La Aqoon Aan La Aqoon", "definition": "Ma ogin inaanan aqoon. Meel indho la'aan.", "source": "Matrix-ka Rumsfeld"},
    "EMERGENT": {"term": "Soo Baxa", "definition": "Natiijada isdhexgalka qaybaha, lagama saadaalin karo hal qayb.", "source": "Nidaamkayaga"},
    "RISK": {"term": "Khatar", "definition": "Saamaynta hubanti la'aanta ee ujeedooyinka. Khatar = Suurtagalnimada × Darnaanta.", "source": "ISO 31000"},
    "HARM": {"term": "Waxyeelo", "definition": "Waxyeelo gaar ah: Maaliyadeed, Asturnaanta, Badbaadada, Sharci, Sumcad.", "source": "Nidaamkayaga"},
    "SEVERITY": {"term": "Darnaanta", "definition": "Haddii waxyeelo dhacdo, intee in le'eg ayay xun tahay: 1-5.", "source": "Nidaamkayaga"},
    "LIKELIHOOD": {"term": "Suurtagalnimada", "definition": "Fursadda dhacitaanka.", "source": "ISO 31000"},
    "MITIGATION": {"term": "Yareynta", "definition": "Yaree / Ciribtiro / Wareeji / Ogaado khatarta.", "source": "Nidaamkayaga"},
    "REVERSIBILITY": {"term": "La Noqon Karo", "definition": "Waxyeelada ma la celin karaa? Si Buuxda / Qayb / Aan La Celin Karin.", "source": "Nidaamkayaga"},
    "HAZARD_SOURCE": {"term": "Isha Khatarta", "definition": "Wax keeni kara waxyeelo: Dad, Tiknoolajiyad, Xog, Habraac, Dibadda, Qaab-dhismeed, Macluumaad.", "source": "Nidaamkayaga"},
    "HARM_CHAIN": {"term": "Silsiladda Waxyeelada", "definition": "Isha → Kiciye → Waddo → Nuglaansho → Waxyeelo.", "source": "Nidaamkayaga"},
    "BREAKPOINT": {"term": "Meesha Jabka", "definition": "Halkee ugu jaban ee lagu jabin karo silsiladda: isha / kiciye / waddo / nuglaansho.", "source": "Nidaamkayaga"},
    "CASCADE": {"term": "Dhaadheer", "definition": "Waxyeelo mid waxay jiidataa mid kale. Soo-gaadhis: Toos / Dadban / Urursan / Dhaadheer.", "source": "Nidaamkayaga"},
    "BASE_RATE": {"term": "Heerka Saldhigga", "definition": "Suurtagalnimada ka hor caddaynta. Guud ahaan, immisa jeer ayay tani dhacdaa?", "source": "Bayes"},
    "BAYES_THEOREM": {"term": "Aragtida Bayes", "definition": "Hor → Caddayn → Dambe. P(A|B) = P(B|A) × P(A) / P(B).", "source": "Bayes"},
    "EXPECTED_VALUE": {"term": "Qiimaha La Filayo", "definition": "P × Qiime. Go'aanku ma aha «P waa weyn yahay», ee «Faa'iido > Khasaare?».", "source": "Nidaamkayaga"},
    "EXPECTED_LOSS": {"term": "Khasaaraha La Filayo", "definition": "P × Saamayn.", "source": "Nidaamkayaga"},
    "OPTIMISM_BIAS": {"term": "Eexda Rajada", "definition": "Milkiilaha fikradda wuxuu qiimeeyaa P(guusha) ka sarreeya xaqiiqda. Hagaajin LR=0.7.", "source": "Nidaamkayaga, N7"},
    "CRIMINAL_LIABILITY": {"term": "Mas'uuliyadda Dembiga", "definition": "Dawlad vs qof, ciqaab, waxay u baahan tahay qaybaha dembiga.", "source": "Qeexitaankayaga"},
    "CIVIL_LIABILITY": {"term": "Mas'uuliyadda Madaniga", "definition": "Dhibane vs qof, magdhow / waxyeelo.", "source": "Qeexitaankayaga"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "Ficil mamnuuc ah / ficil la'aan. Qayb C1-act.", "source": "Sharciga dembiga"},
    "MENS_REA": {"term": "Mens Rea", "definition": "Xaaladda maskaxda: Ula kac / Dayacaad / Taxadar la'aan.", "source": "Sharciga dembiga"},
    "CAUSATION": {"term": "Sababayn", "definition": "Ficilkaygu wuxuu keenay waxyeelo. Xiriir sababeed toos ah.", "source": "Qeexitaankayaga"},
    "FORESEEABILITY": {"term": "La Saadaalin Karo", "definition": "Waxyeelada ma loo saadaalin karayay qof caqli leh?", "source": "Qeexitaankayaga, V5"},
    "DUTY": {"term": "Wajib", "definition": "Sharciga, heshiiska, doorka — ma jirtay wajib ku saabsan dhibanaha?", "source": "Qeexitaankayaga, V1"},
    "CONTACT_PLAN": {"term": "Qorshaha Xiriirka", "definition": "Yaa lala xiriirayaa, siday u kala horreeyaan. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "Nidaamkayaga"},
    "DECISION_MAKER": {"term": "Go'aan Qaate", "definition": "La'aantood, ma ficili karno.", "source": "Nidaamkayaga"},
    "MEDIATOR": {"term": "Dhexdhexaadiye", "definition": "Dhexdhexaadiye dhexdhexaad ah oo ku jira muranka. Wada hadal toos ah oo ku jira muranka waa khatar.", "source": "Nidaamkayaga"},
    "REFERRAL": {"term": "Gudbin", "definition": "Kiis loo diray hay'ad, degdeg, maxaa la wareejinayaa. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "Nidaamkayaga"},
    "MANDATORY": {"term": "Lazim", "definition": "Waa in la gudbiyo, kaligeed ma xallin karno. Qofku waa inuu xaqiijiyo.", "source": "Nidaamkayaga"},
    "ADVERSARIAL": {"term": "Cadowtinimo", "definition": "Isku day inaad jebiso gabagabadaada. Sax 3 dood oo lid ku ah.", "source": "Nidaamkayaga"},
    "BIAS": {"term": "Eex", "definition": "Hubi hubiyaha. Xulasho / Isha / Awoodda Xukunka / Xaqiijin / Rajada.", "source": "Nidaamkayaga"},
    "HUMAN_IN_LOOP": {"term": "Bini'aadam Oo Ku Jira Wareegga", "definition": "Bini'aadamku miyuu la wareegayaa? AUTO / HUMAN_REVIEW / STOP.", "source": "Nidaamkayaga"},
    "EXPLAINABILITY": {"term": "La Sharxi Karo", "definition": "Bini'aadamku ma ku fahmi karaa hal baaragaraaf? Haddii kale — silsiladdu way jabtay.", "source": "Nidaamkayaga"},
    "AUDIT": {"term": "Hisaab Xir", "definition": "Diiwaan aan isbeddelin. Waligaa ha ku qorin dusheeda.", "source": "Nidaamkayaga"},
    "PRECEDENT": {"term": "Hore U Dhacay", "definition": "Maxaan ka barannay kiisaskii hore? Heerka saldhigga dhabta ah ee taariikhda.", "source": "Nidaamkayaga"},
    "SCENARIO": {"term": "Muuqaal", "definition": "Haddii aan qaladnahay? Ficil+Sax / Ficil+Qalad / Ficil La'aan+Qalad.", "source": "Nidaamkayaga"},
    "FALSE_POSITIVE": {"term": "Togan Been Ah", "definition": "Waan ficilnay, laakiin xukunku wuxuu ahaa FALSE. Waxyeelo sumcad, khatar sharci.", "source": "Nidaamkayaga"},
    "FALSE_NEGATIVE": {"term": "Diidmo Been Ah", "definition": "Ma aanaan ficilin, laakiin xukunku wuxuu ahaa TRUE. Waxyeelo ayaa dhacday.", "source": "Nidaamkayaga"},
}
```

---

## File 4: `src/glossary/glossary_ne.py`

```python
# src/glossary/glossary_ne.py
# नेपाली — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "अनुपालन", "definition": "लागू हुने कानुन, नियम, नीति पालना गर्नु।", "source": "हाम्रो परिभाषा"},
    "NORM": {"term": "मानक", "definition": "कानुन, नियम, नीति, मानक, सम्झौता — पालना गर्नुपर्ने एकाइ।", "source": "हाम्रो परिभाषा"},
    "JURISDICTION": {"term": "क्षेत्राधिकार", "definition": "कुन देश / क्षेत्रको कानुन लागू हुन्छ। RU / EU / US / GLOBAL।", "source": "हाम्रो परिभाषा"},
    "ANALYSIS_DEPTH": {"term": "विश्लेषणको गहिराइ", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT। बढी अनिश्चितता = गहिरो विश्लेषण।", "source": "हाम्रो प्रणाली"},
    "INFO_STATUS": {"term": "जानकारीको स्थिति", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED। निर्णयका लागि पर्याप्त छ?", "source": "हाम्रो प्रणाली"},
    "FACT_CHECK": {"term": "तथ्य जाँच", "definition": "पुन:उत्पादन योग्य प्रमाणले जाँच योग्य दावीलाई रेट गर्नुहोस्। कहिल्यै अनुच्छेद रेट नगर्नुहोस्।", "source": "IFCN"},
    "VERDICT": {"term": "फैसला", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED। ClaimReview 1-5।", "source": "ClaimReview"},
    "EVIDENCE": {"term": "प्रमाण", "definition": "प्राथमिक > द्वितीयक > तृतीयक। सटीक उद्धरण, सारांश होइन।", "source": "IFCN"},
    "TRIANGULATION": {"term": "त्रिकोणीकरण", "definition": "कम्तीमा 2 स्वतन्त्र स्रोत, फरक विधि, प्रोत्साहन, दृष्टिकोणबाट।", "source": "OSINT"},
    "UNCERTAINTY": {"term": "अनिश्चितता", "definition": "हरेक अनुमान = मूल्य + दायरा + विश्वास + किन थाहा छैन।", "source": "हाम्रो प्रणाली"},
    "SOURCE_CREDIBILITY": {"term": "स्रोत विश्वसनीयता", "definition": "प्रति स्रोत स्कोर: ट्र्याक रेकर्ड, प्रोत्साहन, विधि, स्वतन्त्रता।", "source": "हाम्रो प्रणाली"},
    "KNOWN_KNOWN": {"term": "ज्ञात ज्ञात", "definition": "हामीलाई थाहा छ कि हामीलाई थाहा छ। प्रभाव प्रमाणित।", "source": "रम्सफेल्ड म्याट्रिक्स"},
    "KNOWN_UNKNOWN": {"term": "ज्ञात अज्ञात", "definition": "हामीलाई थाहा छ कि हामीलाई थाहा छैन। ठोस प्रश्न, कुनै जवाफ छैन।", "source": "रम्सफेल्ड म्याट्रिक्स"},
    "UNKNOWN_KNOWN": {"term": "अज्ञात ज्ञात", "definition": "हामीलाई थाहा छैन कि हामीलाई थाहा छ। ज्ञान संस्थामा छ, अझै हामीसम्म आएको छैन।", "source": "रम्सफेल्ड म्याट्रिक्स"},
    "UNKNOWN_UNKNOWN": {"term": "अज्ञात अज्ञात", "definition": "हामीलाई थाहा छैन कि हामीलाई थाहा छैन। अन्धो बिन्दु।", "source": "रम्सफेल्ड म्याट्रिक्स"},
    "EMERGENT": {"term": "उभरिँदो", "definition": "भागहरूको अन्तरक्रियाको परिणाम, एउटा भागबाट पूर्वानुमान गर्न सकिँदैन।", "source": "हाम्रो प्रणाली"},
    "RISK": {"term": "जोखिम", "definition": "उद्देश्यहरूमा अनिश्चितताको प्रभाव। जोखिम = सम्भावना × गम्भीरता।", "source": "ISO 31000"},
    "HARM": {"term": "हानि", "definition": "ठोस क्षति: वित्तीय, गोपनीयता, सुरक्षा, कानुनी, प्रतिष्ठा।", "source": "हाम्रो प्रणाली"},
    "SEVERITY": {"term": "गम्भीरता", "definition": "हानि भयो भने कति नराम्रो: 1-5।", "source": "हाम्रो प्रणाली"},
    "LIKELIHOOD": {"term": "सम्भावना", "definition": "हुने सम्भावना।", "source": "ISO 31000"},
    "MITIGATION": {"term": "शमन", "definition": "जोखिम घटाउनुहोस् / हटाउनुहोस् / स्थानान्तरण गर्नुहोस् / पत्ता लगाउनुहोस्।", "source": "हाम्रो प्रणाली"},
    "REVERSIBILITY": {"term": "प्रतिवर्त्यता", "definition": "हानिलाई उल्टाउन सकिन्छ? पूर्ण रूपमा / आंशिक / अपरिवर्तनीय।", "source": "हाम्रो प्रणाली"},
    "HAZARD_SOURCE": {"term": "खतरा स्रोत", "definition": "हानि पुर्‍याउन सक्ने कुरा: मानव, प्रविधि, डाटा, प्रक्रिया, बाह्य, संरचना, जानकारी।", "source": "हाम्रो प्रणाली"},
    "HARM_CHAIN": {"term": "हानि शृङ्खला", "definition": "स्रोत → ट्रिगर → मार्ग → भेद्यता → हानि।", "source": "हाम्रो प्रणाली"},
    "BREAKPOINT": {"term": "ब्रेकपोइन्ट", "definition": "शृङ्खला सबैभन्दा सस्तोमा कहाँ तोड्ने: स्रोत / ट्रिगर / मार्ग / भेद्यता।", "source": "हाम्रो प्रणाली"},
    "CASCADE": {"term": "क्यास्केड", "definition": "एउटा हानिले अर्कोलाई तान्छ। एक्सपोजर: प्रत्यक्ष / अप्रत्यक्ष / संचयी / क्यास्केड।", "source": "हाम्रो प्रणाली"},
    "BASE_RATE": {"term": "आधार दर", "definition": "प्रमाणभन्दा अघिको सम्भावना। सामान्यतया यो कति पटक हुन्छ?", "source": "बेयस"},
    "BAYES_THEOREM": {"term": "बेयस प्रमेय", "definition": "पूर्व → प्रमाण → पश्च। P(A|B) = P(B|A) × P(A) / P(B)।", "source": "बेयस"},
    "EXPECTED_VALUE": {"term": "अपेक्षित मूल्य", "definition": "P × मूल्य। निर्णय «P ठूलो छ» होइन, «लाभ > हानि?» हो।", "source": "हाम्रो प्रणाली"},
    "EXPECTED_LOSS": {"term": "अपेक्षित हानि", "definition": "P × प्रभाव।", "source": "हाम्रो प्रणाली"},
    "OPTIMISM_BIAS": {"term": "आशावाद पूर्वाग्रह", "definition": "विचारका मालिकले P(सफलता) लाई वास्तविकताभन्दा बढी आँक्छन्। LR=0.7 ले क्यालिब्रेट गर्नुहोस्।", "source": "हाम्रो प्रणाली, N7"},
    "CRIMINAL_LIABILITY": {"term": "आपराधिक दायित्व", "definition": "राज्य बनाम व्यक्ति, दण्ड, अपराध तत्वहरू आवश्यक।", "source": "हाम्रो परिभाषा"},
    "CIVIL_LIABILITY": {"term": "नागरिक दायित्व", "definition": "पीडित बनाम व्यक्ति, क्षतिपूर्ति / क्षति।", "source": "हाम्रो परिभाषा"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "निषेधित कार्य / चूक। तत्व C1-act।", "source": "आपराधिक कानुन"},
    "MENS_REA": {"term": "Mens Rea", "definition": "मानसिक स्थिति: इरादतन / लापरवाही / लापरवाह।", "source": "आपराधिक कानुन"},
    "CAUSATION": {"term": "कारणता", "definition": "मेरो कार्यले हानि ल्यायो। प्रत्यक्ष कारण सम्बन्ध।", "source": "हाम्रो परिभाषा"},
    "FORESEEABILITY": {"term": "पूर्वानुमेयता", "definition": "उचित व्यक्तिका लागि हानि पूर्वानुमेय थियो?", "source": "हाम्रो परिभाषा, V5"},
    "DUTY": {"term": "कर्तव्य", "definition": "कानुन, सम्झौता, भूमिकाबाट पीडितप्रति कर्तव्य थियो?", "source": "हाम्रो परिभाषा, V1"},
    "CONTACT_PLAN": {"term": "सम्पर्क योजना", "definition": "कसलाई सम्पर्क गर्ने, कुन क्रममा। MUST / SHOULD / OPTIONAL / DEFER / DO_NOT।", "source": "हाम्रो प्रणाली"},
    "DECISION_MAKER": {"term": "निर्णयकर्ता", "definition": "तिनीहरूबिना हामी कार्य गर्न सक्दैनौं।", "source": "हाम्रो प्रणाली"},
    "MEDIATOR": {"term": "मध्यस्थ", "definition": "विवादमा तटस्थ मध्यस्थ। विवादमा प्रत्यक्ष कुरा खतरनाक छ।", "source": "हाम्रो प्रणाली"},
    "REFERRAL": {"term": "रेफरल", "definition": "मुद्दा एजेन्सीलाई पठाइयो, तात्कालिकता, के स्थानान्तरण गर्ने। EMERGENCY / URGENT / SOON / ROUTINE।", "source": "हाम्रो प्रणाली"},
    "MANDATORY": {"term": "अनिवार्य", "definition": "अवश्य पठाउनुहोस्, एक्लै समाधान गर्न सक्दैनौं। मानवले पुष्टि गर्नुपर्छ।", "source": "हाम्रो प्रणाली"},
    "ADVERSARIAL": {"term": "प्रतिकूल", "definition": "आफ्नै निष्कर्ष तोड्ने प्रयास गर्नुहोस्। ठ्याक्कै 3 प्रतिवाद।", "source": "हाम्रो प्रणाली"},
    "BIAS": {"term": "पूर्वाग्रह", "definition": "जाँचकर्ताको जाँच गर्नुहोस्। चयन / स्रोत / क्षेत्राधिकार / पुष्टि / आशावाद।", "source": "हाम्रो प्रणाली"},
    "HUMAN_IN_LOOP": {"term": "लुपमा मानव", "definition": "मानवले सम्हाल्नुपर्छ? AUTO / HUMAN_REVIEW / STOP।", "source": "हाम्रो प्रणाली"},
    "EXPLAINABILITY": {"term": "व्याख्यात्मकता", "definition": "के मानवले यसलाई 1 अनुच्छेदमा बुझ्न सक्छ? होइन भने — शृङ्खला टुटेको छ।", "source": "हाम्रो प्रणाली"},
    "AUDIT": {"term": "अडिट", "definition": "अपरिवर्तनीय लग। कहिल्यै ओभरराइट नगर्नुहोस्।", "source": "हाम्रो प्रणाली"},
    "PRECEDENT": {"term": "पूर्ववर्ती", "definition": "विगतका मुद्दाहरूबाट हामीले के सिक्यौं? इतिहासबाट वास्तविक आधार दर।", "source": "हाम्रो प्रणाली"},
    "SCENARIO": {"term": "परिदृश्य", "definition": "यदि हामी गलत छौं भने? कार्य+सही / कार्य+गलत / कार्य छैन+गलत।", "source": "हाम्रो प्रणाली"},
    "FALSE_POSITIVE": {"term": "मिथ्या सकारात्मक", "definition": "हामीले कार्य गर्‍यौं, तर फैसला FALSE थियो। प्रतिष्ठा क्षति, कानुनी जोखिम।", "source": "हाम्रो प्रणाली"},
    "FALSE_NEGATIVE": {"term": "मिथ्या नकारात्मक", "definition": "हामीले कार्य गरेनौं, तर फैसला TRUE थियो। हानि भयो।", "source": "हाम्रो प्रणाली"},
}
```

---

## File 5: `src/glossary/glossary_si.py`

```python
# src/glossary/glossary_si.py
# සිංහල — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "අනුකූලතාව", "definition": "අදාළ නීතිය, රීති, ප්‍රතිපත්ති අනුගමනය කිරීම.", "source": "අපගේ අර්ථ දැක්වීම"},
    "NORM": {"term": "සම්මතය", "definition": "නීතිය, රීතිය, ප්‍රතිපත්තිය, ප්‍රමිතිය, ගිවිසුම — අනුගමනය කළ යුතු ඒකකය.", "source": "අපගේ අර්ථ දැක්වීම"},
    "JURISDICTION": {"term": "අධිකරණ බලය", "definition": "කුමන රටක / කලාපයක නීතිය අදාළ වේද. RU / EU / US / GLOBAL.", "source": "අපගේ අර්ථ දැක්වීම"},
    "ANALYSIS_DEPTH": {"term": "විශ්ලේෂණ ගැඹුර", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. වැඩි අවිනිශ්චිතතාව = ගැඹුරු විශ්ලේෂණය.", "source": "අපගේ පද්ධතිය"},
    "INFO_STATUS": {"term": "තොරතුරු තත්ත්වය", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. තීරණය කිරීමට ප්‍රමාණවත්ද?", "source": "අපගේ පද්ධතිය"},
    "FACT_CHECK": {"term": "කරුණු පරීක්ෂාව", "definition": "ප්‍රතිනිෂ්පාදනය කළ හැකි සාක්ෂි සහිතව පරීක්ෂා කළ හැකි ප්‍රකාශයක් ශ්‍රේණිගත කරන්න. කිසි විටෙක ඡේදයක් ශ්‍රේණිගත නොකරන්න.", "source": "IFCN"},
    "VERDICT": {"term": "තීන්දුව", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "සාක්ෂි", "definition": "ප්‍රාථමික > ද්විතීයික > තෘතීයික. නිවැරදි උපුටා දැක්වීම, සාරාංශයක් නොවේ.", "source": "IFCN"},
    "TRIANGULATION": {"term": "ත්‍රිකෝණාකරණය", "definition": "අවම වශයෙන් ස්වාධීන මූලාශ්‍ර 2ක්, වෙනස් ක්‍රම, දිරිගැන්වීම්, දෘෂ්ටිකෝණවලින්.", "source": "OSINT"},
    "UNCERTAINTY": {"term": "අවිනිශ්චිතතාව", "definition": "සෑම ඇස්තමේන්තුවක්ම = අගය + පරාසය + විශ්වාසය + ඇයි නොදන්නේ.", "source": "අපගේ පද්ධතිය"},
    "SOURCE_CREDIBILITY": {"term": "මූලාශ්‍ර විශ්වසනීයත්වය", "definition": "මූලාශ්‍රයකට ලකුණු: වාර්තාව, දිරිගැන්වීම, ක්‍රමය, ස්වාධීනත්වය.", "source": "අපගේ පද්ධතිය"},
    "KNOWN_KNOWN": {"term": "දන්නා දන්නා", "definition": "අපි දන්නවා අපි දන්නවා කියලා. බලපෑම තහවුරුයි.", "source": "රම්ස්ෆෙල්ඩ් න්‍යාසය"},
    "KNOWN_UNKNOWN": {"term": "දන්නා නොදන්නා", "definition": "අපි දන්නවා අපි නොදන්නවා කියලා. නිශ්චිත ප්‍රශ්නයක්, පිළිතුරක් නැහැ.", "source": "රම්ස්ෆෙල්ඩ් න්‍යාසය"},
    "UNKNOWN_KNOWN": {"term": "නොදන්නා දන්නා", "definition": "අපි දන්නවා කියලා අපි දන්නේ නැහැ. දැනුම සංවිධානයේ තියෙනවා, තවම අපට ඇවිත් නැහැ.", "source": "රම්ස්ෆෙල්ඩ් න්‍යාසය"},
    "UNKNOWN_UNKNOWN": {"term": "නොදන්නා නොදන්නා", "definition": "අපි නොදන්නවා කියලා අපි දන්නේ නැහැ. අන්ධ ලක්ෂ්‍යය.", "source": "රම්ස්ෆෙල්ඩ් න්‍යාසය"},
    "EMERGENT": {"term": "මතු වන", "definition": "කොටස්වල අන්තර්ක්‍රියාවේ ප්‍රතිඵලය, එක් කොටසකින් පුරෝකථනය කළ නොහැක.", "source": "අපගේ පද්ධතිය"},
    "RISK": {"term": "අවදානම", "definition": "ඉලක්ක මත අවිනිශ්චිතතාවයේ බලපෑම. අවදානම = සම්භාවිතාව × බරපතලකම.", "source": "ISO 31000"},
    "HARM": {"term": "හානිය", "definition": "නිශ්චිත හානිය: මූල්‍ය, පෞද්ගලිකත්වය, ආරක්ෂාව, නීතිමය, කීර්තිය.", "source": "අපගේ පද්ධතිය"},
    "SEVERITY": {"term": "බරපතලකම", "definition": "හානිය සිදුවුවහොත් කොතරම් නරකද: 1-5.", "source": "අපගේ පද්ධතිය"},
    "LIKELIHOOD": {"term": "සම්භාවිතාව", "definition": "සිදුවීමේ අවස්ථාව.", "source": "ISO 31000"},
    "MITIGATION": {"term": "අවම කිරීම", "definition": "අවදානම අඩු කරන්න / ඉවත් කරන්න / මාරු කරන්න / හඳුනා ගන්න.", "source": "අපගේ පද්ධතිය"},
    "REVERSIBILITY": {"term": "ආපසු හැරවීමේ හැකියාව", "definition": "හානිය ආපසු හැරවිය හැකිද? සම්පූර්ණයෙන් / අර්ධ වශයෙන් / ආපසු හැරවිය නොහැක.", "source": "අපගේ පද්ධතිය"},
    "HAZARD_SOURCE": {"term": "අනතුරු මූලාශ්‍රය", "definition": "හානි කළ හැකි දෙය: මිනිසා, තාක්ෂණය, දත්ත, ක්‍රියාවලිය, බාහිර, ව්‍යුහය, තොරතුරු.", "source": "අපගේ පද්ධතිය"},
    "HARM_CHAIN": {"term": "හානි දාමය", "definition": "මූලාශ්‍රය → ප්‍රේරකය → මාර්ගය → අවදානම → හානිය.", "source": "අපගේ පද්ධතිය"},
    "BREAKPOINT": {"term": "බිඳුම් ලක්ෂ්‍යය", "definition": "දාමය ලාභම කොතැනද කඩන්නේ: මූලාශ්‍රය / ප්‍රේරකය / මාර්ගය / අවදානම.", "source": "අපගේ පද්ධතිය"},
    "CASCADE": {"term": "කැස්කේඩ්", "definition": "එක් හානියක් තවත් එකක් අදියි. නිරාවරණය: සෘජු / වක්‍ර / සමුච්චිත / කැස්කේඩ්.", "source": "අපගේ පද්ධතිය"},
    "BASE_RATE": {"term": "මූලික අනුපාතය", "definition": "සාක්ෂිවලට පෙර සම්භාවිතාව. සාමාන්‍යයෙන් මෙය කොපමණ වාරයක් සිදුවේද?", "source": "බේස්"},
    "BAYES_THEOREM": {"term": "බේස් ප්‍රමේයය", "definition": "පෙර → සාක්ෂි → පසු. P(A|B) = P(B|A) × P(A) / P(B).", "source": "බේස්"},
    "EXPECTED_VALUE": {"term": "අපේක්ෂිත අගය", "definition": "P × අගය. තීරණය «P විශාලයි» නොවේ, «වාසිය > පාඩුවද?»", "source": "අපගේ පද්ධතිය"},
    "EXPECTED_LOSS": {"term": "අපේක්ෂිත පාඩුව", "definition": "P × බලපෑම.", "source": "අපගේ පද්ධතිය"},
    "OPTIMISM_BIAS": {"term": "ශුභවාදී නැඹුරුව", "definition": "අදහසේ හිමිකරු P(සාර්ථකත්වය) යථාර්ථයට වඩා වැඩියෙන් ඇගයයි. LR=0.7 සමඟ ක්‍රමාංකනය කරන්න.", "source": "අපගේ පද්ධතිය, N7"},
    "CRIMINAL_LIABILITY": {"term": "අපරාධ වගකීම", "definition": "රාජ්‍යය vs පුද්ගලයා, දඬුවම, අපරාධ අංග අවශ්‍යයි.", "source": "අපගේ අර්ථ දැක්වීම"},
    "CIVIL_LIABILITY": {"term": "සිවිල් වගකීම", "definition": "වින්දිතයා vs පුද්ගලයා, වන්දි / හානි.", "source": "අපගේ අර්ථ දැක්වීම"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "තහනම් ක්‍රියාව / අක්‍රියතාව. අංගය C1-act.", "source": "අපරාධ නීතිය"},
    "MENS_REA": {"term": "Mens Rea", "definition": "මානසික තත්ත්වය: හිතාමතා / නොසැලකිලිමත් / නොසැලකිලිමත්.", "source": "අපරාධ නීතිය"},
    "CAUSATION": {"term": "හේතුකාරකය", "definition": "මගේ ක්‍රියාව හානිය ගෙනාවා. සෘජු හේතු සම්බන්ධය.", "source": "අපගේ අර්ථ දැක්වීම"},
    "FORESEEABILITY": {"term": "පුරෝකථනය කළ හැකි බව", "definition": "සාධාරණ පුද්ගලයෙකුට හානිය පුරෝකථනය කළ හැකිද?", "source": "අපගේ අර්ථ දැක්වීම, V5"},
    "DUTY": {"term": "රාජකාරිය", "definition": "නීතිය, ගිවිසුම, භූමිකාව අනුව වින්දිතයාට රාජකාරියක් තිබුණාද?", "source": "අපගේ අර්ථ දැක්වීම, V1"},
    "CONTACT_PLAN": {"term": "සම්බන්ධතා සැලැස්ම", "definition": "කාට සම්බන්ධ විය යුතුද, කුමන අනුපිළිවෙලින්ද. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "අපගේ පද්ධතිය"},
    "DECISION_MAKER": {"term": "තීරණ ගන්නා", "definition": "ඔවුන් නොමැතිව අපට ක්‍රියා කළ නොහැක.", "source": "අපගේ පද්ධතිය"},
    "MEDIATOR": {"term": "මැදිහත්කරු", "definition": "ආරවුලකදී මධ්‍යස්ථ මැදිහත්කරු. ආරවුලකදී සෘජු කතා භයානකයි.", "source": "අපගේ පද්ධතිය"},
    "REFERRAL": {"term": "යොමු කිරීම", "definition": "නඩුව ආයතනයකට යවන ලදී, හදිසිය, කුමක් මාරු කළ යුතුද. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "අපගේ පද්ධතිය"},
    "MANDATORY": {"term": "අනිවාර්ය", "definition": "අනිවාර්යයෙන්ම යොමු කළ යුතුයි, තනිවම විසඳිය නොහැක. මිනිසා තහවුරු කළ යුතුයි.", "source": "අපගේ පද්ධතිය"},
    "ADVERSARIAL": {"term": "ප්‍රතිවාදී", "definition": "අපේම නිගමනය බිඳ දැමීමට උත්සාහ කරන්න. හරියටම ප්‍රතිවාදී තර්ක 3ක්.", "source": "අපගේ පද්ධතිය"},
    "BIAS": {"term": "නැඹුරුව", "definition": "පරීක්ෂකයා පරීක්ෂා කරන්න. තේරීම / මූලාශ්‍රය / අධිකරණ බලය / තහවුරු කිරීම / ශුභවාදී බව.", "source": "අපගේ පද්ධතිය"},
    "HUMAN_IN_LOOP": {"term": "ලූපයේ මිනිසා", "definition": "මිනිසා භාර ගත යුතුද? AUTO / HUMAN_REVIEW / STOP.", "source": "අපගේ පද්ධතිය"},
    "EXPLAINABILITY": {"term": "පැහැදිලි කළ හැකි බව", "definition": "මිනිසෙකුට මෙය 1 ඡේදයකින් තේරුම් ගත හැකිද? නැත්නම් — දාමය කැඩිලා.", "source": "අපගේ පද්ධතිය"},
    "AUDIT": {"term": "විනිශ්චය", "definition": "වෙනස් කළ නොහැකි ලොගය. කිසි විටෙක උඩින් ලියන්න එපා.", "source": "අපගේ පද්ධතිය"},
    "PRECEDENT": {"term": "පූර්වාදර්ශය", "definition": "පසුගිය නඩුවලින් අපි ඉගෙන ගත්තේ කුමක්ද? ඉතිහාසයෙන් සැබෑ මූලික අනුපාතය.", "source": "අපගේ පද්ධතිය"},
    "SCENARIO": {"term": "අවස්ථාව", "definition": "අපි වැරදි නම්? ක්‍රියා+නිවැරදි / ක්‍රියා+වැරදි / ක්‍රියා නැත+වැරදි.", "source": "අපගේ පද්ධතිය"},
    "FALSE_POSITIVE": {"term": "ව්‍යාජ ධනාත්මක", "definition": "අපි ක්‍රියා කළා, නමුත් තීන්දුව FALSE. කීර්ති හානිය, නීතිමය අවදානම.", "source": "අපගේ පද්ධතිය"},
    "FALSE_NEGATIVE": {"term": "ව්‍යාජ ඍණාත්මක", "definition": "අපි ක්‍රියා කළේ නැහැ, නමුත් තීන්දුව TRUE. හානිය සිදු වුණා.", "source": "අපගේ පද්ධතිය"},
}
```

---

## File 6: `src/glossary/glossary_my.py`

```python
# src/glossary/glossary_my.py
# မြန်မာ — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "လိုက်နာမှု", "definition": "သက်ဆိုင်သော ဥပဒေ၊ စည်းမျဉ်း၊ မူဝါဒကို လိုက်နာခြင်း။", "source": "ကျွန်ုပ်တို့ အဓိပ္ပာယ်"},
    "NORM": {"term": "စံနှုန်း", "definition": "ဥပဒေ၊ စည်းမျဉ်း၊ မူဝါဒ၊ စံချိန်၊ စာချုပ် — လိုက်နာရမည့် ယူနစ်။", "source": "ကျွန်ုပ်တို့ အဓိပ္ပာယ်"},
    "JURISDICTION": {"term": "တရားစီရင်ပိုင်ခွင့်", "definition": "ဘယ်နိုင်ငံ / ဒေသရဲ့ ဥပဒေ သက်ရောက်သလဲ။ RU / EU / US / GLOBAL။", "source": "ကျွန်ုပ်တို့ အဓိပ္ပာယ်"},
    "ANALYSIS_DEPTH": {"term": "ခွဲခြမ်းစိတ်ဖြာမှု အနက်", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT။ မသေချာမှု များလေ = ပိုနက်ရှိုင်းသော ခွဲခြမ်းစိတ်ဖြာမှု။", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "INFO_STATUS": {"term": "အချက်အလက် အခြေအနေ", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED။ ဆုံးဖြတ်ဖို့ လုံလောက်လား။", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "FACT_CHECK": {"term": "အချက်အလက် စစ်ဆေးခြင်း", "definition": "ပြန်ထုတ်လုပ်နိုင်သော အထောက်အထားဖြင့် စစ်ဆေးနိုင်သော အဆိုကို အဆင့်သတ်မှတ်ပါ။ စာပိုဒ်တစ်ခုလုံးကို ဘယ်တော့မှ အဆင့်မသတ်မှတ်ပါနှင့်။", "source": "IFCN"},
    "VERDICT": {"term": "စီရင်ချက်", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED။ ClaimReview 1-5။", "source": "ClaimReview"},
    "EVIDENCE": {"term": "အထောက်အထား", "definition": "မူလ > ဒုတိယ > တတိယ။ တိကျသော ကိုးကားချက်၊ အကျဉ်းချုပ် မဟုတ်။", "source": "IFCN"},
    "TRIANGULATION": {"term": "တြိဂံ အတည်ပြုခြင်း", "definition": "အနည်းဆုံး လွတ်လပ်သော ရင်းမြစ် ၂ ခု၊ မတူညီသော နည်းလမ်း၊ လှုံ့ဆော်မှု၊ ရှုထောင့်များ။", "source": "OSINT"},
    "UNCERTAINTY": {"term": "မသေချာမှု", "definition": "ခန့်မှန်းချက်တိုင်း = တန်ဖိုး + အပိုင်းအခြား + ယုံကြည်မှု + ဘာကြောင့် မသိတာလဲ။", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "SOURCE_CREDIBILITY": {"term": "ရင်းမြစ် ယုံကြည်စိတ်ချရမှု", "definition": "ရင်းမြစ်တစ်ခုချင်းစီအတွက် ရမှတ်: မှတ်တမ်း၊ လှုံ့ဆော်မှု၊ နည်းလမ်း၊ လွတ်လပ်မှု။", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "KNOWN_KNOWN": {"term": "သိသော သိသော", "definition": "ကျွန်ုပ်တို့ သိတယ်ဆိုတာ ကျွန်ုပ်တို့ သိတယ်။ သက်ရောက်မှု အတည်ပြုပြီးပြီ။", "source": "Rumsfeld Matrix"},
    "KNOWN_UNKNOWN": {"term": "သိသော မသိသော", "definition": "ကျွန်ုပ်တို့ မသိဘူးဆိုတာ ကျွန်ုပ်တို့ သိတယ်။ တိကျသော မေးခွန်း ရှိတယ်၊ အဖြေ မရှိဘူး။", "source": "Rumsfeld Matrix"},
    "UNKNOWN_KNOWN": {"term": "မသိသော သိသော", "definition": "ကျွန်ုပ်တို့ သိတယ်ဆိုတာ ကျွန်ုပ်တို့ မသိဘူး။ အသိပညာ အဖွဲ့အစည်းမှာ ရှိတယ်၊ ကျွန်ုပ်တို့ဆီ မရောက်သေးဘူး။", "source": "Rumsfeld Matrix"},
    "UNKNOWN_UNKNOWN": {"term": "မသိသော မသိသော", "definition": "ကျွန်ုပ်တို့ မသိဘူးဆိုတာ ကျွန်ုပ်တို့ မသိဘူး။ မျက်စိကွယ်သော အစက်။", "source": "Rumsfeld Matrix"},
    "EMERGENT": {"term": "ပေါ်ထွက်လာသော", "definition": "အစိတ်အပိုင်းများ အပြန်အလှန် ဆက်သွယ်မှု၏ ရလဒ်၊ အစိတ်အပိုင်းတစ်ခုတည်းကနေ ခန့်မှန်းလို့ မရဘူး။", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "RISK": {"term": "အန္တရာယ်", "definition": "ရည်မှန်းချက်များအပေါ် မသေချာမှု၏ သက်ရောက်မှု။ အန္တရာယ် = ဖြစ်နိုင်ခြေ × ပြင်းထန်မှု။", "source": "ISO 31000"},
    "HARM": {"term": "ထိခိုက်မှု", "definition": "တိကျသော ပျက်စီးမှု: ငွေကြေး၊ ကိုယ်ရေးကိုယ်တာ၊ ဘေးကင်းရေး၊ ဥပဒေ၊ ဂုဏ်သတင်း။", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "SEVERITY": {"term": "ပြင်းထန်မှု", "definition": "ထိခိုက်မှု ဖြစ်ခဲ့ရင် ဘယ်လောက် ဆိုးသလဲ: 1-5။", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "LIKELIHOOD": {"term": "ဖြစ်နိုင်ခြေ", "definition": "ဖြစ်နိုင်တဲ့ အခွင့်အလမ်း။", "source": "ISO 31000"},
    "MITIGATION": {"term": "လျော့ပါးစေခြင်း", "definition": "အန္တရာယ်ကို လျှော့ချ / ဖယ်ရှား / လွှဲပြောင်း / ရှာဖွေ။", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "REVERSIBILITY": {"term": "ပြန်လှန်နိုင်မှု", "definition": "ထိခိုက်မှုကို ပြန်ပြင်လို့ ရလား။ လုံးဝ / တစ်စိတ်တစ်ပိုင်း / ပြန်ပြင်လို့ မရဘူး။", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "HAZARD_SOURCE": {"term": "အန္တရာယ် ရင်းမြစ်", "definition": "ထိခိုက်မှု ဖြစ်စေနိုင်သော အရာ: လူ၊ နည်းပညာ၊ ဒေတာ၊ လုပ်ငန်းစဉ်၊ ပြင်ပ၊ ဖွဲ့စည်းပုံ၊ အချက်အလက်။", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "HARM_CHAIN": {"term": "ထိခိုက်မှု ကွင်းဆက်", "definition": "ရင်းမြစ် → အစပျိုး → လမ်းကြောင်း → အားနည်းချက် → ထိခိုက်မှု။", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "BREAKPOINT": {"term": "ဖြတ်တောက်သည့် အမှတ်", "definition": "ကွင်းဆက်ကို အဈေးအသက်သာဆုံး ဘယ်မှာ ဖြတ်မလဲ: ရင်းမြစ် / အစပျိုး / လမ်းကြောင်း / အားနည်းချက်။", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "CASCADE": {"term": "အဆင့်ဆင့်", "definition": "ထိခိုက်မှုတစ်ခုက နောက်တစ်ခုကို ဆွဲခေါ်တယ်။ ထိတွေ့မှု: တိုက်ရိုက် / သွယ်ဝိုက် / စုစည်း / အဆင့်ဆင့်။", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "BASE_RATE": {"term": "အခြေခံနှုန်း", "definition": "အထောက်အထားမတိုင်မီ ဖြစ်နိုင်ခြေ။ ယေဘုယျအားဖြင့် ဒါ ဘယ်လောက် မကြာခဏ ဖြစ်သလဲ။", "source": "Bayes"},
    "BAYES_THEOREM": {"term": "Bayes သီအိုရီ", "definition": "အကြို → အထောက်အထား → အပြီး။ P(A|B) = P(B|A) × P(A) / P(B)။", "source": "Bayes"},
    "EXPECTED_VALUE": {"term": "မျှော်လင့်ထားသော တန်ဖိုး", "definition": "P × တန်ဖိုး။ ဆုံးဖြတ်ချက်က «P ကြီးတယ်» မဟုတ်ဘူး၊ «အကျိုး > ဆုံးရှုံးမှု?»", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "EXPECTED_LOSS": {"term": "မျှော်လင့်ထားသော ဆုံးရှုံးမှု", "definition": "P × သက်ရောက်မှု။", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "OPTIMISM_BIAS": {"term": "အကောင်းမြင်သော ဘက်လိုက်မှု", "definition": "အယူအဆ ပိုင်ရှင်က P(အောင်မြင်မှု)ကို အမှန်ထက် ပိုမြင့်အောင် သတ်မှတ်တယ်။ LR=0.7 ဖြင့် ချိန်ညှိပါ။", "source": "ကျွန်ုပ်တို့ စနစ်, N7"},
    "CRIMINAL_LIABILITY": {"term": "ရာဇဝတ်မှု တာဝန်", "definition": "နိုင်ငံတော် vs လူ၊ ပြစ်ဒဏ်၊ ရာဇဝတ်မှု အစိတ်အပိုင်းများ လိုအပ်တယ်။", "source": "ကျွန်ုပ်တို့ အဓိပ္ပာယ်"},
    "CIVIL_LIABILITY": {"term": "တရားမ တာဝန်", "definition": "နစ်နာသူ vs လူ၊ လျော်ကြေး / ပျက်စီးမှု။", "source": "ကျွန်ုပ်တို့ အဓိပ္ပာယ်"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "တားမြစ်ထားသော လုပ်ရပ် / မလုပ်ဆောင်ခြင်း။ အစိတ်အပိုင်း C1-act။", "source": "ရာဇဝတ်ဥပဒေ"},
    "MENS_REA": {"term": "Mens Rea", "definition": "စိတ်အခြေအနေ: ရည်ရွယ်ချက် / ပေါ့ဆမှု / ဂရုမစိုက်မှု။", "source": "ရာဇဝတ်ဥပဒေ"},
    "CAUSATION": {"term": "အကြောင်းရင်းခံမှု", "definition": "ကျွန်ုပ်၏ လုပ်ရပ်က ထိခိုက်မှုကို ဖြစ်စေခဲ့တယ်။ တိုက်ရိုက် အကြောင်းရင်းခံဆက်စပ်မှု။", "source": "ကျွန်ုပ်တို့ အဓိပ္ပာယ်"},
    "FORESEEABILITY": {"term": "ကြိုတင်မြင်နိုင်မှု", "definition": "ကျိုးကြောင်းဆီလျော်သော လူတစ်ယောက်အတွက် ထိခိုက်မှုကို ကြိုတင်မြင်နိုင်ခဲ့သလား။", "source": "ကျွန်ုပ်တို့ အဓိပ္ပာယ်, V5"},
    "DUTY": {"term": "တာဝန်", "definition": "ဥပဒေ၊ စာချုပ်၊ အခန်းကဏ္ဍအရ နစ်နာသူအပေါ် တာဝန် ရှိခဲ့သလား။", "source": "ကျွန်ုပ်တို့ အဓိပ္ပာယ်, V1"},
    "CONTACT_PLAN": {"term": "ဆက်သွယ်ရေး အစီအစဉ်", "definition": "ဘယ်သူ့ကို ဆက်သွယ်မလဲ၊ ဘယ်အစီအစဉ်နဲ့။ MUST / SHOULD / OPTIONAL / DEFER / DO_NOT။", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "DECISION_MAKER": {"term": "ဆုံးဖြတ်ချက် ချမှတ်သူ", "definition": "သူတို့မရှိဘဲ ကျွန်ုပ်တို့ လုပ်ဆောင်လို့ မရဘူး။", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "MEDIATOR": {"term": "ကြားခံသူ", "definition": "အငြင်းပွားမှုတွင် ကြားနေသော ကြားခံသူ။ အငြင်းပွားမှုတွင် တိုက်ရိုက်ပြောဆိုခြင်း အန္တရာယ်ရှိတယ်။", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "REFERRAL": {"term": "လွှဲပြောင်းခြင်း", "definition": "အမှုကို အေဂျင်စီသို့ ပို့လိုက်ပြီ၊ အရေးပေါ်မှု၊ ဘာကို လွှဲပြောင်းမလဲ။ EMERGENCY / URGENT / SOON / ROUTINE။", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "MANDATORY": {"term": "မဖြစ်မနေ", "definition": "မဖြစ်မနေ လွှဲပြောင်းရမယ်၊ တစ်ယောက်တည်း ဖြေရှင်းလို့ မရဘူး။ လူက အတည်ပြုရမယ်။", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "ADVERSARIAL": {"term": "ဆန့်ကျင်ဘက်", "definition": "ကိုယ့်ရဲ့ ကောက်ချက်ကို ဖျက်ဆီးဖို့ ကြိုးစားပါ။ တိတိကျကျ ဆန့်ကျင်ဘက် အငြင်းအခုံ ၃ ခု။", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "BIAS": {"term": "ဘက်လိုက်မှု", "definition": "စစ်ဆေးသူကို စစ်ဆေးပါ။ ရွေးချယ်မှု / ရင်းမြစ် / တရားစီရင်ပိုင်ခွင့် / အတည်ပြုခြင်း / အကောင်းမြင်မှု။", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "HUMAN_IN_LOOP": {"term": "ကွင်းဆက်တွင် လူ", "definition": "လူက တာဝန်ယူသင့်လား။ AUTO / HUMAN_REVIEW / STOP။", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "EXPLAINABILITY": {"term": "ရှင်းပြနိုင်မှု", "definition": "လူက ဒါကို စာပိုဒ် ၁ ခုနဲ့ နားလည်နိုင်လား။ မရရင် — ကွင်းဆက် ပြတ်သွားပြီ။", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "AUDIT": {"term": "စစ်ဆေးခြင်း", "definition": "မပြောင်းလဲနိုင်သော မှတ်တမ်း။ ဘယ်တော့မှ ထပ်ရေးမထားပါနဲ့။", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "PRECEDENT": {"term": "ရှေ့ပြေး", "definition": "အတိတ်က အမှုတွေကနေ ကျွန်ုပ်တို့ ဘာသင်ယူခဲ့သလဲ။ သမိုင်းကနေ အမှန်တကယ် အခြေခံနှုန်း။", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "SCENARIO": {"term": "မြင်ကွင်း", "definition": "ကျွန်ုပ်တို့ မှားနေရင် ဘာဖြစ်မလဲ။ လုပ်ဆောင်+မှန် / လုပ်ဆောင်+မှား / မလုပ်ဆောင်+မှား။", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "FALSE_POSITIVE": {"term": "မှားယွင်းသော အပြုသဘော", "definition": "ကျွန်ုပ်တို့ လုပ်ဆောင်ခဲ့တယ်၊ ဒါပေမယ့် စီရင်ချက်က FALSE ဖြစ်ခဲ့တယ်။ ဂုဏ်သတင်း ပျက်စီးမှု၊ ဥပဒေအန္တရာယ်။", "source": "ကျွန်ုပ်တို့ စနစ်"},
    "FALSE_NEGATIVE": {"term": "မှားယွင်းသော အနုတ်လက္ခဏာ", "definition": "ကျွန်ုပ်တို့ မလုပ်ဆောင်ခဲ့ဘူး၊ ဒါပေမယ့် စီရင်ချက်က TRUE ဖြစ်ခဲ့တယ်။ ထိခိုက်မှု ဖြစ်ခဲ့တယ်။", "source": "ကျွန်ုပ်တို့ စနစ်"},
}
```

---

## Update `src/glossary/**init**.py` — Add These 6

```python
from .glossary_yo import GLOSSARY as GLOSSARY_YO
from .glossary_am import GLOSSARY as GLOSSARY_AM
from .glossary_so import GLOSSARY as GLOSSARY_SO
from .glossary_ne import GLOSSARY as GLOSSARY_NE
from .glossary_si import GLOSSARY as GLOSSARY_SI
from .glossary_my import GLOSSARY as GLOSSARY_MY

# In GLOSSARIES dict, add:
#   "yo": GLOSSARY_YO,
#   "am": GLOSSARY_AM,
#   "so": GLOSSARY_SO,
#   "ne": GLOSSARY_NE,
#   "si": GLOSSARY_SI,
#   "my": GLOSSARY_MY,

# In LANGUAGE_NAMES dict, add:
#   "yo": "Yorùbá",
#   "am": "አማርኛ",
#   "so": "Soomaali",
#   "ne": "नेपाली",
#   "si": "සිංහල",
#   "my": "မြန်မာ",
```

Also update `src/llm/explain_llm.py` `lang_names` — add:

```python
#   "yo": "Yoruba (Yorùbá)", "am": "Amharic (አማርኛ)", "so": "Somali (Soomaali)",
#   "ne": "Nepali (नेपाली)", "si": "Sinhala (සිංහල)", "my": "Burmese (မြန်မာ)",
```

---

## Quick Test — 34 Languages

```python
# test_glossary34.py
from src.glossary import GLOSSARIES

print(f"Languages: {len(GLOSSARIES)} — should be 34")
base = set(GLOSSARIES["en"].keys())
for lang, gl in GLOSSARIES.items():
    missing = base - set(gl.keys())
    assert not missing, f"{lang} missing: {missing}"
    for k, v in gl.items():
        assert v["term"].strip() and v["definition"].strip(), f"{lang}:{k} empty"
print(f"All {len(GLOSSARIES)} glossaries have {len(base)} keys — PASS")

print("\nRISK in new 6:")
for lang in ["yo", "am", "so", "ne", "si", "my"]:
    print(f"{lang}: {GLOSSARIES[lang]['RISK']['term']}")
```

---
