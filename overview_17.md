---

## File 5: `src/glossary/glossary_or.py`

```python
# src/glossary/glossary_or.py
# ଓଡ଼ିଆ — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "ଅନୁପାଳନ", "definition": "ପ୍ରଯୁଜ୍ୟ ଆଇନ, ନିୟମ, ନୀତି ମାନିବା।", "source": "ଆମ ସଂଜ୍ଞା"},
    "NORM": {"term": "ମାନକ", "definition": "ଆଇନ, ନିୟମ, ନୀତି, ମାନକ, ଚୁକ୍ତି — ମାନିବାକୁ ଥିବା ଏକକ।", "source": "ଆମ ସଂଜ୍ଞା"},
    "JURISDICTION": {"term": "ଅଧିକାର କ୍ଷେତ୍ର", "definition": "କେଉଁ ଦେଶ / ଅଞ୍ଚଳର ଆଇନ ଲାଗୁ ହୁଏ। RU / EU / US / GLOBAL।", "source": "ଆମ ସଂଜ୍ଞା"},
    "ANALYSIS_DEPTH": {"term": "ବିଶ୍ଳେଷଣର ଗଭୀରତା", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT। ଅଧିକ ଅନିଶ୍ଚିତତା = ଗଭୀର ବିଶ୍ଳେଷଣ।", "source": "ଆମ ସିଷ୍ଟମ"},
    "INFO_STATUS": {"term": "ସୂଚନା ସ୍ଥିତି", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED। ନିଷ୍ପତ୍ତି ପାଇଁ ଯଥେଷ୍ଟ କି?", "source": "ଆମ ସିଷ୍ଟମ"},
    "FACT_CHECK": {"term": "ତଥ୍ୟ ଯାଞ୍ଚ", "definition": "ପୁନଃଉତ୍ପାଦନଯୋଗ୍ୟ ପ୍ରମାଣ ସହିତ ଯାଞ୍ଚଯୋଗ୍ୟ ଦାବିକୁ ରେଟ୍ କରନ୍ତୁ। କେବେ ଅନୁଚ୍ଛେଦ ରେଟ୍ କରନ୍ତୁ ନାହିଁ।", "source": "IFCN"},
    "VERDICT": {"term": "ରାୟ", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED। ClaimReview 1-5।", "source": "ClaimReview"},
    "EVIDENCE": {"term": "ପ୍ରମାଣ", "definition": "ପ୍ରାଥମିକ > ଦ୍ୱିତୀୟ > ତୃତୀୟ। ସଠିକ୍ ଉଦ୍ଧୃତି, ସାରାଂଶ ନୁହେଁ।", "source": "IFCN"},
    "TRIANGULATION": {"term": "ତ୍ରିଭୁଜୀକରଣ", "definition": "କମ୍ ସେ କମ୍ 2ଟି ସ୍ୱାଧୀନ ଉତ୍ସ, ଭିନ୍ନ ପଦ୍ଧତି, ପ୍ରେରଣା, ଦୃଷ୍ଟିକୋଣରୁ।", "source": "OSINT"},
    "UNCERTAINTY": {"term": "ଅନିଶ୍ଚିତତା", "definition": "ପ୍ରତ୍ୟେକ ଅନୁମାନ = ମୂଲ୍ୟ + ପରିସର + ଆତ୍ମବିଶ୍ୱାସ + କାହିଁକି ଜାଣୁନାହୁଁ।", "source": "ଆମ ସିଷ୍ଟମ"},
    "SOURCE_CREDIBILITY": {"term": "ଉତ୍ସ ବିଶ୍ୱସନୀୟତା", "definition": "ପ୍ରତି ଉତ୍ସରେ ସ୍କୋର: ଟ୍ରାକ୍ ରେକର୍ଡ, ପ୍ରେରଣା, ପଦ୍ଧତି, ସ୍ୱାଧୀନତା।", "source": "ଆମ ସିଷ୍ଟମ"},
    "KNOWN_KNOWN": {"term": "ଜଣା ଜଣା", "definition": "ଆମେ ଜାଣୁ ଯେ ଆମେ ଜାଣୁ। ପ୍ରଭାବ ଯାଞ୍ଚ ହୋଇଛି।", "source": "ରମ୍‌ସ୍‌ଫେଲ୍ଡ ମାଟ୍ରିକ୍ସ"},
    "KNOWN_UNKNOWN": {"term": "ଜଣା ଅଜଣା", "definition": "ଆମେ ଜାଣୁ ଯେ ଆମେ ଜାଣୁନାହୁଁ। ନିର୍ଦ୍ଦିଷ୍ଟ ପ୍ରଶ୍ନ, କୌଣସି ଉତ୍ତର ନାହିଁ।", "source": "ରମ୍‌ସ୍‌ଫେଲ୍ଡ ମାଟ୍ରିକ୍ସ"},
    "UNKNOWN_KNOWN": {"term": "ଅଜଣା ଜଣା", "definition": "ଆମେ ଜାଣୁନାହୁଁ ଯେ ଆମେ ଜାଣୁ। ଜ୍ଞାନ ସଂସ୍ଥାରେ ଅଛି, ଏଯାଏଁ ଆମ ପାଖକୁ ଆସିନାହିଁ।", "source": "ରମ୍‌ସ୍‌ଫେଲ୍ଡ ମାଟ୍ରିକ୍ସ"},
    "UNKNOWN_UNKNOWN": {"term": "ଅଜଣା ଅଜଣା", "definition": "ଆମେ ଜାଣୁନାହୁଁ ଯେ ଆମେ ଜାଣୁନାହୁଁ। ଅନ୍ଧ ଦାଗ।", "source": "ରମ୍‌ସ୍‌ଫେଲ୍ଡ ମାଟ୍ରିକ୍ସ"},
    "EMERGENT": {"term": "ଉଦ୍ଭୂତ", "definition": "ଅଂଶଗୁଡ଼ିକର ପାରସ୍ପରିକ କ୍ରିୟାର ଫଳାଫଳ, ଗୋଟିଏ ଅଂଶରୁ ପୂର୍ବାନୁମାନ କରାଯାଇପାରିବ ନାହିଁ।", "source": "ଆମ ସିଷ୍ଟମ"},
    "RISK": {"term": "ବିପଦ", "definition": "ଲକ୍ଷ୍ୟ ଉପରେ ଅନିଶ୍ଚିତତାର ପ୍ରଭାବ। ବିପଦ = ସମ୍ଭାବନା × ତୀବ୍ରତା।", "source": "ISO 31000"},
    "HARM": {"term": "କ୍ଷତି", "definition": "ନିର୍ଦ୍ଦିଷ୍ଟ କ୍ଷତି: ଆର୍ଥିକ, ଗୋପନୀୟତା, ନିରାପତ୍ତା, ଆଇନଗତ, ପ୍ରତିଷ୍ଠା।", "source": "ଆମ ସିଷ୍ଟମ"},
    "SEVERITY": {"term": "ତୀବ୍ରତା", "definition": "କ୍ଷତି ହେଲେ କେତେ ଖରାପ: 1-5।", "source": "ଆମ ସିଷ୍ଟମ"},
    "LIKELIHOOD": {"term": "ସମ୍ଭାବନା", "definition": "ଘଟିବାର ସମ୍ଭାବନା।", "source": "ISO 31000"},
    "MITIGATION": {"term": "ପ୍ରଶମନ", "definition": "ବିପଦ କମାନ୍ତୁ / ଦୂର କରନ୍ତୁ / ସ୍ଥାନାନ୍ତର କରନ୍ତୁ / ଚିହ୍ନଟ କରନ୍ତୁ।", "source": "ଆମ ସିଷ୍ଟମ"},
    "REVERSIBILITY": {"term": "ପ୍ରତ୍ୟାବର୍ତ୍ତନଯୋଗ୍ୟତା", "definition": "କ୍ଷତିକୁ ପୂର୍ବାବସ୍ଥାକୁ ଫେରାଇ ହେବ କି? ସମ୍ପୂର୍ଣ୍ଣ / ଆଂଶିକ / ଅପରିବର୍ତ୍ତନୀୟ।", "source": "ଆମ ସିଷ୍ଟମ"},
    "HAZARD_SOURCE": {"term": "ବିପଦ ଉତ୍ସ", "definition": "ଯାହା କ୍ଷତି କରିପାରେ: ମଣିଷ, ପ୍ରଯୁକ୍ତି, ଡାଟା, ପ୍ରକ୍ରିୟା, ବାହ୍ୟ, ଗଠନ, ସୂଚନା।", "source": "ଆମ ସିଷ୍ଟମ"},
    "HARM_CHAIN": {"term": "କ୍ଷତି ଶୃଙ୍ଖଳା", "definition": "ଉତ୍ସ → ଟ୍ରିଗର → ପଥ → ଦୁର୍ବଳତା → କ୍ଷତି।", "source": "ଆମ ସିଷ୍ଟମ"},
    "BREAKPOINT": {"term": "ବ୍ରେକପଏଣ୍ଟ", "definition": "ଶୃଙ୍ଖଳା କେଉଁଠାରେ ସବୁଠୁ ଶସ୍ତାରେ ଭାଙ୍ଗିବେ: ଉତ୍ସ / ଟ୍ରିଗର / ପଥ / ଦୁର୍ବଳତା।", "source": "ଆମ ସିଷ୍ଟମ"},
    "CASCADE": {"term": "କ୍ୟାସକେଡ୍", "definition": "ଗୋଟିଏ କ୍ଷତି ଆଉ ଗୋଟିଏକୁ ଟାଣେ। ଏକ୍ସପୋଜର: ପ୍ରତ୍ୟକ୍ଷ / ପରୋକ୍ଷ / ସଞ୍ଚିତ / କ୍ୟାସକେଡ୍।", "source": "ଆମ ସିଷ୍ଟମ"},
    "BASE_RATE": {"term": "ଭିତ୍ତି ହାର", "definition": "ପ୍ରମାଣ ପୂର୍ବରୁ ସମ୍ଭାବନା। ସାଧାରଣତଃ ଏହା କେତେ ବାର ଘଟେ?", "source": "ବେସ୍"},
    "BAYES_THEOREM": {"term": "ବେସ୍ ଉପପାଦ୍ୟ", "definition": "ପୂର୍ବ → ପ୍ରମାଣ → ପରବର୍ତ୍ତୀ। P(A|B) = P(B|A) × P(A) / P(B)।", "source": "ବେସ୍"},
    "EXPECTED_VALUE": {"term": "ପ୍ରତ୍ୟାଶିତ ମୂଲ୍ୟ", "definition": "P × ମୂଲ୍ୟ। ନିଷ୍ପତ୍ତି «P ବଡ଼» ନୁହେଁ, «ଲାଭ > କ୍ଷତି?»", "source": "ଆମ ସିଷ୍ଟମ"},
    "EXPECTED_LOSS": {"term": "ପ୍ରତ୍ୟାଶିତ କ୍ଷତି", "definition": "P × ପ୍ରଭାବ।", "source": "ଆମ ସିଷ୍ଟମ"},
    "OPTIMISM_BIAS": {"term": "ଆଶାବାଦ ପକ୍ଷପାତ", "definition": "ଧାରଣାର ମାଲିକ P(ସଫଳତା)କୁ ବାସ୍ତବତାଠାରୁ ଅଧିକ ମୂଲ୍ୟାୟନ କରନ୍ତି। LR=0.7 ଦ୍ୱାରା କ୍ୟାଲିବ୍ରେଟ୍ କରନ୍ତୁ।", "source": "ଆମ ସିଷ୍ଟମ, N7"},
    "CRIMINAL_LIABILITY": {"term": "ଫୌଜଦାରୀ ଦାୟିତ୍ୱ", "definition": "ରାଷ୍ଟ୍ର ବନାମ ବ୍ୟକ୍ତି, ଦଣ୍ଡ, ଅପରାଧର ଉପାଦାନ ଆବଶ୍ୟକ।", "source": "ଆମ ସଂଜ୍ଞା"},
    "CIVIL_LIABILITY": {"term": "ଦେୱାନୀ ଦାୟିତ୍ୱ", "definition": "ପୀଡ଼ିତ ବନାମ ବ୍ୟକ୍ତି, କ୍ଷତିପୂରଣ / କ୍ଷତି।", "source": "ଆମ ସଂଜ୍ଞା"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "ନିଷିଦ୍ଧ କାର୍ଯ୍ୟ / ନିଷ୍କ୍ରିୟତା। ଉପାଦାନ C1-act।", "source": "ଫୌଜଦାରୀ ଆଇନ"},
    "MENS_REA": {"term": "Mens Rea", "definition": "ମାନସିକ ଅବସ୍ଥା: ଇଚ୍ଛାକୃତ / ଅବହେଳା / ବେପରୁଆ।", "source": "ଫୌଜଦାରୀ ଆଇନ"},
    "CAUSATION": {"term": "କାରଣତା", "definition": "ମୋ କାର୍ଯ୍ୟ କ୍ଷତି ଆଣିଲା। ପ୍ରତ୍ୟକ୍ଷ କାରଣ ସଂଯୋଗ।", "source": "ଆମ ସଂଜ୍ଞା"},
    "FORESEEABILITY": {"term": "ପୂର୍ବାନୁମାନଯୋଗ୍ୟତା", "definition": "ଜଣେ ଯୁକ୍ତିସଙ୍ଗତ ବ୍ୟକ୍ତିଙ୍କ ପାଇଁ କ୍ଷତି ପୂର୍ବାନୁମେୟ ଥିଲା କି?", "source": "ଆମ ସଂଜ୍ଞା, V5"},
    "DUTY": {"term": "କର୍ତ୍ତବ୍ୟ", "definition": "ଆଇନ, ଚୁକ୍ତି, ଭୂମିକା ଅନୁସାରେ ପୀଡ଼ିତଙ୍କ ପ୍ରତି କର୍ତ୍ତବ୍ୟ ଥିଲା କି?", "source": "ଆମ ସଂଜ୍ଞା, V1"},
    "CONTACT_PLAN": {"term": "ଯୋଗାଯୋଗ ଯୋଜନା", "definition": "କାହା ସହିତ, କେଉଁ କ୍ରମରେ ଯୋଗାଯୋଗ କରିବେ। MUST / SHOULD / OPTIONAL / DEFER / DO_NOT।", "source": "ଆମ ସିଷ୍ଟମ"},
    "DECISION_MAKER": {"term": "ନିଷ୍ପତ୍ତି ଗ୍ରହଣକାରୀ", "definition": "ସେମାନଙ୍କ ବିନା ଆମେ କାର୍ଯ୍ୟ କରିପାରିବା ନାହିଁ।", "source": "ଆମ ସିଷ୍ଟମ"},
    "MEDIATOR": {"term": "ମଧ୍ୟସ୍ଥ", "definition": "ବିବାଦରେ ନିରପେକ୍ଷ ମଧ୍ୟସ୍ଥ। ବିବାଦରେ ସିଧାସଳଖ କଥା ବିପଜ୍ଜନକ।", "source": "ଆମ ସିଷ୍ଟମ"},
    "REFERRAL": {"term": "ରେଫରାଲ୍", "definition": "ମାମଲା ସଂସ୍ଥାକୁ ପଠାଯାଇଛି, ଜରୁରୀ, କଣ ସ୍ଥାନାନ୍ତର କରିବେ। EMERGENCY / URGENT / SOON / ROUTINE।", "source": "ଆମ ସିଷ୍ଟମ"},
    "MANDATORY": {"term": "ବାଧ୍ୟତାମୂଳକ", "definition": "ଅବଶ୍ୟ ପଠାଇବାକୁ ହେବ, ଏକା ସମାଧାନ କରିପାରିବା ନାହିଁ। ମଣିଷକୁ ନିଶ୍ଚିତ କରିବାକୁ ପଡ଼ିବ।", "source": "ଆମ ସିଷ୍ଟମ"},
    "ADVERSARIAL": {"term": "ପ୍ରତିକୂଳ", "definition": "ନିଜ ସିଦ୍ଧାନ୍ତ ଭାଙ୍ଗିବାକୁ ଚେଷ୍ଟା କରନ୍ତୁ। ଠିକ୍ 3ଟି ପାଲଟା ଯୁକ୍ତି।", "source": "ଆମ ସିଷ୍ଟମ"},
    "BIAS": {"term": "ପକ୍ଷପାତ", "definition": "ପରୀକ୍ଷକଙ୍କୁ ପରୀକ୍ଷା କରନ୍ତୁ। ଚୟନ / ଉତ୍ସ / ଅଧିକାର କ୍ଷେତ୍ର / ନିଶ୍ଚିତକରଣ / ଆଶାବାଦ।", "source": "ଆମ ସିଷ୍ଟମ"},
    "HUMAN_IN_LOOP": {"term": "ଲୁପରେ ମଣିଷ", "definition": "ମଣିଷ ଦାୟିତ୍ୱ ନେବା ଉଚିତ୍ କି? AUTO / HUMAN_REVIEW / STOP।", "source": "ଆମ ସିଷ୍ଟମ"},
    "EXPLAINABILITY": {"term": "ବ୍ୟାଖ୍ୟାଯୋଗ୍ୟତା", "definition": "ମଣିଷ ଏହାକୁ 1 ଅନୁଚ୍ଛେଦରେ ବୁଝିପାରିବ କି? ନାହିଁ ହେଲେ — ଶୃଙ୍ଖଳା ଭାଙ୍ଗିଛି।", "source": "ଆମ ସିଷ୍ଟମ"},
    "AUDIT": {"term": "ଅଡିଟ୍", "definition": "ଅପରିବର୍ତ୍ତନୀୟ ଲଗ୍। କେବେ ଓଭରରାଇଟ୍ କରନ୍ତୁ ନାହିଁ।", "source": "ଆମ ସିଷ୍ଟମ"},
    "PRECEDENT": {"term": "ନଜିର", "definition": "ଅତୀତର ମାମଲାରୁ ଆମେ କଣ ଶିଖିଲୁ? ଇତିହାସରୁ ପ୍ରକୃତ ଭିତ୍ତି ହାର।", "source": "ଆମ ସିଷ୍ଟମ"},
    "SCENARIO": {"term": "ପରିସ୍ଥିତି", "definition": "ଆମେ ଭୁଲ୍ ହେଲେ? କାର୍ଯ୍ୟ+ସଠିକ୍ / କାର୍ଯ୍ୟ+ଭୁଲ୍ / କାର୍ଯ୍ୟ ନାହିଁ+ଭୁଲ୍।", "source": "ଆମ ସିଷ୍ଟମ"},
    "FALSE_POSITIVE": {"term": "ମିଥ୍ୟା ଇତିବାଚକ", "definition": "ଆମେ କାର୍ଯ୍ୟ କଲୁ, କିନ୍ତୁ ରାୟ FALSE ଥିଲା। ପ୍ରତିଷ୍ଠା କ୍ଷତି, ଆଇନଗତ ବିପଦ।", "source": "ଆମ ସିଷ୍ଟମ"},
    "FALSE_NEGATIVE": {"term": "ମିଥ୍ୟା ନକାରାତ୍ମକ", "definition": "ଆମେ କାର୍ଯ୍ୟ କଲୁନାହିଁ, କିନ୍ତୁ ରାୟ TRUE ଥିଲା। କ୍ଷତି ହେଲା।", "source": "ଆମ ସିଷ୍ଟମ"},
}
```

