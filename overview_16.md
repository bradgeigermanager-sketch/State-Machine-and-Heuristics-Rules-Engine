---

## File 3: `src/glossary/glossary_dz.py`

```python
# src/glossary/glossary_dz.py
# རྫོང་ཁ — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "ཁྲིམས་ལུགས་དང་མཐུན་པ", "definition": "འབྲེལ་ཡོད་ཁྲིམས། སྒྲིག་ལམ། སྲིད་བྱུས་དང་མཐུན་པར་བྱེད་པ།", "source": "ང་བཅས་ཀྱི་འགྲེལ་བཤད།"},
    "NORM": {"term": "ཚད་གཞི", "definition": "ཁྲིམས། སྒྲིག་ལམ། སྲིད་བྱུས། ཚད་གཞི། གན་རྒྱ་ — མཐུན་པར་བྱེད་དགོས་པའི་ཚད།", "source": "ང་བཅས་ཀྱི་འགྲེལ་བཤད།"},
    "JURISDICTION": {"term": "ཁྲིམས་དབང་ས་ཁོངས", "definition": "གང་གི་རྒྱལ་ཁབ་ / ས་ཁུལ་གྱི་ཁྲིམས་འབྲེལ་ཡོད། RU / EU / US / GLOBAL.", "source": "ང་བཅས་ཀྱི་འགྲེལ་བཤད།"},
    "ANALYSIS_DEPTH": {"term": "དཔྱད་ཞིབ་ཀྱི་ཟབ་ཚད", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. མ་ངེས་པ་མང་བ་ = ཟབ་པའི་དཔྱད་ཞིབ།", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "INFO_STATUS": {"term": "གནས་ཚུལ་གྱི་གནས་བབ", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. ཐག་གཅོད་བྱེད་པར་འདང་ངེས་ཡོད་དམ།", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "FACT_CHECK": {"term": "དངོས་ཡོད་ཞིབ་དཔྱད", "definition": "བསྐྱར་བཟོ་ཐུབ་པའི་དཔང་རྟགས་ཀྱིས་ཞིབ་དཔྱད་ཐུབ་པའི་གཏམ་བཤད་ལ་གདེང་འཇོག་བྱེད། ཚིག་གྲུབ་གཅིག་ལ་གདེང་འཇོག་མི་བྱེད།", "source": "IFCN"},
    "VERDICT": {"term": "ཁྲིམས་ཐག", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "དཔང་རྟགས", "definition": "དང་པོ་ > གཉིས་པ་ > གསུམ་པ། གཏན་ཁེལ་གྱི་ལུང་། བསྡུས་དོན་མིན།", "source": "IFCN"},
    "TRIANGULATION": {"term": "གསུམ་ཟུར་ཞིབ་དཔྱད", "definition": "རང་དབང་ལྡན་པའི་ཡོང་ཁུངས་ཉུང་མཐར་ 2 ། མི་འདྲ་བའི་ཐབས་ལམ། སྐུལ་མ། ལྟ་ཚུལ།", "source": "OSINT"},
    "UNCERTAINTY": {"term": "མ་ངེས་པ", "definition": "ཚོད་དཔག་རེ་རེ་ = རིན་ཐང་ + ཁྱབ་ཁོངས་ + ཡིད་ཆེས་ + གང་གི་ཕྱིར་མི་ཤེས།", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "SOURCE_CREDIBILITY": {"term": "ཡོང་ཁུངས་ཀྱི་ཡིད་ཆེས་ཚད", "definition": "ཡོང་ཁུངས་རེ་རེར་གྲངས་ཀ་ — ལོ་རྒྱུས། སྐུལ་མ། ཐབས་ལམ། རང་དབང་།", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "KNOWN_KNOWN": {"term": "ཤེས་པའི་ཤེས་པ", "definition": "ང་བཅས་ཀྱིས་ཤེས་ཀྱི་ཡོད་པ་ཤེས་ཀྱི་ཡོད། ཤུགས་རྐྱེན་ཞིབ་དཔྱད་བྱས་ཟིན།", "source": "Rumsfeld མ་ཏྲིག"},
    "KNOWN_UNKNOWN": {"term": "ཤེས་པའི་མི་ཤེས་པ", "definition": "ང་བཅས་ཀྱིས་མི་ཤེས་པ་ཤེས་ཀྱི་ཡོད། གསལ་བའི་དྲི་བ་ཡོད། ལན་མེད།", "source": "Rumsfeld མ་ཏྲིག"},
    "UNKNOWN_KNOWN": {"term": "མི་ཤེས་པའི་ཤེས་པ", "definition": "ང་བཅས་ཀྱིས་ཤེས་ཀྱི་ཡོད་པ་མི་ཤེས། ཤེས་རབ་སྒྲིག་འཛུགས་ནང་ཡོད། ད་དུང་ང་བཅས་ལ་མ་སླེབས།", "source": "Rumsfeld མ་ཏྲིག"},
    "UNKNOWN_UNKNOWN": {"term": "མི་ཤེས་པའི་མི་ཤེས་པ", "definition": "ང་བཅས་ཀྱིས་མི་ཤེས་པ་མི་ཤེས། ལྐོག་ཁུང་།", "source": "Rumsfeld མ་ཏྲིག"},
    "EMERGENT": {"term": "འབྱུང་བཞིན་པ", "definition": "ཆ་ཤས་རྣམས་ཀྱི་ཕན་ཚུན་འབྲེལ་བའི་འབྲས་བུ། ཆ་ཤས་གཅིག་ནས་ལུང་བསྟན་བྱེད་མི་ཐུབ།", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "RISK": {"term": "ཉེན་ཁ", "definition": "དམིགས་ཡུལ་ལ་མ་ངེས་པའི་ཤུགས་རྐྱེན། ཉེན་ཁ་ = སྲིད་ཡོད་ × ཚབས་ཆེན་པོ།", "source": "ISO 31000"},
    "HARM": {"term": "གནོད་པ", "definition": "གསལ་བའི་གནོད་པ། དངུལ་དངོས། གསང་བ། བདེ་འཇགས། ཁྲིམས། མཚན་སྙན།", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "SEVERITY": {"term": "ཚབས་ཆེན་པོ", "definition": "གནོད་པ་བྱུང་ན་ཇི་ཙམ་ངན་པ། 1-5.", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "LIKELIHOOD": {"term": "སྲིད་ཡོད", "definition": "འབྱུང་བའི་སྲིད་ཡོད།", "source": "ISO 31000"},
    "MITIGATION": {"term": "ཉུང་དུ་གཏོང་བ", "definition": "ཉེན་ཁ་ཉུང་དུ་གཏོང་ / མེད་པར་བྱེད་ / སྤོ་བ / འཚོལ་བ།", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "REVERSIBILITY": {"term": "ཕྱིར་ལྡོག་ཐུབ་པ", "definition": "གནོད་པ་ཕྱིར་ལྡོག་ཐུབ་བམ། ཡོངས་རྫོགས་ / ཕྱོགས་གཅིག་ / ཕྱིར་ལྡོག་མི་ཐུབ།", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "HAZARD_SOURCE": {"term": "ཉེན་ཁའི་ཡོང་ཁུངས", "definition": "གནོད་པ་སྐྱེད་ཐུབ་པའི་དངོས་པོ། མི། ལག་རྩལ། གཞི་གྲངས། གོ་རིམ། ཕྱི་རོལ། བཀོད་སྒྲིག ཆ་འཕྲིན།", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "HARM_CHAIN": {"term": "གནོད་པའི་ལྕགས་ཐག", "definition": "ཡོང་ཁུངས་ → སྐུལ་མ་ → ལམ་ → ཉེན་ཁ་ཆེ་བ་ → གནོད་པ།", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "BREAKPOINT": {"term": "གཅོད་ས", "definition": "ལྕགས་ཐག་གང་དུ་ཆེས་ཁེ་བཟང་བཞིན་གཅོད་པ། ཡོང་ཁུངས་ / སྐུལ་མ་ / ལམ་ / ཉེན་ཁ་ཆེ་བ།", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "CASCADE": {"term": "རིམ་པ", "definition": "གནོད་པ་གཅིག་གིས་གཞན་ཞིག་འདྲེན་པ། མངོན་པ། མངོན་མེད་ / བསྡུས་པ་ / རིམ་པ།", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "BASE_RATE": {"term": "གཞི་རྟེན་ཚད", "definition": "དཔང་རྟགས་སྔོན་གྱི་སྲིད་ཡོད། སྤྱིར་བཏང་འདི་ཇི་ཙམ་རྒྱུན་དུ་འབྱུང་གི་ཡོད།", "source": "Bayes"},
    "BAYES_THEOREM": {"term": "Bayes གཞུང་ལུགས", "definition": "སྔོན་ → དཔང་རྟགས་ → རྗེས། P(A|B) = P(B|A) × P(A) / P(B).", "source": "Bayes"},
    "EXPECTED_VALUE": {"term": "རེ་བའི་རིན་ཐང", "definition": "P × རིན་ཐང་། ཐག་གཅོད་ནི་ «P ཆེན་པོ་» མིན། «ཕན་པ་ > གོད་པ་?»", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "EXPECTED_LOSS": {"term": "རེ་བའི་གོད་པ", "definition": "P × ཤུགས་རྐྱེན།", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "OPTIMISM_BIAS": {"term": "འོད་སྣང་གི་ཕྱོགས་ལྟ", "definition": "བསམ་བློའི་བདག་པོས་ P(ལེགས་གྲུབ་) དངོས་ཡོད་ལས་མཐོ་བར་བརྩིས། LR=0.7 ཡིས་སྒྲིག་བཅོས།", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས། N7"},
    "CRIMINAL_LIABILITY": {"term": "ཁྲིམས་འགལ་གྱི་འགན་འཁྲི", "definition": "རྒྱལ་ཁབ་ vs མི། ཉེས་ཆད། ཁྲིམས་འགལ་གྱི་ཆ་ཤས་དགོས།", "source": "ང་བཅས་ཀྱི་འགྲེལ་བཤད།"},
    "CIVIL_LIABILITY": {"term": "ཞི་བའི་འགན་འཁྲི", "definition": "གནོད་འཚོལ་བ་ vs མི། གསབ་པ་ / གནོད་པ།", "source": "ང་བཅས་ཀྱི་འགྲེལ་བཤད།"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "བཀག་པའི་ལས་ / མི་བྱེད་པ། ཆ་ཤས་ C1-act.", "source": "ཁྲིམས་འགལ་གྱི་ཁྲིམས།"},
    "MENS_REA": {"term": "Mens Rea", "definition": "སེམས་ཀྱི་གནས་བབ། རྩོལ་བཅས་ / བག་མེད་ / བག་མེད་པ།", "source": "ཁྲིམས་འགལ་གྱི་ཁྲིམས།"},
    "CAUSATION": {"term": "རྒྱུ་རྐྱེན", "definition": "ངའི་ལས་ཀས་གནོད་པ་བསྐྱེད། ཐད་ཀར་རྒྱུ་རྐྱེན་འབྲེལ་བ།", "source": "ང་བཅས་ཀྱི་འགྲེལ་བཤད།"},
    "FORESEEABILITY": {"term": "མངོན་དུ་འགྱུར་ཐུབ་པ", "definition": "རིག་པ་ལྡན་པའི་མི་ཞིག་ལ་གནོད་པ་མངོན་དུ་འགྱུར་ཐུབ་བམ།", "source": "ང་བཅས་ཀྱི་འགྲེལ་བཤད། V5"},
    "DUTY": {"term": "འགན་འཁྲི", "definition": "ཁྲིམས། གན་རྒྱ། འགན་ནུས་ལྟར་ — གནོད་འཚོལ་བར་འགན་འཁྲི་ཡོད་དམ།", "source": "ང་བཅས་ཀྱི་འགྲེལ་བཤད། V1"},
    "CONTACT_PLAN": {"term": "འབྲེལ་འདྲིས་འཆར་གཞི", "definition": "སུ་ལ་འབྲེལ་བ་བྱེད་པ། རིམ་པ་གང་། MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "DECISION_MAKER": {"term": "ཐག་གཅོད་བྱེད་མཁན", "definition": "ཁོང་ཚོ་མེད་ན་ང་བཅས་ཀྱིས་བྱ་བ་སྤེལ་མི་ཐུབ།", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "MEDIATOR": {"term": "བར་མ་བྱེད་མཁན", "definition": "རྩོད་གླེང་ནང་ཕྱོགས་མེད་པའི་བར་མ་བྱེད་མཁན། རྩོད་གླེང་ནང་ཐད་ཀར་གླེང་བ་ཉེན་ཁ་ཆེ།", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "REFERRAL": {"term": "སྤོ་བ", "definition": "གནད་དོན་ལས་ཁུངས་ལ་སྤོས་ཟིན། མྱུར་ཚད། གང་ཞིག་སྤོ་བ། EMERGENCY / URGENT / SOON / ROUTINE.", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "MANDATORY": {"term": "ངེས་པར་དུ", "definition": "ངེས་པར་དུ་སྤོ་དགོས། གཅིག་པུས་ཐག་གཅོད་མི་ཐུབ། མིས་ངེས་པར་དུ་གཏན་འཁེལ་བྱེད་དགོས།", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "ADVERSARIAL": {"term": "འགལ་ཟླ", "definition": "རང་གི་ཐག་གཅོད་གཏོར་བར་འབད་བརྩོན། གཏན་ཁེལ་གྱི་འགལ་ཟླའི་རྩོད་གླེང་ 3.", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "BIAS": {"term": "ཕྱོགས་ལྟ", "definition": "ཞིབ་དཔྱད་མཁན་ལ་ཞིབ་དཔྱད་བྱེད། འདེམས་པ་ / ཡོང་ཁུངས་ / ཁྲིམས་དབང་ / གཏན་འཁེལ་ / འོད་སྣང་།", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "HUMAN_IN_LOOP": {"term": "འཁོར་ལོའི་ནང་མི", "definition": "མིས་འགན་ལེན་དགོས་སམ། AUTO / HUMAN_REVIEW / STOP.", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "EXPLAINABILITY": {"term": "འགྲེལ་བཤད་བྱེད་ཐུབ་པ", "definition": "མིས་འདི་ཚིག་གྲུབ་གཅིག་ནང་ཤེས་ཐུབ་བམ། མིན་ན་ — ལྕགས་ཐག་ཆད་ཟིན།", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "AUDIT": {"term": "ཞིབ་དཔྱད", "definition": "འགྱུར་མེད་ཟིན་བྲིས། ནམ་ཡང་བསྐྱར་འབྲི་མི་བྱེད།", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "PRECEDENT": {"term": "སྔོན་དཔེ", "definition": "སྔོན་གྱི་གནད་དོན་ནས་ང་བཅས་ཀྱིས་གང་སློབ་སོང་། ལོ་རྒྱུས་ནས་གཞི་རྟེན་ཚད་ངོ་མ།", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "SCENARIO": {"term": "གནས་སྟངས", "definition": "ང་བཅས་ནོར་ན་། བྱེད་པ་+ཡང་དག་ / བྱེད་པ་+ནོར་བ་ / མི་བྱེད་པ་+ནོར་བ།", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "FALSE_POSITIVE": {"term": "ནོར་བའི་ཡང་དག", "definition": "ང་བཅས་ཀྱིས་བྱེད་པ་སྤེལ། འོན་ཀྱང་ཁྲིམས་ཐག་ FALSE རེད། མཚན་སྙན་གནོད་པ། ཁྲིམས་ཉེན་ཁ།", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
    "FALSE_NEGATIVE": {"term": "ནོར་བའི་མིན་པ", "definition": "ང་བཅས་ཀྱིས་བྱེད་པ་མ་སྤེལ། འོན་ཀྱང་ཁྲིམས་ཐག་ TRUE རེད། གནོད་པ་བྱུང་།", "source": "ང་བཅས་ཀྱི་ལམ་ལུགས།"},
}
```

