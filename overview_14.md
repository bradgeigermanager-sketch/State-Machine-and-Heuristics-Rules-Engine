---

## File 5: `src/glossary/glossary_az.py`

```python
# src/glossary/glossary_az.py
# Azərbaycan — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "Uyğunluq", "definition": "Tətbiq olunan qanuna, qaydalara, siyasətə əməl etmək.", "source": "Bizim tərifimiz"},
    "NORM": {"term": "Norma", "definition": "Qanun, qayda, siyasət, standart, müqavilə — əməl edilməli vahid.", "source": "Bizim tərifimiz"},
    "JURISDICTION": {"term": "Yurisdiksiya", "definition": "Hansı ölkənin / regionun qanunu tətbiq olunur. RU / EU / US / GLOBAL.", "source": "Bizim tərifimiz"},
    "ANALYSIS_DEPTH": {"term": "Təhlil dərinliyi", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. Daha çox qeyri-müəyyənlik = daha dərin təhlil.", "source": "Sistemimiz"},
    "INFO_STATUS": {"term": "Məlumat statusu", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. Qərar vermək üçün kifayətdirmi?", "source": "Sistemimiz"},
    "FACT_CHECK": {"term": "Fakt yoxlanışı", "definition": "Yoxlanıla bilən iddianı təkrar istehsal oluna bilən sübutla qiymətləndir. Heç vaxt paraqrafı qiymətləndirmə.", "source": "IFCN"},
    "VERDICT": {"term": "Hökm", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "Sübut", "definition": "İlkin > İkinci > Üçüncü. Dəqiq sitat, xülasə deyil.", "source": "IFCN"},
    "TRIANGULATION": {"term": "Triangulyasiya", "definition": "Ən azı 2 müstəqil mənbə, fərqli metodlar, stimullar, baxışlarla.", "source": "OSINT"},
    "UNCERTAINTY": {"term": "Qeyri-müəyyənlik", "definition": "Hər qiymətləndirmə = Dəyər + Aralıq + Etibar + Niyə bilmirik.", "source": "Sistemimiz"},
    "SOURCE_CREDIBILITY": {"term": "Mənbə etibarlılığı", "definition": "Hər mənbəyə görə xal: tarixçə, stimul, metod, müstəqillik.", "source": "Sistemimiz"},
    "KNOWN_KNOWN": {"term": "Məlum məlum", "definition": "Bilirik ki, bilirik. Təsir təsdiqlənib.", "source": "Rumsfeld Matrisi"},
    "KNOWN_UNKNOWN": {"term": "Məlum naməlum", "definition": "Bilirik ki, bilmirik. Konkret sual var, cavab yoxdur.", "source": "Rumsfeld Matrisi"},
    "UNKNOWN_KNOWN": {"term": "Naməlum məlum", "definition": "Bilmirik ki, bilirik. Bilik təşkilatda var, hələ bizə çatmayıb.", "source": "Rumsfeld Matrisi"},
    "UNKNOWN_UNKNOWN": {"term": "Naməlum naməlum", "definition": "Bilmirik ki, bilmirik. Kor nöqtə.", "source": "Rumsfeld Matrisi"},
    "EMERGENT": {"term": "Yaranan", "definition": "Hissələrin qarşılıqlı təsirinin nəticəsi, bir hissədən proqnozlaşdırıla bilməz.", "source": "Sistemimiz"},
    "RISK": {"term": "Risk", "definition": "Qeyri-müəyyənliyin məqsədlərə təsiri. Risk = Ehtimal × Şiddət.", "source": "ISO 31000"},
    "HARM": {"term": "Zərər", "definition": "Konkret zərər: Maliyyə, Məxfilik, Təhlükəsizlik, Hüquqi, Reputasiya.", "source": "Sistemimiz"},
    "SEVERITY": {"term": "Şiddət", "definition": "Zərər baş versə, nə qədər pisdir: 1-5.", "source": "Sistemimiz"},
    "LIKELIHOOD": {"term": "Ehtimal", "definition": "Baş vermə şansı.", "source": "ISO 31000"},
    "MITIGATION": {"term": "Yüngülləşdirmə", "definition": "Riski azalt / aradan qaldır / ötür / aşkarla.", "source": "Sistemimiz"},
    "REVERSIBILITY": {"term": "Geri dönmə", "definition": "Zərəri geri qaytarmaq olarmı? Tamamilə / Qismən / Geri dönməz.", "source": "Sistemimiz"},
    "HAZARD_SOURCE": {"term": "Təhlükə mənbəyi", "definition": "Zərər verə biləcək şey: İnsan, Texnologiya, Data, Proses, Xarici, Struktur, İnformasiya.", "source": "Sistemimiz"},
    "HARM_CHAIN": {"term": "Zərər zənciri", "definition": "Mənbə → Tətikçi → Yol → Zəiflik → Zərər.", "source": "Sistemimiz"},
    "BREAKPOINT": {"term": "Qırılma nöqtəsi", "definition": "Zənciri ən ucuz harada qıraq: mənbə / tətikçi / yol / zəiflik.", "source": "Sistemimiz"},
    "CASCADE": {"term": "Kaskad", "definition": "Bir zərər digərini çəkir. Məruz qalma: Birbaşa / Dolayı / Yığılan / Kaskad.", "source": "Sistemimiz"},
    "BASE_RATE": {"term": "Baza dərəcəsi", "definition": "Sübutdan əvvəlki ehtimal. Ümumiyyətlə bu nə qədər tez-tez baş verir?", "source": "Bayes"},
    "BAYES_THEOREM": {"term": "Bayes teoremi", "definition": "Əvvəl → Sübut → Sonra. P(A|B) = P(B|A) × P(A) / P(B).", "source": "Bayes"},
    "EXPECTED_VALUE": {"term": "Gözlənilən dəyər", "definition": "P × Dəyər. Qərar «P böyükdür» deyil, «Fayda > Zərər?»", "source": "Sistemimiz"},
    "EXPECTED_LOSS": {"term": "Gözlənilən zərər", "definition": "P × Təsir.", "source": "Sistemimiz"},
    "OPTIMISM_BIAS": {"term": "Optimistlik meyli", "definition": "İdeya sahibi P(uğur)-u reallıqdan yüksək qiymətləndirir. LR=0.7 ilə kalibrlə.", "source": "Sistemimiz, N7"},
    "CRIMINAL_LIABILITY": {"term": "Cinayət məsuliyyəti", "definition": "Dövlət vs şəxs, cəza, cinayət elementləri lazımdır.", "source": "Bizim tərifimiz"},
    "CIVIL_LIABILITY": {"term": "Mülki məsuliyyət", "definition": "Zərərçəkən vs şəxs, kompensasiya / zərər.", "source": "Bizim tərifimiz"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "Qadağan olunmuş əməl / hərəkətsizlik. Element C1-act.", "source": "Cinayət hüququ"},
    "MENS_REA": {"term": "Mens Rea", "definition": "Psixi vəziyyət: Qəsdən / Ehtiyatsızlıq / Məsuliyyətsizlik.", "source": "Cinayət hüququ"},
    "CAUSATION": {"term": "Səbəbiyyət", "definition": "Mənim əməlim zərər gətirdi. Birbaşa səbəb əlaqəsi.", "source": "Bizim tərifimiz"},
    "FORESEEABILITY": {"term": "Öngörülə bilənlik", "definition": "Ağıllı insan üçün zərər öngörülə bilərdimi?", "source": "Bizim tərifimiz, V5"},
    "DUTY": {"term": "Vəzifə", "definition": "Qanun, müqavilə, rol ilə zərərçəkənə qarşı vəzifə var idimi?", "source": "Bizim tərifimiz, V1"},
    "CONTACT_PLAN": {"term": "Əlaqə planı", "definition": "Kiminlə, hansı ardıcıllıqla əlaqə saxlayaq. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "Sistemimiz"},
    "DECISION_MAKER": {"term": "Qərar verən", "definition": "Onlarsız hərəkət edə bilmərik.", "source": "Sistemimiz"},
    "MEDIATOR": {"term": "Mediator", "definition": "Mübahisədə neytral mediator. Mübahisədə birbaşa söhbət təhlükəlidir.", "source": "Sistemimiz"},
    "REFERRAL": {"term": "Göndərmə", "definition": "İş agentliyə göndərildi, təcililik, nə ötürüləcək. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "Sistemimiz"},
    "MANDATORY": {"term": "Məcburi", "definition": "Mütləq göndərilməlidir, təkbaşına həll edə bilmərik. İnsan təsdiqləməlidir.", "source": "Sistemimiz"},
    "ADVERSARIAL": {"term": "Əks", "definition": "Öz nəticəmizi qırmağa çalışmaq. Dəqiq 3 əks arqument.", "source": "Sistemimiz"},
    "BIAS": {"term": "Meyl", "definition": "Yoxlayanı yoxla. Seçim / Mənbə / Yurisdiksiya / Təsdiq / Optimizm.", "source": "Sistemimiz"},
    "HUMAN_IN_LOOP": {"term": "Dövrədə insan", "definition": "İnsan götürməlidirmi? AUTO / HUMAN_REVIEW / STOP.", "source": "Sistemimiz"},
    "EXPLAINABILITY": {"term": "İzah oluna bilənlik", "definition": "İnsan bunu 1 paraqrafda başa düşə bilərmi? Yoxsa — zəncir qırılıb.", "source": "Sistemimiz"},
    "AUDIT": {"term": "Audit", "definition": "Dəyişməz jurnal. Heç vaxt üzərinə yazma.", "source": "Sistemimiz"},
    "PRECEDENT": {"term": "Presedent", "definition": "Keçmiş işlərdən nə öyrəndik? Tarixdən həqiqi baza dərəcəsi.", "source": "Sistemimiz"},
    "SCENARIO": {"term": "Ssenari", "definition": "Yanılırıqsa? Hərəkət+Doğru / Hərəkət+Səhv / Hərəkət yox+Səhv.", "source": "Sistemimiz"},
    "FALSE_POSITIVE": {"term": "Yalan müsbət", "definition": "Hərəkət etdik, amma hökm FALSE idi. Reputasiya zərəri, hüquqi risk.", "source": "Sistemimiz"},
    "FALSE_NEGATIVE": {"term": "Yalan mənfi", "definition": "Hərəkət etmədik, amma hökm TRUE idi. Zərər baş verdi.", "source": "Sistemimiz"},
}
```