## File 6: `src/glossary/glossary_as.py`

```python
# src/glossary/glossary_as.py
# অসমীয়া — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "মানি চলা", "definition": "প্ৰযোজ্য আইন, নিয়ম, নীতি মানি চলা।", "source": "আমাৰ সংজ্ঞা"},
    "NORM": {"term": "মানদণ্ড", "definition": "আইন, নিয়ম, নীতি, মানদণ্ড, চুক্তি — মানি চলিবলগীয়া একক।", "source": "আমাৰ সংজ্ঞা"},
    "JURISDICTION": {"term": "ক্ষেত্ৰাধিকাৰ", "definition": "কোন দেশ / অঞ্চলৰ আইন প্ৰযোজ্য। RU / EU / US / GLOBAL।", "source": "আমাৰ সংজ্ঞা"},
    "ANALYSIS_DEPTH": {"term": "বিশ্লেষণৰ গভীৰতা", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT। বেছি অনিশ্চয়তা = গভীৰ বিশ্লেষণ।", "source": "আমাৰ ব্যৱস্থা"},
    "INFO_STATUS": {"term": "তথ্যৰ অৱস্থা", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED। সিদ্ধান্তৰ বাবে যথেষ্ট নে?", "source": "আমাৰ ব্যৱস্থা"},
    "FACT_CHECK": {"term": "তথ্য পৰীক্ষা", "definition": "পুনৰুৎপাদনযোগ্য প্ৰমাণেৰে পৰীক্ষাযোগ্য দাবীক ৰেট কৰক। কেতিয়াও অনুচ্ছেদ ৰেট নকৰিব।", "source": "IFCN"},
    "VERDICT": {"term": "ৰায়", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED। ClaimReview 1-5।", "source": "ClaimReview"},
    "EVIDENCE": {"term": "প্ৰমাণ", "definition": "প্ৰাথমিক > মাধ্যমিক > তৃতীয়। সঠিক উদ্ধৃতি, সাৰাংশ নহয়।", "source": "IFCN"},
    "TRIANGULATION": {"term": "ত্ৰিভুজীকৰণ", "definition": "কমেও 2টা স্বতন্ত্ৰ উৎস, বেলেগ পদ্ধতি, প্ৰেৰণা, দৃষ্টিভংগীৰ পৰা।", "source": "OSINT"},
    "UNCERTAINTY": {"term": "অনিশ্চয়তা", "definition": "প্ৰতিটো অনুমান = মান + পৰিসৰ + আত্মবিশ্বাস + কিয় নাজানো।", "source": "আমাৰ ব্যৱস্থা"},
    "SOURCE_CREDIBILITY": {"term": "উৎসৰ বিশ্বাসযোগ্যতা", "definition": "প্ৰতি উৎসত স্ক'ৰ: ট্ৰেক ৰেকৰ্ড, প্ৰেৰণা, পদ্ধতি, স্বাধীনতা।", "source": "আমাৰ ব্যৱস্থা"},
    "KNOWN_KNOWN": {"term": "জনা জনা", "definition": "আমি জানো যে আমি জানো। প্ৰভাৱ পৰীক্ষা কৰা হৈছে।", "source": "ৰামছফেল্ড মেট্ৰিক্স"},
    "KNOWN_UNKNOWN": {"term": "জনা অজনা", "definition": "আমি জানো যে আমি নাজানো। নিৰ্দিষ্ট প্ৰশ্ন, কোনো উত্তৰ নাই।", "source": "ৰামছফেল্ড মেট্ৰিক্স"},
    "UNKNOWN_KNOWN": {"term": "অজনা জনা", "definition": "আমি নাজানো যে আমি জানো। জ্ঞান সংস্থাত আছে, এতিয়ালৈকে আমাৰ ওচৰলৈ অহা নাই।", "source": "ৰামছফেল্ড মেট্ৰিক্স"},
    "UNKNOWN_UNKNOWN": {"term": "অজনা অজনা", "definition": "আমি নাজানো যে আমি নাজানো। অন্ধ দাগ।", "source": "ৰামছফেল্ড মেট্ৰিক্স"},
    "EMERGENT": {"term": "উদ্ভৱ", "definition": "অংশবোৰৰ পাৰস্পৰিক ক্ৰিয়াৰ ফলাফল, এটা অংশৰ পৰা পূৰ্বানুমান কৰিব নোৱাৰি।", "source": "আমাৰ ব্যৱস্থা"},
    "RISK": {"term": "বিপদ", "definition": "লক্ষ্যৰ ওপৰত অনিশ্চয়তাৰ প্ৰভাৱ। বিপদ = সম্ভাৱনা × তীব্ৰতা।", "source": "ISO 31000"},
    "HARM": {"term": "ক্ষতি", "definition": "নিৰ্দিষ্ট ক্ষতি: আৰ্থিক, গোপনীয়তা, নিৰাপত্তা, আইনী, সুনাম।", "source": "আমাৰ ব্যৱস্থা"},
    "SEVERITY": {"term": "তীব্ৰতা", "definition": "ক্ষতি হ'লে কিমান বেয়া: 1-5।", "source": "আমাৰ ব্যৱস্থা"},
    "LIKELIHOOD": {"term": "সম্ভাৱনা", "definition": "ঘটাৰ সম্ভাৱনা।", "source": "ISO 31000"},
    "MITIGATION": {"term": "প্ৰশমন", "definition": "বিপদ কমাওক / আঁতৰাওক / স্থানান্তৰ কৰক / চিনাক্ত কৰক।", "source": "আমাৰ ব্যৱস্থা"},
    "REVERSIBILITY": {"term": "প্ৰত্যাৱৰ্তনযোগ্যতা", "definition": "ক্ষতিক পূৰ্বাৱস্থালৈ ঘূৰাই আনিব পাৰি নে? সম্পূৰ্ণ / আংশিক / অপৰিৱৰ্তনীয়।", "source": "আমাৰ ব্যৱস্থা"},
    "HAZARD_SOURCE": {"term": "বিপদৰ উৎস", "definition": "যিয়ে ক্ষতি কৰিব পাৰে: মানুহ, প্ৰযুক্তি, ডাটা, প্ৰক্ৰিয়া, বাহ্যিক, গাঁথনি, তথ্য।", "source": "আমাৰ ব্যৱস্থা"},
    "HARM_CHAIN": {"term": "ক্ষতিৰ শৃংখল", "definition": "উৎস → ট্ৰিগাৰ → পথ → দুৰ্বলতা → ক্ষতি।", "source": "আমাৰ ব্যৱস্থা"},
    "BREAKPOINT": {"term": "ব্ৰেকপইণ্ট", "definition": "শৃংখল ক'ত আটাইতকৈ সস্তাত ভাঙিব: উৎস / ট্ৰিগাৰ / পথ / দুৰ্বলতা।", "source": "আমাৰ ব্যৱস্থা"},
    "CASCADE": {"term": "কেচকেড", "definition": "এটা ক্ষতিয়ে আন এটাক টানে। এক্সপ'জাৰ: প্ৰত্যক্ষ / পৰোক্ষ / সঞ্চয়ী / কেচকেড।", "source": "আমাৰ ব্যৱস্থা"},
    "BASE_RATE": {"term": "ভিত্তি হাৰ", "definition": "প্ৰমাণৰ আগৰ সম্ভাৱনা। সাধাৰণতে এইটো কিমান বাৰ ঘটে?", "source": "বেইছ"},
    "BAYES_THEOREM": {"term": "বেইছৰ উপপাদ্য", "definition": "পূৰ্ব → প্ৰমাণ → পৰৱৰ্তী। P(A|B) = P(B|A) × P(A) / P(B)।", "source": "বেইছ"},
    "EXPECTED_VALUE": {"term": "প্ৰত্যাশিত মান", "definition": "P × মান। সিদ্ধান্ত «P ডাঙৰ» নহয়, «লাভ > ক্ষতি?»", "source": "আমাৰ ব্যৱস্থা"},
    "EXPECTED_LOSS": {"term": "প্ৰত্যাশিত ক্ষতি", "definition": "P × প্ৰভাৱ।", "source": "আমাৰ ব্যৱস্থা"},
    "OPTIMISM_BIAS": {"term": "আশাবাদ পক্ষপাত", "definition": "ধাৰণাৰ মালিকে P(সফলতা)ক বাস্তৱতকৈ বেছি মূল্যায়ন কৰে। LR=0.7 ৰে কেলিব্ৰেট কৰক।", "source": "আমাৰ ব্যৱস্থা, N7"},
    "CRIMINAL_LIABILITY": {"term": "ফৌজদাৰী দায়িত্ব", "definition": "ৰাষ্ট্ৰ বনাম ব্যক্তি, শাস্তি, অপৰাধৰ উপাদান প্ৰয়োজন।", "source": "আমাৰ সংজ্ঞা"},
    "CIVIL_LIABILITY": {"term": "দেৱানী দায়িত্ব", "definition": "ভুক্তভোগী বনাম ব্যক্তি, ক্ষতিপূৰণ / ক্ষতি।", "source": "আমাৰ সংজ্ঞা"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "নিষিদ্ধ কাম / নিষ্ক্ৰিয়তা। উপাদান C1-act।", "source": "ফৌজদাৰী আইন"},
    "MENS_REA": {"term": "Mens Rea", "definition": "মানসিক অৱস্থা: ইচ্ছাকৃত / অৱহেলা / বেপৰোৱা।", "source": "ফৌজদাৰী আইন"},
    "CAUSATION": {"term": "কাৰ্যকাৰণ", "definition": "মোৰ কামে ক্ষতি আনিলে। প্ৰত্যক্ষ কাৰ্যকাৰণ সংযোগ।", "source": "আমাৰ সংজ্ঞা"},
    "FORESEEABILITY": {"term": "পূৰ্বানুমেয়তা", "definition": "এজন যুক্তিসংগত ব্যক্তিৰ বাবে ক্ষতি পূৰ্বানুমেয় আছিল নে?", "source": "আমাৰ সংজ্ঞা, V5"},
    "DUTY": {"term": "কৰ্তব্য", "definition": "আইন, চুক্তি, ভূমিকা অনুসৰি ভুক্তভোগীৰ প্ৰতি কৰ্তব্য আছিল নে?", "source": "আমাৰ সংজ্ঞা, V1"},
    "CONTACT_PLAN": {"term": "যোগাযোগ পৰিকল্পনা", "definition": "কাৰ সৈতে, কোন ক্ৰমত যোগাযোগ কৰিব। MUST / SHOULD / OPTIONAL / DEFER / DO_NOT।", "source": "আমাৰ ব্যৱস্থা"},
    "DECISION_MAKER": {"term": "সিদ্ধান্ত গ্ৰহণকাৰী", "definition": "তেওঁলোকৰ অবিহনে আমি কাম কৰিব নোৱাৰোঁ।", "source": "আমাৰ ব্যৱস্থা"},
    "MEDIATOR": {"term": "মধ্যস্থতাকাৰী", "definition": "বিবাদত নিৰপেক্ষ মধ্যস্থতাকাৰী। বিবাদত প্ৰত্যক্ষ কথা বিপজ্জনক।", "source": "আমাৰ ব্যৱস্থা"},
    "REFERRAL": {"term": "ৰেফাৰেল", "definition": "গোচৰ সংস্থালৈ পঠোৱা হৈছে, জৰুৰী, কি স্থানান্তৰ কৰিব। EMERGENCY / URGENT / SOON / ROUTINE।", "source": "আমাৰ ব্যৱস্থা"},
    "MANDATORY": {"term": "বাধ্যতামূলক", "definition": "অৱশ্যে পঠিয়াব লাগিব, অকলে সমাধান কৰিব নোৱাৰি। মানুহে নিশ্চিত কৰিব লাগিব।", "source": "আমাৰ ব্যৱস্থা"},
    "ADVERSARIAL": {"term": "প্ৰতিকূল", "definition": "নিজৰ সিদ্ধান্ত ভাঙিবলৈ চেষ্টা কৰক। ঠিক 3টা পাল্টা যুক্তি।", "source": "আমাৰ ব্যৱস্থা"},
    "BIAS": {"term": "পক্ষপাত", "definition": "পৰীক্ষকক পৰীক্ষা কৰক। বাছনি / উৎস / ক্ষেত্ৰাধিকাৰ / নিশ্চিতকৰণ / আশাবাদ।", "source": "আমাৰ ব্যৱস্থা"},
    "HUMAN_IN_LOOP": {"term": "লুপত মানুহ", "definition": "মানুহে দায়িত্ব ল'ব লাগে নে? AUTO / HUMAN_REVIEW / STOP।", "source": "আমাৰ ব্যৱস্থা"},
    "EXPLAINABILITY": {"term": "ব্যাখ্যাযোগ্যতা", "definition": "মানুহে ইয়াক 1 অনুচ্ছেদত বুজিব পাৰে নে? নোৱাৰিলে — শৃংখল ভঙা।", "source": "আমাৰ ব্যৱস্থা"},
    "AUDIT": {"term": "অডিট", "definition": "অপৰিৱৰ্তনীয় লগ। কেতিয়াও অভাৰৰাইট নকৰিব।", "source": "আমাৰ ব্যৱস্থা"},
    "PRECEDENT": {"term": "নজিৰ", "definition": "অতীতৰ গোচৰৰ পৰা আমি কি শিকিলোঁ? ইতিহাসৰ পৰা প্ৰকৃত ভিত্তি হাৰ।", "source": "আমাৰ ব্যৱস্থা"},
    "SCENARIO": {"term": "পৰিস্থিতি", "definition": "আমি ভুল হ'লে? কাম+সঠিক / কাম+ভুল / কাম নাই+ভুল।", "source": "আমাৰ ব্যৱস্থা"},
    "FALSE_POSITIVE": {"term": "মিছা ইতিবাচক", "definition": "আমি কাম কৰিলোঁ, কিন্তু ৰায় FALSE আছিল। সুনামৰ ক্ষতি, আইনী বিপদ।", "source": "আমাৰ ব্যৱস্থা"},
    "FALSE_NEGATIVE": {"term": "মিছা নেতিবাচক", "definition": "আমি কাম নকৰিলোঁ, কিন্তু ৰায় TRUE আছিল। ক্ষতি হ'ল।", "source": "আমাৰ ব্যৱস্থা"},
}
```