## File 4: `src/glossary/glossary_ti.py`

```python
# src/glossary/glossary_ti.py
# ትግርኛ — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "ምኽባር", "definition": "ዝተግበር ሕጊ፣ ደንቢ፣ ፖሊሲ ምኽታል።", "source": "ትርጉምና"},
    "NORM": {"term": "ደንቢ", "definition": "ሕጊ፣ ደንቢ፣ ፖሊሲ፣ መስፈርት፣ ውዕል — ክኽበር ዝግብኦ ክፍል።", "source": "ትርጉምና"},
    "JURISDICTION": {"term": "ሥልጣን", "definition": "ናይ ኣየት ሃገር / ዞባ ሕጊ እዩ ዝሰርሕ። RU / EU / US / GLOBAL.", "source": "ትርጉምና"},
    "ANALYSIS_DEPTH": {"term": "ጥልቀት ትንተና", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. ዘይተረጋገጸ ብዙሕ = ጥልቀት ዝበለ ትንተና።", "source": "ስርዓትና"},
    "INFO_STATUS": {"term": "ኩነታት ሓበሬታ", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. ንምውሳን በቂ ድዩ?", "source": "ስርዓትና"},
    "FACT_CHECK": {"term": "ምርመራ ሓቂ", "definition": "ብዝተደጋገም መርትዖ ዝረጋገጽ መግለጺ ደረጃ ሃብ። አንቀጽ ሓደ ብሓደ ኣይመዝን።", "source": "IFCN"},
    "VERDICT": {"term": "ፍርዲ", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "መርትዖ", "definition": "ቀዳማይ > ካልእ > ሳልሳይ። ትኽክለኛ ጥቕሲ፣ ማጠቃለያ ኣይኮነን።", "source": "IFCN"},
    "TRIANGULATION": {"term": "ሰለስተ መረጋገጺ", "definition": "ልeast 2 ናጻ ምንጭታት፣ ዝተፈላለዩ ኣገባባት፣ ማበረታቻታት፣ ርእይቶታት።", "source": "OSINT"},
    "UNCERTAINTY": {"term": "ዘይርግጸጽ", "definition": "ነፍሲ ወከፍ ግምት = ዋጋ + ክልል + እምነት + ስለምንታይ ኣይንፈልጥን።", "source": "ስርዓትና"},
    "SOURCE_CREDIBILITY": {"term": "እምነት ምንጪ", "definition": "ነጥቢ ነፍሲ ወከፍ ምንጪ፦ ታሪኽ፣ ማበረታቻ፣ ኣገባብ፣ ናጽነት።", "source": "ስርዓትና"},
    "KNOWN_KNOWN": {"term": "ዝፍለጥ ዝፍለጥ", "definition": "ንፈልጥ ከም እንፈልጥ ንፈልጥ። ጽልዋ ተረጋጊጹ እዩ።", "source": "ማትሪክስ ራምስፌልድ"},
    "KNOWN_UNKNOWN": {"term": "ዝፍለጥ ዘይፍለጥ", "definition": "ንፈልጥ ከምዘይንፈልጥ ንፈልጥ። ዝተወሰነ ሕቶ ኣሎ፣ መልሲ የለን።", "source": "ማትሪክስ ራምስፌልድ"},
    "UNKNOWN_KNOWN": {"term": "ዘይፍለጥ ዝፍለጥ", "definition": "ንፈልጥ ከም እንፈልጥ ኣይንፈልጥን። ፍልጠት ኣብ ውድብ ኣሎ፣ never to us.", "source": "ማትሪክስ ራምስፌልድ"},
    "UNKNOWN_UNKNOWN": {"term": "ዘይፍለጥ ዘይፍለጥ", "definition": "ንፈልጥ ከምዘይንፈልጥ ኣይንፈልጥን። ዓይነ ስውር ነጥቢ።", "source": "ማትሪክስ ራምስፌልድ"},
    "EMERGENT": {"term": "ዝወጽእ", "definition": "ውጽኢት ምትእስሳር ክፍልታት፣ ካብ ክፍል ሓደ ክትንበ ኣይክእልን።", "source": "ስርዓትና"},
    "RISK": {"term": "ሓደጋ", "definition": "ጽልዋ ዘይርግጸጽ ኣብ ዕላማታት። ሓደጋ = ዕድል × ክብደት።", "source": "ISO 31000"},
    "HARM": {"term": "ጉድኣት", "definition": "ዝተወሰነ ጉድኣት፦ ገንዘባዊ፣ ብሕታዊ፣ ድሕነት፣ ሕጋዊ፣ ስም።", "source": "ስርዓትና"},
    "SEVERITY": {"term": "ክብደት", "definition": "ጉድኣት እንተ ተፈጺሙ ክንደይ ሕማቕ እዩ፦ 1-5።", "source": "ስርዓትና"},
    "LIKELIHOOD": {"term": "ዕድል", "definition": "ዕድል ምፍጻም።", "source": "ISO 31000"},
    "MITIGATION": {"term": "ምንካይ", "definition": "ሓደጋ ንካይ / ኣጥፍእ / ኣመሓላለፍ / ርከብ።", "source": "ስርዓትና"},
    "REVERSIBILITY": {"term": "ምምላስ ዝከኣል", "definition": "ጉድኣት ክምለስ ይከኣል ድዩ? ብምሉእ / ብከፊል / ክምለስ ኣይከኣልን።", "source": "ስርዓትና"},
    "HAZARD_SOURCE": {"term": "ምንጪ ሓደጋ", "definition": "ጉድኣት ከምጽእ ዝኽእል፦ ሰብ፣ ቴክኖሎጂ፣ ዳታ፣ ሂደት፣ ወጻኢ፣ መዋቕር፣ ሓበሬታ።", "source": "ስርዓትና"},
    "HARM_CHAIN": {"term": "ሰንሰለት ጉድኣት", "definition": "ምንጪ → ቀስቃሲ → መንገዲ → ተጋላጭነት → ጉድኣት።", "source": "ስርዓትና"},
    "BREAKPOINT": {"term": "ነጥቢ ምብትካ", "definition": "ሰንሰለት ኣበይ ብርኺስ ክንሰብሮ፦ ምንጪ / ቀስቃሲ / መንገዲ / ተጋላጭነት።", "source": "ስርዓትና"},
    "CASCADE": {"term": "ተከታታሊ", "definition": "ጉድኣት ሓደ ካልእ ይጎትት። ምልጋስ፦ ቀጥታ / ብዘይ ቀጥታ / ዝተኣከበ / ተከታታሊ።", "source": "ስርዓትና"},
    "BASE_RATE": {"term": "መሠረታዊ መጠን", "definition": "ዕድል ቅድሚ መርትዖ። ብሓፈሻ እዚ ክንደይ ጊዜ ይፍጸም?", "source": "ቤይስ"},
    "BAYES_THEOREM": {"term": "ቲዎረም ቤይስ", "definition": "ቅድሚ → መርትዖ → ድሕሪ። P(A|B) = P(B|A) × P(A) / P(B)።", "source": "ቤይስ"},
    "EXPECTED_VALUE": {"term": "ዝተጸበየ ዋጋ", "definition": "P × ዋጋ። ውሳነ «P ዓቢ እዩ» ኣይኮነን፣ «ረብሓ > ስሕተት?»", "source": "ስርዓትና"},
    "EXPECTED_LOSS": {"term": "ዝተጸበየ ስሕተት", "definition": "P × ጽልዋ።", "source": "ስርዓትና"},
    "OPTIMISM_BIAS": {"term": "ዝተጋገየ ተስፋ", "definition": "ወናኒ ሓሳብ P(ዓወት) ካብ ሓቂ ንላዕሊ ይገምት። LR=0.7 ማስተካከል።", "source": "ስርዓትና, N7"},
    "CRIMINAL_LIABILITY": {"term": "ሓላፍነት ወንጀል", "definition": "መንግስቲ vs ሰብ፣ መቕጻዕቲ፣ ኣካላት ወንጀል የድሊ።", "source": "ትርጉምና"},
    "CIVIL_LIABILITY": {"term": "ሓላፍነት ሲቪል", "definition": "ዝተጎድአ vs ሰብ፣ ካሳ / ጉድኣት።", "source": "ትርጉምና"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "ዝተከልከለ ተግባር / ምንቅስቓስ ዘይብሉ። ኣካል C1-act.", "source": "ሕጊ ወንጀል"},
    "MENS_REA": {"term": "Mens Rea", "definition": "ኩነታት ኣእምሮ፦ ብዓይነት / ቸልተኝነት / ግዴለሽነት።", "source": "ሕጊ ወንጀል"},
    "CAUSATION": {"term": "ምኽንያት", "definition": "ተግባረይ ጉድኣት ኣምጺኡ። ቀጥታዊ ምኽንያታዊ ርክብ።", "source": "ትርጉምና"},
    "FORESEEABILITY": {"term": "ክትንበ ዝከኣል", "definition": "ንሰብ ምክንያታዊ ጉድኣት ክትንበ ዝከኣል ነይሩ ድዩ?", "source": "ትርጉምና, V5"},
    "DUTY": {"term": "ግደታ", "definition": "ብሕጊ፣ ብውዕል፣ ብሥራሕ — ንዝተጎድአ ግደታ ነይሩ ድዩ?", "source": "ትርጉምና, V1"},
    "CONTACT_PLAN": {"term": "መደብ ርክብ", "definition": "መን ከምንርከብ፣ ብኣየናይ ቅደም ተከተል። MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "ስርዓትና"},
    "DECISION_MAKER": {"term": "ወሳኒ", "definition": "ብዘይኦም ክንሰርሕ ኣይንኽእልን።", "source": "ስርዓትና"},
    "MEDIATOR": {"term": "ኣስታራቂ", "definition": "ኣብ ክርክር ገለልተኛ ኣስታራቂ። ኣብ ክርክር ቀጥታዊ ዝርርብ ሓደገኛ እዩ።", "source": "ስርዓትና"},
    "REFERRAL": {"term": "መወከሲ", "definition": "ጉዳይ ናብ ኤጀንሲ ተላኢኹ፣ ህጽጽታ፣ እንታይ ክመሓላለፍ። EMERGENCY / URGENT / SOON / ROUTINE.", "source": "ስርዓትና"},
    "MANDATORY": {"term": "ግደታ", "definition": "ግድን ክመሓላለፍ ኣለዎ፣ ብናትና ክንፈትሖ ኣይንኽእልን። ሰብ ከረጋግጽ ኣለዎ።", "source": "ስርዓትና"},
    "ADVERSARIAL": {"term": "ተጻራሪ", "definition": "ናትና መደምደሚያ ምብታኽ ፈተነ። ብትኽክል 3 ተጻራሪ ክርክር።", "source": "ስርዓትና"},
    "BIAS": {"term": "ኣድልዎ", "definition": "መርማሪ መርምር። ምርጫ / ምንጪ / ሥልጣን / ምርግጋጽ / ተስፋ።", "source": "ስርዓትና"},
    "HUMAN_IN_LOOP": {"term": "ሰብ ኣብ ምትእስሳር", "definition": "ሰብ ክወስድ ይግብኦ ድዩ? AUTO / HUMAN_REVIEW / STOP.", "source": "ስርዓትና"},
    "EXPLAINABILITY": {"term": "ክብራህረ ዝከኣል", "definition": "ሰብ እዚ ብ1 አንቀጽ ክርድኦ ይከኣል ድዩ? እንተ ዘይኮነ — ሰንሰለት ተሰቢሩ እዩ።", "source": "ስርዓትና"},
    "AUDIT": {"term": "ኦዲት", "definition": "ዘይልወጥ መዝገብ። never overwrite.", "source": "ስርዓትና"},
    "PRECEDENT": {"term": "ቅድመ ምሳሌ", "definition": "ካብ ዝሓለፉ ጉዳያት እንታይ ተማሂርና? ካብ ታሪኽ ሓቂ መሠረታዊ መጠን።", "source": "ስርዓትና"},
    "SCENARIO": {"term": "ሁኔታ", "definition": "ተሳሒትና እንተኾይና? ተግባር+ትክክል / ተግባር+ጌጋ / ተግባር የለን+ጌጋ።", "source": "ስርዓትና"},
    "FALSE_POSITIVE": {"term": "ሓሶት ኣወንታዊ", "definition": "ሰሪሕና፣ ግን ፍርዲ FALSE ነይሩ። ጉድኣት ስም፣ ሕጋዊ ሓደጋ።", "source": "ስርዓትና"},
    "FALSE_NEGATIVE": {"term": "ሓሶት ኣሉታዊ", "definition": "ኣይሰራሕናን፣ ግን ፍርዲ TRUE ነይሩ። ጉድኣት ተፈጺሙ።", "source": "ስርዓትና"},
}
```

> Fix 3 stray English bits in `ti` when saving:
> - `TRIANGULATION`: `"ልeast 2..."` → `"ቢያንስ 2..."`
> - `UNKNOWN_KNOWN`: `"never to us."` → `"ገና ናብና ኣይመጸን።"`
> - `AUDIT`: `"never overwrite."` → `"ንሓወይ ኣይትጽሓፍ።"`

---