## File 6: `src/glossary/glossary_kk.py`

```python
# src/glossary/glossary_kk.py
# Қазақша — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "Сәйкестік", "definition": "Қолданылатын заңға, ережелерге, саясатқа бағыну.", "source": "Біздің анықтамамыз"},
    "NORM": {"term": "Норма", "definition": "Заң, ереже, саясат, стандарт, келісімшарт — сақталуы тиіс бірлік.", "source": "Біздің анықтамамыз"},
    "JURISDICTION": {"term": "Юрисдикция", "definition": "Қай елдің / аймақтың заңы қолданылады. RU / EU / US / GLOBAL.", "source": "Біздің анықтамамыз"},
    "ANALYSIS_DEPTH": {"term": "Талдау тереңдігі", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. Белгісіздік көп = терең талдау.", "source": "Біздің жүйе"},
    "INFO_STATUS": {"term": "Ақпарат күйі", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. Шешім қабылдауға жеткілікті ме?", "source": "Біздің жүйе"},
    "FACT_CHECK": {"term": "Фактіні тексеру", "definition": "Қайта өндіруге болатын дәлелмен тексерілетін тұжырымды бағала. Ешқашан абзацты бағалама.", "source": "IFCN"},
    "VERDICT": {"term": "Үкім", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "Дәлел", "definition": "Бастапқы > Екінші > Үшінші. Дәл дәйексөз, қысқарту емес.", "source": "IFCN"},
    "TRIANGULATION": {"term": "Триангуляция", "definition": "Кем дегенде 2 тәуелсіз дереккөз, әртүрлі әдістермен, ынталандырумен, көзқараспен.", "source": "OSINT"},
    "UNCERTAINTY": {"term": "Белгісіздік", "definition": "Әрбір бағалау = Мән + Ауқым + Сенімділік + Неге білмейміз.", "source": "Біздің жүйе"},
    "SOURCE_CREDIBILITY": {"term": "Дереккөз сенімділігі", "definition": "Әр дереккөзге ұпай: тарих, ынталандыру, әдіс, тәуелсіздік.", "source": "Біздің жүйе"},
    "KNOWN_KNOWN": {"term": "Белгілі белгілі", "definition": "Біз білеміз, біз білеміз. Әсер расталды.", "source": "Рамсфелд матрицасы"},
    "KNOWN_UNKNOWN": {"term": "Белгілі белгісіз", "definition": "Біз білеміз, біз білмейміз. Нақты сұрақ бар, жауап жоқ.", "source": "Рамсфелд матрицасы"},
    "UNKNOWN_KNOWN": {"term": "Белгісіз белгілі", "definition": "Біз білмейміз, біз білеміз. Білім ұйымда бар, әлі бізге жеткен жоқ.", "source": "Рамсфелд матрицасы"},
    "UNKNOWN_UNKNOWN": {"term": "Белгісіз белгісіз", "definition": "Біз білмейміз, біз білмейміз. Соқыр нүкте.", "source": "Рамсфелд матрицасы"},
    "EMERGENT": {"term": "Пайда болатын", "definition": "Бөліктердің өзара әрекеттесуінің нәтижесі, бір бөліктен болжау мүмкін емес.", "source": "Біздің жүйе"},
    "RISK": {"term": "Тәуекел", "definition": "Белгісіздіктің мақсаттарға әсері. Тәуекел = Ықтималдық × Ауырлық.", "source": "ISO 31000"},
    "HARM": {"term": "Зиян", "definition": "Нақты залал: Қаржылық, Құпиялылық, Қауіпсіздік, Құқықтық, Бедел.", "source": "Біздің жүйе"},
    "SEVERITY": {"term": "Ауырлық", "definition": "Зиян болса, қаншалықты жаман: 1-5.", "source": "Біздің жүйе"},
    "LIKELIHOOD": {"term": "Ықтималдық", "definition": "Болу мүмкіндігі.", "source": "ISO 31000"},
    "MITIGATION": {"term": "Жеңілдету", "definition": "Тәуекелді азайт / жой / ауыстыр / анықта.", "source": "Біздің жүйе"},
    "REVERSIBILITY": {"term": "Қайтымдылық", "definition": "Зиянды қайтаруға бола ма? Толық / Ішінара / Қайтымсыз.", "source": "Біздің жүйе"},
    "HAZARD_SOURCE": {"term": "Қауіп көзі", "definition": "Зиян келтіре алатын нәрсе: Адам, Технология, Деректер, Процесс, Сыртқы, Құрылым, Ақпарат.", "source": "Біздің жүйе"},
    "HARM_CHAIN": {"term": "Зиян тізбегі", "definition": "Көз → Триггер → Жол → Осалдық → Зиян.", "source": "Біздің жүйе"},
    "BREAKPOINT": {"term": "Үзу нүктесі", "definition": "Тізбекті ең арзан қайда үземіз: көз / триггер / жол / осалдық.", "source": "Біздің жүйе"},
    "CASCADE": {"term": "Каскад", "definition": "Бір зиян екіншісін тартады. Әсер ету: Тікелей / Жанама / Жинақталған / Каскад.", "source": "Біздің жүйе"},
    "BASE_RATE": {"term": "Базалық мөлшерлеме", "definition": "Дәлелге дейінгі ықтималдық. Жалпы бұл қаншалықты жиі болады?", "source": "Байес"},
    "BAYES_THEOREM": {"term": "Байес теоремасы", "definition": "Алдыңғы → Дәлел → Кейінгі. P(A|B) = P(B|A) × P(A) / P(B).", "source": "Байес"},
    "EXPECTED_VALUE": {"term": "Күтілетін мән", "definition": "P × Мән. Шешім «P үлкен» емес, «Пайда > Шығын?»", "source": "Біздің жүйе"},
    "EXPECTED_LOSS": {"term": "Күтілетін шығын", "definition": "P × Әсер.", "source": "Біздің жүйе"},
    "OPTIMISM_BIAS": {"term": "Оптимизм ығысуы", "definition": "Идея иесі P(табыс)-ты шындықтан жоғары бағалайды. LR=0.7 калибрлеу.", "source": "Біздің жүйе, N7"},
    "CRIMINAL_LIABILITY": {"term": "Қылмыстық жауапкершілік", "definition": "Мемлекет vs адам, жаза, қылмыс элементтері қажет.", "source": "Біздің анықтамамыз"},
    "CIVIL_LIABILITY": {"term": "Азаматтық жауапкершілік", "definition": "Зардап шегуші vs адам, өтемақы / залал.", "source": "Біздің анықтамамыз"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "Тыйым салынған әрекет / әрекетсіздік. Элемент C1-act.", "source": "Қылмыстық құқық"},
    "MENS_REA": {"term": "Mens Rea", "definition": "Психикалық күй: Қасақана / Абайсыздық / Жауапсыздық.", "source": "Қылмыстық құқық"},
    "CAUSATION": {"term": "Себептілік", "definition": "Менің әрекетім зиян әкелді. Тікелей себептік байланыс.", "source": "Біздің анықтамамыз"},
    "FORESEEABILITY": {"term": "Болжау мүмкіндігі", "definition": "Ақылға қонымды адам үшін зиян болжамды болды ма?", "source": "Біздің анықтамамыз, V5"},
    "DUTY": {"term": "Міндет", "definition": "Заң, келісімшарт, рөл бойынша зардап шегушіге міндет болды ма?", "source": "Біздің анықтамамыз, V1"},
    "CONTACT_PLAN": {"term": "Байланыс жоспары", "definition": "Кіммен, қандай ретпен байланысамыз. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "Біздің жүйе"},
    "DECISION_MAKER": {"term": "Шешім қабылдаушы", "definition": "Онсыз біз әрекет ете алмаймыз.", "source": "Біздің жүйе"},
    "MEDIATOR": {"term": "Медиатор", "definition": "Дауда бейтарап медиатор. Дауда тікелей сөйлесу қауіпті.", "source": "Біздің жүйе"},
    "REFERRAL": {"term": "Жолдама", "definition": "Іс агенттікке жіберілді, жеделдік, не беру керек. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "Біздің жүйе"},
    "MANDATORY": {"term": "Міндетті", "definition": "Міндетті түрде жолдау керек, жалғыз шеше алмаймыз. Адам растауы керек.", "source": "Біздің жүйе"},
    "ADVERSARIAL": {"term": "Қарсы", "definition": "Өз қорытындымызды бұзуға тырысу. Дәл 3 қарсы дәлел.", "source": "Біздің жүйе"},
    "BIAS": {"term": "Ығысу", "definition": "Тексерушіні тексер. Таңдау / Дереккөз / Юрисдикция / Растау / Оптимизм.", "source": "Біздің жүйе"},
    "HUMAN_IN_LOOP": {"term": "Циклдағы адам", "definition": "Адам алуы керек пе? AUTO / HUMAN_REVIEW / STOP.", "source": "Біздің жүйе"},
    "EXPLAINABILITY": {"term": "Түсіндірілетіндік", "definition": "Адам мұны 1 абзацта түсіне ала ма? Жоқ болса — тізбек үзілген.", "source": "Біздің жүйе"},
    "AUDIT": {"term": "Аудит", "definition": "Өзгермейтін журнал. Ешқашан қайта жазба.", "source": "Біздің жүйе"},
    "PRECEDENT": {"term": "Прецедент", "definition": "Өткен істерден не үйрендік? Тарихтан нақты базалық мөлшерлеме.", "source": "Біздің жүйе"},
    "SCENARIO": {"term": "Сценарий", "definition": "Қателессек ше? Әрекет+Дұрыс / Әрекет+Қате / Әрекет жоқ+Қате.", "source": "Біздің жүйе"},
    "FALSE_POSITIVE": {"term": "Жалған оң", "definition": "Әрекет еттік, бірақ үкім FALSE болды. Бедел зияны, құқықтық тәуекел.", "source": "Біздің жүйе"},
    "FALSE_NEGATIVE": {"term": "Жалған теріс", "definition": "Әрекет етпедік, бірақ үкім TRUE болды. Зиян болды.", "source": "Біздің жүйе"},
}
```