---

## Update `src/glossary/**init**.py` — Add Batch D (all 6)

```python
from .glossary_mn import GLOSSARY as GLOSSARY_MN
from .glossary_bo import GLOSSARY as GLOSSARY_BO
from .glossary_dz import GLOSSARY as GLOSSARY_DZ
from .glossary_ti import GLOSSARY as GLOSSARY_TI
from .glossary_or import GLOSSARY as GLOSSARY_OR
from .glossary_as import GLOSSARY as GLOSSARY_AS

# In GLOSSARIES dict, add:
#   "mn": GLOSSARY_MN,
#   "bo": GLOSSARY_BO,
#   "dz": GLOSSARY_DZ,
#   "ti": GLOSSARY_TI,
#   "or": GLOSSARY_OR,
#   "as": GLOSSARY_AS,

# In LANGUAGE_NAMES dict, add:
#   "mn": "Монгол",
#   "bo": "བོད་སྐད་",
#   "dz": "རྫོང་ཁ",
#   "ti": "ትግርኛ",
#   "or": "ଓଡ଼ିଆ",
#   "as": "অসমীয়া",
```

Also add to `src/llm/explain_llm.py` `lang_names`:

```python
#   "mn": "Mongolian (Монгол)", "bo": "Tibetan (བོད་སྐད་)", "dz": "Dzongkha (རྫོང་ཁ)",
#   "ti": "Tigrinya (ትግርኛ)", "or": "Odia (ଓଡ଼ିଆ)", "as": "Assamese (অসমীয়া)",
```

---

## Quick Test — 46 Languages

```python
# test_glossary46.py
from src.glossary import GLOSSARIES

print(f"Languages: {len(GLOSSARIES)} — should be 46")
base = set(GLOSSARIES["en"].keys())
for lang, gl in GLOSSARIES.items():
    missing = base - set(gl.keys())
    assert not missing, f"{lang} missing: {missing}"
    for k, v in gl.items():
        assert v["term"].strip() and v["definition"].strip(), f"{lang}:{k} empty"
print(f"All {len(GLOSSARIES)} glossaries have {len(base)} keys — PASS")

print("\nRISK in Batch D:")
for lang in ["mn", "bo", "dz", "ti", "or", "as"]:
    print(f"{lang}: {GLOSSARIES[lang]['RISK']['term']}")
```

---