---

## Update `src/glossary/**init**.py` — Add Batch C (all 6)

```python
from .glossary_km import GLOSSARY as GLOSSARY_KM
from .glossary_lo import GLOSSARY as GLOSSARY_LO
from .glossary_ka import GLOSSARY as GLOSSARY_KA
from .glossary_hy import GLOSSARY as GLOSSARY_HY
from .glossary_az import GLOSSARY as GLOSSARY_AZ
from .glossary_kk import GLOSSARY as GLOSSARY_KK

# In GLOSSARIES dict, add:
#   "km": GLOSSARY_KM,
#   "lo": GLOSSARY_LO,
#   "ka": GLOSSARY_KA,
#   "hy": GLOSSARY_HY,
#   "az": GLOSSARY_AZ,
#   "kk": GLOSSARY_KK,

# In LANGUAGE_NAMES dict, add:
#   "km": "ខ្មែរ",
#   "lo": "ລາວ",
#   "ka": "ქართული",
#   "hy": "Հայերեն",
#   "az": "Azərbaycan",
#   "kk": "Қазақша",
```

Also add to `src/llm/explain_llm.py` `lang_names`:

```python
#   "km": "Khmer (ខ្មែរ)", "lo": "Lao (ລາວ)", "ka": "Georgian (ქართული)",
#   "hy": "Armenian (Հայերեն)", "az": "Azerbaijani (Azərbaycan)", "kk": "Kazakh (Қазақша)",
```

---

## Quick Test — 40 Languages

```python
# test_glossary40.py
from src.glossary import GLOSSARIES

print(f"Languages: {len(GLOSSARIES)} — should be 40")
base = set(GLOSSARIES["en"].keys())
for lang, gl in GLOSSARIES.items():
    missing = base - set(gl.keys())
    assert not missing, f"{lang} missing: {missing}"
    for k, v in gl.items():
        assert v["term"].strip() and v["definition"].strip(), f"{lang}:{k} empty"
print(f"All {len(GLOSSARIES)} glossaries have {len(base)} keys — PASS")

print("\nRISK in Batch C:")
for lang in ["km", "lo", "ka", "hy", "az", "kk"]:
    print(f"{lang}: {GLOSSARIES[lang]['RISK']['term']}")
```

---
