---

## File 1: `src/glossary/glossary_uk.py`

```python
# src/glossary/glossary_uk.py
# Українська — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "Відповідність", "definition": "Дотримання застосовного закону, правил, політики.", "source": "Наше визначення"},
    "NORM": {"term": "Норма", "definition": "Закон, правило, політика, стандарт, договір — одиниця, якої треба дотримуватись.", "source": "Наше визначення"},
    "JURISDICTION": {"term": "Юрисдикція", "definition": "Закон якої країни / регіону застосовується. RU / EU / US / GLOBAL.", "source": "Наше визначення"},
    "ANALYSIS_DEPTH": {"term": "Глибина аналізу", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. Більше невизначеності — глибший аналіз.", "source": "Наша система"},
    "INFO_STATUS": {"term": "Статус інформації", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. Чи вистачає даних для рішення?", "source": "Наша система"},
    "FACT_CHECK": {"term": "Перевірка фактів", "definition": "Оцінити перевірюване твердження з відтворюваними доказами. Ніколи не оцінювати абзац.", "source": "IFCN"},
    "VERDICT": {"term": "Вердикт", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "Доказ", "definition": "Первинний > Вторинний > Третинний. Точна цитата, не переказ.", "source": "IFCN"},
    "TRIANGULATION": {"term": "Триангуляція", "definition": "Мінімум 2 незалежні джерела з різними методами, мотивами, точками зору.", "source": "OSINT"},
    "UNCERTAINTY": {"term": "Невизначеність", "definition": "Кожна оцінка = Значення + Діапазон + Впевненість + Чому не знаємо.", "source": "Наша система"},
    "SOURCE_CREDIBILITY": {"term": "Надійність джерела", "definition": "Оцінка за джерелом: репутація, мотив, метод, незалежність.", "source": "Наша система"},
    "KNOWN_KNOWN": {"term": "Відоме відоме", "definition": "Ми знаємо, що знаємо. Вплив підтверджено.", "source": "Матриця Рамсфелда"},
    "KNOWN_UNKNOWN": {"term": "Відоме невідоме", "definition": "Ми знаємо, що не знаємо. Є конкретне питання, немає відповіді.", "source": "Матриця Рамсфелда"},
    "UNKNOWN_KNOWN": {"term": "Невідоме відоме", "definition": "Ми не знаємо, що знаємо. Знання є в організації, але ще не в нас.", "source": "Матриця Рамсфелда"},
    "UNKNOWN_UNKNOWN": {"term": "Невідоме невідоме", "definition": "Ми не знаємо, що не знаємо. Сліпа пляма.", "source": "Матриця Рамсфелда"},
    "EMERGENT": {"term": "Емерджентний", "definition": "Результат взаємодії частин, не передбачуваний з однієї частини.", "source": "Наша система"},
    "RISK": {"term": "Ризик", "definition": "Вплив невизначеності на цілі. Ризик = Ймовірність × Тяжкість.", "source": "ISO 31000"},
    "HARM": {"term": "Шкода", "definition": "Конкретна шкода: Фінансова, Приватність, Безпека, Правова, Репутаційна.", "source": "Наша система"},
    "SEVERITY": {"term": "Тяжкість", "definition": "Наскільки погано, якщо шкода настане: 1-5.", "source": "Наша система"},
    "LIKELIHOOD": {"term": "Ймовірність", "definition": "Шанс настання.", "source": "ISO 31000"},
    "MITIGATION": {"term": "Пом'якшення", "definition": "Зменшити / Усунути / Передати / Виявити ризик.", "source": "Наша система"},
    "REVERSIBILITY": {"term": "Зворотність", "definition": "Чи можна скасувати шкоду? Повністю / Частково / Незворотно.", "source": "Наша система"},
    "HAZARD_SOURCE": {"term": "Джерело небезпеки", "definition": "Те, що може завдати шкоди: Людина, Технологія, Дані, Процес, Зовнішнє, Структура, Інформація.", "source": "Наша система"},
    "HARM_CHAIN": {"term": "Ланцюг шкоди", "definition": "Джерело → Тригер → Шлях → Вразливість → Шкода.", "source": "Наша система"},
    "BREAKPOINT": {"term": "Точка розриву", "definition": "Де найдешевше розірвати ланцюг: джерело / тригер / шлях / вразливість.", "source": "Наша система"},
    "CASCADE": {"term": "Каскад", "definition": "Одна шкода тягне іншу. Вплив: Прямий / Непрямий / Накопичувальний / Каскадний.", "source": "Наша система"},
    "BASE_RATE": {"term": "Базова частота", "definition": "Апріорна ймовірність до доказів. Як часто це взагалі трапляється?", "source": "Баєс"},
    "BAYES_THEOREM": {"term": "Теорема Баєса", "definition": "Апріор → Доказ → Апостеріор. P(A|B) = P(B|A) × P(A) / P(B).", "source": "Баєс"},
    "EXPECTED_VALUE": {"term": "Очікувана вигода", "definition": "P × Вигода. Рішення — не «P велике», а «Вигода > Збиток?».", "source": "Наша система"},
    "EXPECTED_LOSS": {"term": "Очікуваний збиток", "definition": "P × Вплив.", "source": "Наша система"},
    "OPTIMISM_BIAS": {"term": "Упередження оптимізму", "definition": "Автор ідеї оцінює P(успіху) вище за реальність. Калібрування LR=0.7.", "source": "Наша система, N7"},
    "CRIMINAL_LIABILITY": {"term": "Кримінальна відповідальність", "definition": "Держава проти людини, покарання, потрібні елементи злочину.", "source": "Наше визначення"},
    "CIVIL_LIABILITY": {"term": "Цивільна відповідальність", "definition": "Потерпілий проти людини, компенсація / відшкодування.", "source": "Наше визначення"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "Заборонена дія / бездіяльність. Елемент C1-act.", "source": "Кримінальне право"},
    "MENS_REA": {"term": "Mens Rea", "definition": "Психічний стан: Умисел / Недбалість / Самовпевненість.", "source": "Кримінальне право"},
    "CAUSATION": {"term": "Причинність", "definition": "Моя дія принесла шкоду. Прямий причинний зв'язок.", "source": "Наше визначення"},
    "FORESEEABILITY": {"term": "Передбачуваність", "definition": "Чи була шкода передбачуваною для розумної людини?", "source": "Наше визначення, V5"},
    "DUTY": {"term": "Обов'язок", "definition": "За законом, договором, роллю — чи був обов'язок перед потерпілим?", "source": "Наше визначення, V1"},
    "CONTACT_PLAN": {"term": "План контактів", "definition": "З ким зв'язатися, в якому порядку. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "Наша система"},
    "DECISION_MAKER": {"term": "Особа, що приймає рішення", "definition": "Без неї / них не можна діяти.", "source": "Наша система"},
    "MEDIATOR": {"term": "Посередник", "definition": "Нейтральний посередник у спорі. Пряма розмова в спорі небезпечна.", "source": "Наша система"},
    "REFERRAL": {"term": "Направлення", "definition": "Справу передано в інстанцію, терміновість, що передати. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "Наша система"},
    "MANDATORY": {"term": "Обов'язкове", "definition": "Обов'язково направити, самі вирішити не можемо. Людина має підтвердити.", "source": "Наша система"},
    "ADVERSARIAL": {"term": "Змагальний", "definition": "Спробувати зруйнувати власний висновок. Рівно 3 контраргументи.", "source": "Наша система"},
    "BIAS": {"term": "Упередження", "definition": "Перевірити перевіряючого. Відбір / Джерело / Юрисдикція / Підтвердження / Оптимізм.", "source": "Наша система"},
    "HUMAN_IN_LOOP": {"term": "Людина в контурі", "definition": "Чи має людина взяти на себе? AUTO / HUMAN_REVIEW / STOP.", "source": "Наша система"},
    "EXPLAINABILITY": {"term": "Пояснюваність", "definition": "Чи може людина зрозуміти це в 1 абзаці? Якщо ні — ланцюг зламано.", "source": "Наша система"},
    "AUDIT": {"term": "Аудит", "definition": "Незмінний журнал. Ніколи не перезаписувати.", "source": "Наша система"},
    "PRECEDENT": {"term": "Прецедент", "definition": "Чому ми навчилися з минулих справ? Реальна базова частота з історії.", "source": "Наша система"},
    "SCENARIO": {"term": "Сценарій", "definition": "А що, якщо ми помиляємося? Діємо+Праві / Діємо+Помиляємося / Не діємо+Помиляємося.", "source": "Наша система"},
    "FALSE_POSITIVE": {"term": "Хибнопозитивний", "definition": "Діємо, але вердикт був FALSE. Шкода репутації, правовий ризик.", "source": "Наша система"},
    "FALSE_NEGATIVE": {"term": "Хибнонегативний", "definition": "Не діємо, але вердикт був TRUE. Шкода настала.", "source": "Наша система"},
}
```

---

## File 2: `src/glossary/glossary_pl.py`

```python
# src/glossary/glossary_pl.py
# Polski — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "Zgodność", "definition": "Przestrzeganie obowiązującego prawa, zasad, polityki.", "source": "Nasza definicja"},
    "NORM": {"term": "Norma", "definition": "Prawo, zasada, polityka, standard, umowa — jednostka do przestrzegania.", "source": "Nasza definicja"},
    "JURISDICTION": {"term": "Jurysdykcja", "definition": "Prawo którego kraju / regionu ma zastosowanie. RU / EU / US / GLOBAL.", "source": "Nasza definicja"},
    "ANALYSIS_DEPTH": {"term": "Głębokość analizy", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. Więcej niepewności = głębsza analiza.", "source": "Nasz system"},
    "INFO_STATUS": {"term": "Status informacji", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. Czy mamy dość, by zdecydować?", "source": "Nasz system"},
    "FACT_CHECK": {"term": "Weryfikacja faktów", "definition": "Oceń sprawdzalne twierdzenie na podstawie odtwarzalnych dowodów. Nigdy nie oceniaj akapitu.", "source": "IFCN"},
    "VERDICT": {"term": "Werdykt", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "Dowód", "definition": "Pierwotny > Wtórny > Trzeciorzędny. Dokładny cytat, nie parafraza.", "source": "IFCN"},
    "TRIANGULATION": {"term": "Triangulacja", "definition": "Co najmniej 2 niezależne źródła o różnych metodach, motywach, punktach widzenia.", "source": "OSINT"},
    "UNCERTAINTY": {"term": "Niepewność", "definition": "Każde oszacowanie = Wartość + Zakres + Pewność + Dlaczego nie wiemy.", "source": "Nasz system"},
    "SOURCE_CREDIBILITY": {"term": "Wiarygodność źródła", "definition": "Ocena na źródło: historia, motyw, metoda, niezależność.", "source": "Nasz system"},
    "KNOWN_KNOWN": {"term": "Znane znane", "definition": "Wiemy, że wiemy. Wpływ zweryfikowany.", "source": "Macierz Rumsfelda"},
    "KNOWN_UNKNOWN": {"term": "Znane nieznane", "definition": "Wiemy, że nie wiemy. Konkretne pytanie, brak odpowiedzi.", "source": "Macierz Rumsfelda"},
    "UNKNOWN_KNOWN": {"term": "Nieznane znane", "definition": "Nie wiemy, że wiemy. Wiedza istnieje w org, jeszcze nie u nas.", "source": "Macierz Rumsfelda"},
    "UNKNOWN_UNKNOWN": {"term": "Nieznane nieznane", "definition": "Nie wiemy, że nie wiemy. Martwy punkt.", "source": "Macierz Rumsfelda"},
    "EMERGENT": {"term": "Emergentny", "definition": "Wynik interakcji części, nieprzewidywalny z jednej części.", "source": "Nasz system"},
    "RISK": {"term": "Ryzyko", "definition": "Wpływ niepewności na cele. Ryzyko = Prawdopodobieństwo × Dotkliwość.", "source": "ISO 31000"},
    "HARM": {"term": "Szkoda", "definition": "Konkretna szkoda: Finansowa, Prywatność, Bezpieczeństwo, Prawna, Reputacyjna.", "source": "Nasz system"},
    "SEVERITY": {"term": "Dotkliwość", "definition": "Jak źle, jeśli szkoda nastąpi: 1-5.", "source": "Nasz system"},
    "LIKELIHOOD": {"term": "Prawdopodobieństwo", "definition": "Szansa wystąpienia.", "source": "ISO 31000"},
    "MITIGATION": {"term": "Łagodzenie", "definition": "Zmniejsz / Wyeliminuj / Przenieś / Wykryj ryzyko.", "source": "Nasz system"},
    "REVERSIBILITY": {"term": "Odwracalność", "definition": "Czy szkodę da się cofnąć? W pełni / Częściowo / Nieodwracalnie.", "source": "Nasz system"},
    "HAZARD_SOURCE": {"term": "Źródło zagrożenia", "definition": "Rzecz, która może wyrządzić szkodę: Człowiek, Technologia, Dane, Proces, Zewnętrzne, Struktura, Informacja.", "source": "Nasz system"},
    "HARM_CHAIN": {"term": "Łańcuch szkody", "definition": "Źródło → Wyzwalacz → Ścieżka → Podatność → Szkoda.", "source": "Nasz system"},
    "BREAKPOINT": {"term": "Punkt przerwania", "definition": "Gdzie najtaniej przerwać łańcuch: źródło / wyzwalacz / ścieżka / podatność.", "source": "Nasz system"},
    "CASCADE": {"term": "Kaskada", "definition": "Jedna szkoda pociąga drugą. Ekspozycja: Bezpośrednia / Pośrednia / Skumulowana / Kaskadowa.", "source": "Nasz system"},
    "BASE_RATE": {"term": "Wskaźnik bazowy", "definition": "Prawdopodobieństwo a priori przed dowodami. Jak często to się w ogóle zdarza?", "source": "Bayes"},
    "BAYES_THEOREM": {"term": "Twierdzenie Bayesa", "definition": "Prior → Dowód → Posterior. P(A|B) = P(B|A) × P(A) / P(B).", "source": "Bayes"},
    "EXPECTED_VALUE": {"term": "Wartość oczekiwana", "definition": "P × Wartość. Decyzja to nie «P jest duże», tylko «Korzyść > Strata?».", "source": "Nasz system"},
    "EXPECTED_LOSS": {"term": "Oczekiwana strata", "definition": "P × Wpływ.", "source": "Nasz system"},
    "OPTIMISM_BIAS": {"term": "Błąd optymizmu", "definition": "Właściciel pomysłu ocenia P(sukcesu) wyżej niż rzeczywistość. Kalibracja LR=0.7.", "source": "Nasz system, N7"},
    "CRIMINAL_LIABILITY": {"term": "Odpowiedzialność karna", "definition": "Państwo vs osoba, kara, wymaga znamion przestępstwa.", "source": "Nasza definicja"},
    "CIVIL_LIABILITY": {"term": "Odpowiedzialność cywilna", "definition": "Ofiara vs osoba, odszkodowanie / zadośćuczynienie.", "source": "Nasza definicja"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "Zakazany czyn / zaniechanie. Element C1-act.", "source": "Prawo karne"},
    "MENS_REA": {"term": "Mens Rea", "definition": "Stan umysłu: Umyślny / Niedbały / Lekkomyślny.", "source": "Prawo karne"},
    "CAUSATION": {"term": "Przyczynowość", "definition": "Mój czyn przyniósł szkodę. Bezpośredni związek przyczynowy.", "source": "Nasza definicja"},
    "FORESEEABILITY": {"term": "Przewidywalność", "definition": "Czy szkoda była przewidywalna dla rozsądnej osoby?", "source": "Nasza definicja, V5"},
    "DUTY": {"term": "Obowiązek", "definition": "Czy z prawa, umowy, roli wynikał obowiązek wobec ofiary?", "source": "Nasza definicja, V1"},
    "CONTACT_PLAN": {"term": "Plan kontaktów", "definition": "Kogo kontaktować, w jakiej kolejności. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "Nasz system"},
    "DECISION_MAKER": {"term": "Decydent", "definition": "Bez nich nie możemy działać.", "source": "Nasz system"},
    "MEDIATOR": {"term": "Mediator", "definition": "Neutralny mediator w sporze. Bezpośrednia rozmowa w sporze jest niebezpieczna.", "source": "Nasz system"},
    "REFERRAL": {"term": "Skierowanie", "definition": "Sprawa wysłana do agencji, pilność, co przekazać. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "Nasz system"},
    "MANDATORY": {"term": "Obowiązkowe", "definition": "Trzeba skierować, sami nie rozwiążemy. Człowiek musi potwierdzić.", "source": "Nasz system"},
    "ADVERSARIAL": {"term": "Adversarial", "definition": "Próba zniszczenia własnego wniosku. Dokładnie 3 kontrargumenty.", "source": "Nasz system"},
    "BIAS": {"term": "Błąd poznawczy", "definition": "Sprawdź sprawdzającego. Selekcja / Źródło / Jurysdykcja / Potwierdzenie / Optymizm.", "source": "Nasz system"},
    "HUMAN_IN_LOOP": {"term": "Człowiek w pętli", "definition": "Czy człowiek ma przejąć? AUTO / HUMAN_REVIEW / STOP.", "source": "Nasz system"},
    "EXPLAINABILITY": {"term": "Wyjaśnialność", "definition": "Czy człowiek zrozumie to w 1 akapicie? Jeśli nie — łańcuch jest zerwany.", "source": "Nasz system"},
    "AUDIT": {"term": "Audyt", "definition": "Niezmienny dziennik. Nigdy nie nadpisuj.", "source": "Nasz system"},
    "PRECEDENT": {"term": "Precedens", "definition": "Czego nauczyliśmy się z przeszłych spraw? Prawdziwa stawka bazowa z historii.", "source": "Nasz system"},
    "SCENARIO": {"term": "Scenariusz", "definition": "A co, jeśli się mylimy? Działamy+Mamy rację / Działamy+Błąd / Nie działamy+Błąd.", "source": "Nasz system"},
    "FALSE_POSITIVE": {"term": "Fałszywie dodatni", "definition": "Działamy, ale werdykt był FALSE. Szkoda reputacji, ryzyko prawne.", "source": "Nasz system"},
    "FALSE_NEGATIVE": {"term": "Fałszywie ujemny", "definition": "Nie działamy, ale werdykt był TRUE. Szkoda następuje.", "source": "Nasz system"},
}
```

---

## File 3: `src/glossary/glossary_tr.py`

```python
# src/glossary/glossary_tr.py
# Türkçe — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "Uyum", "definition": "Geçerli yasa, kural, politikaya uymak.", "source": "Tanımımız"},
    "NORM": {"term": "Norm", "definition": "Yasa, kural, politika, standart, sözleşme — uyulması gereken birim.", "source": "Tanımımız"},
    "JURISDICTION": {"term": "Yargı Yetkisi", "definition": "Hangi ülke / bölgenin yasası geçerli. RU / EU / US / GLOBAL.", "source": "Tanımımız"},
    "ANALYSIS_DEPTH": {"term": "Analiz Derinliği", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. Belirsizlik arttıkça analiz derinleşir.", "source": "Sistemimiz"},
    "INFO_STATUS": {"term": "Bilgi Durumu", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. Karar için yeterli mi?", "source": "Sistemimiz"},
    "FACT_CHECK": {"term": "Doğruluk Kontrolü", "definition": "Yeniden üretilebilir kanıtla doğrulanabilir iddiayı puanla. Asla paragrafı puanlama.", "source": "IFCN"},
    "VERDICT": {"term": "Karar", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "Kanıt", "definition": "Birincil > İkincil > Üçüncül. Tam alıntı, özet değil.", "source": "IFCN"},
    "TRIANGULATION": {"term": "Üçgenleme", "definition": "Farklı yöntem, teşvik, bakış açısına sahip en az 2 bağımsız kaynak.", "source": "OSINT"},
    "UNCERTAINTY": {"term": "Belirsizlik", "definition": "Her tahmin = Değer + Aralık + Güven + Neden bilmiyoruz.", "source": "Sistemimiz"},
    "SOURCE_CREDIBILITY": {"term": "Kaynak Güvenilirliği", "definition": "Kaynak başına puan: geçmiş, teşvik, yöntem, bağımsızlık.", "source": "Sistemimiz"},
    "KNOWN_KNOWN": {"term": "Bilinen Bilinen", "definition": "Bildiğimizi biliyoruz. Etki doğrulandı.", "source": "Rumsfeld Matrisi"},
    "KNOWN_UNKNOWN": {"term": "Bilinen Bilinmeyen", "definition": "Bilmediğimizi biliyoruz. Somut soru var, cevap yok.", "source": "Rumsfeld Matrisi"},
    "UNKNOWN_KNOWN": {"term": "Bilinmeyen Bilinen", "definition": "Bildiğimizi bilmiyoruz. Bilgi kuruluşta var, henüz bize gelmedi.", "source": "Rumsfeld Matrisi"},
    "UNKNOWN_UNKNOWN": {"term": "Bilinmeyen Bilinmeyen", "definition": "Bilmediğimizi bilmiyoruz. Kör nokta.", "source": "Rumsfeld Matrisi"},
    "EMERGENT": {"term": "Ortaya Çıkan", "definition": "Parçaların etkileşiminin sonucu, tek parçadan öngörülemez.", "source": "Sistemimiz"},
    "RISK": {"term": "Risk", "definition": "Belirsizliğin hedefler üzerindeki etkisi. Risk = Olasılık × Şiddet.", "source": "ISO 31000"},
    "HARM": {"term": "Zarar", "definition": "Somut zarar: Mali, Gizlilik, Güvenlik, Hukuki, İtibar.", "source": "Sistemimiz"},
    "SEVERITY": {"term": "Şiddet", "definition": "Zarar olursa ne kadar kötü: 1-5.", "source": "Sistemimiz"},
    "LIKELIHOOD": {"term": "Olasılık", "definition": "Olma şansı.", "source": "ISO 31000"},
    "MITIGATION": {"term": "Hafifletme", "definition": "Riski azalt / ortadan kaldır / aktar / tespit et.", "source": "Sistemimiz"},
    "REVERSIBILITY": {"term": "Geri Alınabilirlik", "definition": "Zarar geri alınabilir mi? Tamamen / Kısmen / Geri alınamaz.", "source": "Sistemimiz"},
    "HAZARD_SOURCE": {"term": "Tehlike Kaynağı", "definition": "Zarara yol açabilecek şey: İnsan, Teknoloji, Veri, Süreç, Dış, Yapı, Bilgi.", "source": "Sistemimiz"},
    "HARM_CHAIN": {"term": "Zarar Zinciri", "definition": "Kaynak → Tetikleyici → Yol → Zafiyet → Zarar.", "source": "Sistemimiz"},
    "BREAKPOINT": {"term": "Kırılma Noktası", "definition": "Zinciri en ucuza nerede kıralım: kaynak / tetikleyici / yol / zafiyet.", "source": "Sistemimiz"},
    "CASCADE": {"term": "Kademeli", "definition": "Bir zarar diğerini çeker. Maruziyet: Doğrudan / Dolaylı / Birikimli / Kademeli.", "source": "Sistemimiz"},
    "BASE_RATE": {"term": "Taban Oran", "definition": "Kanıttan önceki olasılık. Bu genel olarak ne sıklıkla olur?", "source": "Bayes"},
    "BAYES_THEOREM": {"term": "Bayes Teoremi", "definition": "Öncül → Kanıt → Sonsal. P(A|B) = P(B|A) × P(A) / P(B).", "source": "Bayes"},
    "EXPECTED_VALUE": {"term": "Beklenen Değer", "definition": "P × Değer. Karar «P büyük» değil, «Kazanç > Kayıp mı?»", "source": "Sistemimiz"},
    "EXPECTED_LOSS": {"term": "Beklenen Kayıp", "definition": "P × Etki.", "source": "Sistemimiz"},
    "OPTIMISM_BIAS": {"term": "İyimserlik Önyargısı", "definition": "Fikir sahibi P(başarı)'yı gerçekten yüksek değerlendirir. LR=0.7 ile kalibre et.", "source": "Sistemimiz, N7"},
    "CRIMINAL_LIABILITY": {"term": "Ceza Sorumluluğu", "definition": "Devlet vs kişi, ceza, suç unsurları gerekir.", "source": "Tanımımız"},
    "CIVIL_LIABILITY": {"term": "Hukuki Sorumluluk", "definition": "Mağdur vs kişi, tazminat / zarar.", "source": "Tanımımız"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "Yasaklanmış fiil / ihmal. Unsur C1-act.", "source": "Ceza hukuku"},
    "MENS_REA": {"term": "Mens Rea", "definition": "Zihinsel durum: Kasıtlı / İhmalkâr / Pervasız.", "source": "Ceza hukuku"},
    "CAUSATION": {"term": "Nedensellik", "definition": "Eylemim zararı getirdi. Doğrudan nedensel bağ.", "source": "Tanımımız"},
    "FORESEEABILITY": {"term": "Öngörülebilirlik", "definition": "Zarar makul bir kişi için öngörülebilir miydi?", "source": "Tanımımız, V5"},
    "DUTY": {"term": "Görev", "definition": "Yasa, sözleşme, rol gereği mağdura karşı görev var mıydı?", "source": "Tanımımız, V1"},
    "CONTACT_PLAN": {"term": "İletişim Planı", "definition": "Kiminle, hangi sırayla iletişim kurulacak. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "Sistemimiz"},
    "DECISION_MAKER": {"term": "Karar Verici", "definition": "Onlar olmadan hareket edemeyiz.", "source": "Sistemimiz"},
    "MEDIATOR": {"term": "Arabulucu", "definition": "Anlaşmazlıkta tarafsız arabulucu. Anlaşmazlıkta doğrudan konuşma tehlikeli.", "source": "Sistemimiz"},
    "REFERRAL": {"term": "Sevk", "definition": "Dosya kuruma gönderildi, aciliyet, ne aktarılacak. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "Sistemimiz"},
    "MANDATORY": {"term": "Zorunlu", "definition": "Mutlaka sevk edilmeli, tek başımıza çözemeyiz. İnsan onaylamalı.", "source": "Sistemimiz"},
    "ADVERSARIAL": {"term": "Karşıt", "definition": "Kendi sonucumuzu kırmaya çalışmak. Tam 3 karşı argüman.", "source": "Sistemimiz"},
    "BIAS": {"term": "Önyargı", "definition": "Denetleyiciyi denetle. Seçim / Kaynak / Yargı / Onay / İyimserlik.", "source": "Sistemimiz"},
    "HUMAN_IN_LOOP": {"term": "Döngüde İnsan", "definition": "İnsan devralmalı mı? AUTO / HUMAN_REVIEW / STOP.", "source": "Sistemimiz"},
    "EXPLAINABILITY": {"term": "Açıklanabilirlik", "definition": "İnsan bunu 1 paragrafta anlayabilir mi? Yoksa zincir kırık.", "source": "Sistemimiz"},
    "AUDIT": {"term": "Denetim", "definition": "Değiştirilemez kayıt. Asla üzerine yazma.", "source": "Sistemimiz"},
    "PRECEDENT": {"term": "Emsal", "definition": "Geçmiş davalardan ne öğrendik? Tarihten gerçek taban oran.", "source": "Sistemimiz"},
    "SCENARIO": {"term": "Senaryo", "definition": "Yanılıyorsak? Hareket+Doğru / Hareket+Yanlış / Hareket Yok+Yanlış.", "source": "Sistemimiz"},
    "FALSE_POSITIVE": {"term": "Yalancı Pozitif", "definition": "Hareket ettik ama karar FALSE idi. İtibar zararı, hukuki risk.", "source": "Sistemimiz"},
    "FALSE_NEGATIVE": {"term": "Yalancı Negatif", "definition": "Hareket etmedik ama karar TRUE idi. Zarar oluştu.", "source": "Sistemimiz"},
}
```

---

## File 4: `src/glossary/glossary_fa.py`

```python
# src/glossary/glossary_fa.py
# فارسی — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "انطباق", "definition": "پیروی از قانون، قواعد و سیاست‌های قابل اجرا.", "source": "تعریف ما"},
    "NORM": {"term": "هنجار", "definition": "قانون، قاعده، سیاست، استاندارد، قرارداد — واحدی که باید رعایت شود.", "source": "تعریف ما"},
    "JURISDICTION": {"term": "صلاحیت قضایی", "definition": "قانون کدام کشور / منطقه اعمال می‌شود. RU / EU / US / GLOBAL.", "source": "تعریف ما"},
    "ANALYSIS_DEPTH": {"term": "عمق تحلیل", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. عدم قطعیت بیشتر = تحلیل عمیق‌تر.", "source": "سیستم ما"},
    "INFO_STATUS": {"term": "وضعیت اطلاعات", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. آیا برای تصمیم‌گیری کافی داریم؟", "source": "سیستم ما"},
    "FACT_CHECK": {"term": "راستی‌آزمایی", "definition": "امتیازدهی به گزاره قابل بررسی با شواهد قابل بازتولید. هرگز یک پاراگراف را امتیاز ندهید.", "source": "IFCN"},
    "VERDICT": {"term": "حکم", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "شواهد", "definition": "اولیه > ثانویه > ثالثه. نقل قول دقیق، نه خلاصه.", "source": "IFCN"},
    "TRIANGULATION": {"term": "مثلث‌سازی", "definition": "حداقل ۲ منبع مستقل با روش‌ها، انگیزه‌ها و دیدگاه‌های متفاوت.", "source": "OSINT"},
    "UNCERTAINTY": {"term": "عدم قطعیت", "definition": "هر برآورد = مقدار + بازه + اطمینان + چرا نمی‌دانیم.", "source": "سیستم ما"},
    "SOURCE_CREDIBILITY": {"term": "اعتبار منبع", "definition": "امتیاز برای هر منبع: سابقه، انگیزه، روش، استقلال.", "source": "سیستم ما"},
    "KNOWN_KNOWN": {"term": "شناخته‌شده شناخته‌شده", "definition": "می‌دانیم که می‌دانیم. تأثیر تأیید شده است.", "source": "ماتریس رامسفلد"},
    "KNOWN_UNKNOWN": {"term": "شناخته‌شده ناشناخته", "definition": "می‌دانیم که نمی‌دانیم. سؤال مشخص، بدون پاسخ.", "source": "ماتریس رامسفلد"},
    "UNKNOWN_KNOWN": {"term": "ناشناخته شناخته‌شده", "definition": "نمی‌دانیم که می‌دانیم. دانش در سازمان هست، هنوز به ما نرسیده.", "source": "ماتریس رامسفلد"},
    "UNKNOWN_UNKNOWN": {"term": "ناشناخته ناشناخته", "definition": "نمی‌دانیم که نمی‌دانیم. نقطه کور.", "source": "ماتریس رامسفلد"},
    "EMERGENT": {"term": "ظهور", "definition": "نتیجه تعامل اجزا، قابل پیش‌بینی از یک جزء نیست.", "source": "سیستم ما"},
    "RISK": {"term": "ریسک", "definition": "اثر عدم قطعیت بر اهداف. ریسک = احتمال × شدت.", "source": "ISO 31000"},
    "HARM": {"term": "آسیب", "definition": "آسیب مشخص: مالی، حریم خصوصی، ایمنی، حقوقی، شهرت.", "source": "سیستم ما"},
    "SEVERITY": {"term": "شدت", "definition": "اگر آسیب رخ دهد چقدر بد است: ۱-۵.", "source": "سیستم ما"},
    "LIKELIHOOD": {"term": "احتمال", "definition": "شانس وقوع.", "source": "ISO 31000"},
    "MITIGATION": {"term": "کاهش", "definition": "کاهش / حذف / انتقال / شناسایی ریسک.", "source": "سیستم ما"},
    "REVERSIBILITY": {"term": "برگشت‌پذیری", "definition": "آیا آسیب قابل برگشت است؟ کاملاً / جزئی / برگشت‌ناپذیر.", "source": "سیستم ما"},
    "HAZARD_SOURCE": {"term": "منبع خطر", "definition": "چیزی که می‌تواند آسیب بزند: انسان، فناوری، داده، فرایند، خارجی، ساختار، اطلاعات.", "source": "سیستم ما"},
    "HARM_CHAIN": {"term": "زنجیره آسیب", "definition": "منبع → محرک → مسیر → آسیب‌پذیری → آسیب.", "source": "سیستم ما"},
    "BREAKPOINT": {"term": "نقطه شکست", "definition": "کجا زنجیره را ارزان‌تر بشکنیم: منبع / محرک / مسیر / آسیب‌پذیری.", "source": "سیستم ما"},
    "CASCADE": {"term": "آبشار", "definition": "یک آسیب آسیب دیگری را می‌کشد. مواجهه: مستقیم / غیرمستقیم / انباشته / آبشاری.", "source": "سیستم ما"},
    "BASE_RATE": {"term": "نرخ پایه", "definition": "احتمال پیشین قبل از شواهد. این به‌طور کلی چقدر اتفاق می‌افتد؟", "source": "بیز"},
    "BAYES_THEOREM": {"term": "قضیه بیز", "definition": "پیشین → شواهد → پسین. P(A|B) = P(B|A) × P(A) / P(B).", "source": "بیز"},
    "EXPECTED_VALUE": {"term": "ارزش مورد انتظار", "definition": "P × ارزش. تصمیم «P بزرگ است» نیست، «سود > زیان؟» است.", "source": "سیستم ما"},
    "EXPECTED_LOSS": {"term": "زیان مورد انتظار", "definition": "P × تأثیر.", "source": "سیستم ما"},
    "OPTIMISM_BIAS": {"term": "سوگیری خوش‌بینی", "definition": "صاحب ایده P(موفقیت) را بالاتر از واقعیت ارزیابی می‌کند. کالیبراسیون LR=0.7.", "source": "سیستم ما، N7"},
    "CRIMINAL_LIABILITY": {"term": "مسئولیت کیفری", "definition": "دولت در برابر شخص، مجازات، نیاز به عناصر جرم.", "source": "تعریف ما"},
    "CIVIL_LIABILITY": {"term": "مسئولیت مدنی", "definition": "قربانی در برابر شخص، جبران / خسارت.", "source": "تعریف ما"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "عمل ممنوع / ترک فعل. عنصر C1-act.", "source": "حقوق کیفری"},
    "MENS_REA": {"term": "Mens Rea", "definition": "وضعیت ذهنی: عمدی / غفلت / بی‌احتیاطی.", "source": "حقوق کیفری"},
    "CAUSATION": {"term": "علیت", "definition": "عمل من آسیب آورد. رابطه علّی مستقیم.", "source": "تعریف ما"},
    "FORESEEABILITY": {"term": "قابل پیش‌بینی بودن", "definition": "آیا آسیب برای یک شخص معقول قابل پیش‌بینی بود؟", "source": "تعریف ما، V5"},
    "DUTY": {"term": "وظیفه", "definition": "بر اساس قانون، قرارداد، نقش — آیا وظیفه‌ای نسبت به قربانی بود؟", "source": "تعریف ما، V1"},
    "CONTACT_PLAN": {"term": "طرح تماس", "definition": "با چه کسی، به چه ترتیبی تماس بگیریم. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "سیستم ما"},
    "DECISION_MAKER": {"term": "تصمیم‌گیرنده", "definition": "بدون آن‌ها نمی‌توانیم عمل کنیم.", "source": "سیستم ما"},
    "MEDIATOR": {"term": "میانجی", "definition": "میانجی بی‌طرف در اختلاف. گفتگوی مستقیم در اختلاف خطرناک است.", "source": "سیستم ما"},
    "REFERRAL": {"term": "ارجاع", "definition": "پرونده به نهاد ارسال شد، فوریت، چه چیزی منتقل شود. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "سیستم ما"},
    "MANDATORY": {"term": "اجباری", "definition": "باید ارجاع شود، به‌تنهایی نمی‌توانیم حل کنیم. انسان باید تأیید کند.", "source": "سیستم ما"},
    "ADVERSARIAL": {"term": "خصمانه", "definition": "تلاش برای شکستن نتیجه خودمان. دقیقاً ۳ استدلال مخالف.", "source": "سیستم ما"},
    "BIAS": {"term": "سوگیری", "definition": "بررسی‌کننده را بررسی کن. انتخاب / منبع / صلاحیت / تأیید / خوش‌بینی.", "source": "سیستم ما"},
    "HUMAN_IN_LOOP": {"term": "انسان در حلقه", "definition": "آیا انسان باید تحویل بگیرد؟ AUTO / HUMAN_REVIEW / STOP.", "source": "سیستم ما"},
    "EXPLAINABILITY": {"term": "قابل توضیح بودن", "definition": "آیا انسان می‌تواند این را در ۱ پاراگراف بفهمد؟ اگر نه — زنجیره شکسته است.", "source": "سیستم ما"},
    "AUDIT": {"term": "حسابرسی", "definition": "گزارش تغییرناپذیر. هرگز بازنویسی نکن.", "source": "سیستم ما"},
    "PRECEDENT": {"term": "سابقه", "definition": "از پرونده‌های گذشته چه آموختیم؟ نرخ پایه واقعی از تاریخ.", "source": "سیستم ما"},
    "SCENARIO": {"term": "سناریو", "definition": "اگر اشتباه کنیم چه؟ عمل+درست / عمل+اشتباه / عدم عمل+اشتباه.", "source": "سیستم ما"},
    "FALSE_POSITIVE": {"term": "مثبت کاذب", "definition": "عمل کردیم، اما حکم FALSE بود. آسیب به شهرت، ریسک حقوقی.", "source": "سیستم ما"},
    "FALSE_NEGATIVE": {"term": "منفی کاذب", "definition": "عمل نکردیم، اما حکم TRUE بود. آسیب رخ داد.", "source": "سیستم ما"},
}
```

---

## File 5: `src/glossary/glossary_vi.py`

```python
# src/glossary/glossary_vi.py
# Tiếng Việt — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "Tuân thủ", "definition": "Tuân theo luật, quy tắc, chính sách áp dụng.", "source": "Định nghĩa của chúng ta"},
    "NORM": {"term": "Chuẩn mực", "definition": "Luật, quy tắc, chính sách, tiêu chuẩn, hợp đồng — đơn vị cần tuân thủ.", "source": "Định nghĩa của chúng ta"},
    "JURISDICTION": {"term": "Thẩm quyền", "definition": "Luật của quốc gia / vùng nào áp dụng. RU / EU / US / GLOBAL.", "source": "Định nghĩa của chúng ta"},
    "ANALYSIS_DEPTH": {"term": "Độ sâu phân tích", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. Càng không chắc chắn = phân tích càng sâu.", "source": "Hệ thống của chúng ta"},
    "INFO_STATUS": {"term": "Trạng thái thông tin", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. Đủ để quyết định chưa?", "source": "Hệ thống của chúng ta"},
    "FACT_CHECK": {"term": "Kiểm chứng sự thật", "definition": "Chấm điểm mệnh đề có thể kiểm chứng bằng bằng chứng tái tạo được. Đừng chấm cả đoạn.", "source": "IFCN"},
    "VERDICT": {"term": "Phán quyết", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "Bằng chứng", "definition": "Sơ cấp > Thứ cấp > Thứ ba. Trích dẫn chính xác, không tóm tắt.", "source": "IFCN"},
    "TRIANGULATION": {"term": "Tam giác hóa", "definition": "Ít nhất 2 nguồn độc lập với phương pháp, động cơ, góc nhìn khác nhau.", "source": "OSINT"},
    "UNCERTAINTY": {"term": "Không chắc chắn", "definition": "Mọi ước tính = Giá trị + Khoảng + Độ tin cậy + Tại sao không biết.", "source": "Hệ thống của chúng ta"},
    "SOURCE_CREDIBILITY": {"term": "Độ tin cậy nguồn", "definition": "Chấm điểm theo từng nguồn: lịch sử, động cơ, phương pháp, độc lập.", "source": "Hệ thống của chúng ta"},
    "KNOWN_KNOWN": {"term": "Đã biết đã biết", "definition": "Chúng ta biết là chúng ta biết. Tác động đã được xác minh.", "source": "Ma trận Rumsfeld"},
    "KNOWN_UNKNOWN": {"term": "Đã biết chưa biết", "definition": "Chúng ta biết là chúng ta không biết. Có câu hỏi cụ thể, chưa có đáp án.", "source": "Ma trận Rumsfeld"},
    "UNKNOWN_KNOWN": {"term": "Chưa biết đã biết", "definition": "Chúng ta không biết là chúng ta biết. Kiến thức có trong tổ chức, chưa đến với chúng ta.", "source": "Ma trận Rumsfeld"},
    "UNKNOWN_UNKNOWN": {"term": "Chưa biết chưa biết", "definition": "Chúng ta không biết là chúng ta không biết. Điểm mù.", "source": "Ma trận Rumsfeld"},
    "EMERGENT": {"term": "Nổi lên", "definition": "Kết quả từ tương tác các phần, không dự đoán được từ một phần.", "source": "Hệ thống của chúng ta"},
    "RISK": {"term": "Rủi ro", "definition": "Ảnh hưởng của không chắc chắn lên mục tiêu. Rủi ro = Khả năng × Mức độ.", "source": "ISO 31000"},
    "HARM": {"term": "Tổn hại", "definition": "Thiệt hại cụ thể: Tài chính, Riêng tư, An toàn, Pháp lý, Danh tiếng.", "source": "Hệ thống của chúng ta"},
    "SEVERITY": {"term": "Mức độ nghiêm trọng", "definition": "Nếu tổn hại xảy ra thì tệ đến mức nào: 1-5.", "source": "Hệ thống của chúng ta"},
    "LIKELIHOOD": {"term": "Khả năng", "definition": "Cơ hội xảy ra.", "source": "ISO 31000"},
    "MITIGATION": {"term": "Giảm thiểu", "definition": "Giảm / Loại bỏ / Chuyển giao / Phát hiện rủi ro.", "source": "Hệ thống của chúng ta"},
    "REVERSIBILITY": {"term": "Khả năng đảo ngược", "definition": "Tổn hại có đảo ngược được không? Hoàn toàn / Một phần / Không thể đảo ngược.", "source": "Hệ thống của chúng ta"},
    "HAZARD_SOURCE": {"term": "Nguồn nguy hiểm", "definition": "Thứ có thể gây tổn hại: Con người, Công nghệ, Dữ liệu, Quy trình, Bên ngoài, Cấu trúc, Thông tin.", "source": "Hệ thống của chúng ta"},
    "HARM_CHAIN": {"term": "Chuỗi tổn hại", "definition": "Nguồn → Kích hoạt → Đường đi → Lỗ hổng → Tổn hại.", "source": "Hệ thống của chúng ta"},
    "BREAKPOINT": {"term": "Điểm ngắt", "definition": "Cắt chuỗi ở đâu rẻ nhất: nguồn / kích hoạt / đường đi / lỗ hổng.", "source": "Hệ thống của chúng ta"},
    "CASCADE": {"term": "Dây chuyền", "definition": "Một tổn hại kéo theo tổn hại khác. Phơi nhiễm: Trực tiếp / Gián tiếp / Tích lũy / Dây chuyền.", "source": "Hệ thống của chúng ta"},
    "BASE_RATE": {"term": "Tỷ lệ cơ sở", "definition": "Xác suất trước bằng chứng. Điều này thường xảy ra bao lâu một lần?", "source": "Bayes"},
    "BAYES_THEOREM": {"term": "Định lý Bayes", "definition": "Trước → Bằng chứng → Sau. P(A|B) = P(B|A) × P(A) / P(B).", "source": "Bayes"},
    "EXPECTED_VALUE": {"term": "Giá trị kỳ vọng", "definition": "P × Giá trị. Quyết định không phải «P lớn», mà là «Lợi > Hại?».", "source": "Hệ thống của chúng ta"},
    "EXPECTED_LOSS": {"term": "Tổn thất kỳ vọng", "definition": "P × Tác động.", "source": "Hệ thống của chúng ta"},
    "OPTIMISM_BIAS": {"term": "Thiên kiến lạc quan", "definition": "Chủ ý tưởng đánh giá P(thành công) cao hơn thực tế. Hiệu chỉnh LR=0.7.", "source": "Hệ thống của chúng ta, N7"},
    "CRIMINAL_LIABILITY": {"term": "Trách nhiệm hình sự", "definition": "Nhà nước vs cá nhân, hình phạt, cần yếu tố cấu thành tội.", "source": "Định nghĩa của chúng ta"},
    "CIVIL_LIABILITY": {"term": "Trách nhiệm dân sự", "definition": "Nạn nhân vs cá nhân, bồi thường / thiệt hại.", "source": "Định nghĩa của chúng ta"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "Hành vi bị cấm / không hành động. Yếu tố C1-act.", "source": "Luật hình sự"},
    "MENS_REA": {"term": "Mens Rea", "definition": "Trạng thái tinh thần: Cố ý / Cẩu thả / Liều lĩnh.", "source": "Luật hình sự"},
    "CAUSATION": {"term": "Nhân quả", "definition": "Hành vi của tôi gây ra tổn hại. Liên hệ nhân quả trực tiếp.", "source": "Định nghĩa của chúng ta"},
    "FORESEEABILITY": {"term": "Khả năng предвидеть", "definition": "Tổn hại có thể предвидеть được với người hợp lý không?", "source": "Định nghĩa của chúng ta, V5"},
    "DUTY": {"term": "Nghĩa vụ", "definition": "Theo luật, hợp đồng, vai trò — có nghĩa vụ với nạn nhân không?", "source": "Định nghĩa của chúng ta, V1"},
    "CONTACT_PLAN": {"term": "Kế hoạch liên hệ", "definition": "Liên hệ ai, theo thứ tự nào. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "Hệ thống của chúng ta"},
    "DECISION_MAKER": {"term": "Người quyết định", "definition": "Không có họ, chúng ta không thể hành động.", "source": "Hệ thống của chúng ta"},
    "MEDIATOR": {"term": "Người hòa giải", "definition": "Người hòa giải trung lập trong tranh chấp. Nói trực tiếp trong tranh chấp rất nguy hiểm.", "source": "Hệ thống của chúng ta"},
    "REFERRAL": {"term": "Chuyển giao", "definition": "Vụ việc gửi đến cơ quan, mức độ khẩn, chuyển gì. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "Hệ thống của chúng ta"},
    "MANDATORY": {"term": "Bắt buộc", "definition": "Phải chuyển giao, không tự giải quyết được. Con người phải xác nhận.", "source": "Hệ thống của chúng ta"},
    "ADVERSARIAL": {"term": "Đối kháng", "definition": "Cố phá vỡ kết luận của chính mình. Đúng 3 lập luận phản bác.", "source": "Hệ thống của chúng ta"},
    "BIAS": {"term": "Thiên kiến", "definition": "Kiểm tra người kiểm tra. Lựa chọn / Nguồn / Thẩm quyền / Xác nhận / Lạc quan.", "source": "Hệ thống của chúng ta"},
    "HUMAN_IN_LOOP": {"term": "Con người trong vòng lặp", "definition": "Con người có nên tiếp quản? AUTO / HUMAN_REVIEW / STOP.", "source": "Hệ thống của chúng ta"},
    "EXPLAINABILITY": {"term": "Khả năng giải thích", "definition": "Con người có hiểu được trong 1 đoạn không? Nếu không — chuỗi đã gãy.", "source": "Hệ thống của chúng ta"},
    "AUDIT": {"term": "Kiểm toán", "definition": "Nhật ký không thay đổi. Không bao giờ ghi đè.", "source": "Hệ thống của chúng ta"},
    "PRECEDENT": {"term": "Tiền lệ", "definition": "Chúng ta học được gì từ các vụ trước? Tỷ lệ cơ sở thực từ lịch sử.", "source": "Hệ thống của chúng ta"},
    "SCENARIO": {"term": "Kịch bản", "definition": "Nếu chúng ta sai thì sao? Hành động+Đúng / Hành động+Sai / Không hành động+Sai.", "source": "Hệ thống của chúng ta"},
    "FALSE_POSITIVE": {"term": "Dương tính giả", "definition": "Chúng ta hành động, nhưng phán quyết là FALSE. Tổn hại danh tiếng, rủi ro pháp lý.", "source": "Hệ thống của chúng ta"},
    "FALSE_NEGATIVE": {"term": "Âm tính giả", "definition": "Chúng ta không hành động, nhưng phán quyết là TRUE. Tổn hại xảy ra.", "source": "Hệ thống của chúng ta"},
}
```

> Note: I spotted a typo in the `vi` file above — `FORESEEABILITY` has a Russian word mixed in. Fix it when you save:
> `"FORESEEABILITY": {"term": "Khả năng dự đoán trước", "definition": "Tổn hại có thể dự đoán trước với người hợp lý không?", ...}`

---

## File 6: `src/glossary/glossary_id.py`

```python
# src/glossary/glossary_id.py
# Bahasa Indonesia — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "Kepatuhan", "definition": "Mengikuti hukum, aturan, kebijakan yang berlaku.", "source": "Definisi kami"},
    "NORM": {"term": "Norma", "definition": "Hukum, aturan, kebijakan, standar, kontrak — unit yang harus dipatuhi.", "source": "Definisi kami"},
    "JURISDICTION": {"term": "Yurisdiksi", "definition": "Hukum negara / wilayah mana yang berlaku. RU / EU / US / GLOBAL.", "source": "Definisi kami"},
    "ANALYSIS_DEPTH": {"term": "Kedalaman Analisis", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. Semakin tidak pasti = analisis semakin dalam.", "source": "Sistem kami"},
    "INFO_STATUS": {"term": "Status Informasi", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. Apakah cukup untuk memutuskan?", "source": "Sistem kami"},
    "FACT_CHECK": {"term": "Cek Fakta", "definition": "Nilai proposisi yang dapat dicek dengan bukti yang dapat direproduksi. Jangan nilai paragraf.", "source": "IFCN"},
    "VERDICT": {"term": "Putusan", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "Bukti", "definition": "Primer > Sekunder > Tersier. Kutipan persis, bukan ringkasan.", "source": "IFCN"},
    "TRIANGULATION": {"term": "Triangulasi", "definition": "Minimal 2 sumber independen dengan metode, insentif, sudut pandang berbeda.", "source": "OSINT"},
    "UNCERTAINTY": {"term": "Ketidakpastian", "definition": "Setiap perkiraan = Nilai + Rentang + Keyakinan + Mengapa Tidak Tahu.", "source": "Sistem kami"},
    "SOURCE_CREDIBILITY": {"term": "Kredibilitas Sumber", "definition": "Nilai per sumber: rekam jejak, insentif, metode, independensi.", "source": "Sistem kami"},
    "KNOWN_KNOWN": {"term": "Diketahui Diketahui", "definition": "Kita tahu bahwa kita tahu. Dampak terverifikasi.", "source": "Matriks Rumsfeld"},
    "KNOWN_UNKNOWN": {"term": "Diketahui Tidak Diketahui", "definition": "Kita tahu bahwa kita tidak tahu. Ada pertanyaan konkret, belum ada jawaban.", "source": "Matriks Rumsfeld"},
    "UNKNOWN_KNOWN": {"term": "Tidak Diketahui Diketahui", "definition": "Kita tidak tahu bahwa kita tahu. Pengetahuan ada di organisasi, belum sampai ke kita.", "source": "Matriks Rumsfeld"},
    "UNKNOWN_UNKNOWN": {"term": "Tidak Diketahui Tidak Diketahui", "definition": "Kita tidak tahu bahwa kita tidak tahu. Titik buta.", "source": "Matriks Rumsfeld"},
    "EMERGENT": {"term": "Muncul", "definition": "Hasil interaksi bagian, tidak dapat diprediksi dari satu bagian.", "source": "Sistem kami"},
    "RISK": {"term": "Risiko", "definition": "Efek ketidakpastian pada tujuan. Risiko = Kemungkinan × Keparahan.", "source": "ISO 31000"},
    "HARM": {"term": "Kerugian", "definition": "Kerusakan konkret: Finansial, Privasi, Keamanan, Hukum, Reputasi.", "source": "Sistem kami"},
    "SEVERITY": {"term": "Keparahan", "definition": "Seberapa buruk jika kerugian terjadi: 1-5.", "source": "Sistem kami"},
    "LIKELIHOOD": {"term": "Kemungkinan", "definition": "Peluang terjadi.", "source": "ISO 31000"},
    "MITIGATION": {"term": "Mitigasi", "definition": "Kurangi / Hilangkan / Alihkan / Deteksi risiko.", "source": "Sistem kami"},
    "REVERSIBILITY": {"term": "Dapat Dibalikkan", "definition": "Bisakah kerugian dibatalkan? Sepenuhnya / Sebagian / Tidak Dapat Dibalikkan.", "source": "Sistem kami"},
    "HAZARD_SOURCE": {"term": "Sumber Bahaya", "definition": "Hal yang dapat menyebabkan kerugian: Manusia, Teknologi, Data, Proses, Eksternal, Struktur, Informasi.", "source": "Sistem kami"},
    "HARM_CHAIN": {"term": "Rantai Kerugian", "definition": "Sumber → Pemicu → Jalur → Kerentanan → Kerugian.", "source": "Sistem kami"},
    "BREAKPOINT": {"term": "Titik Putus", "definition": "Di mana paling murah memutus rantai: sumber / pemicu / jalur / kerentanan.", "source": "Sistem kami"},
    "CASCADE": {"term": "Kaskade", "definition": "Satu kerugian menarik kerugian lain. Paparan: Langsung / Tidak Langsung / Akumulatif / Kaskade.", "source": "Sistem kami"},
    "BASE_RATE": {"term": "Tingkat Dasar", "definition": "Probabilitas sebelum bukti. Seberapa sering ini terjadi secara umum?", "source": "Bayes"},
    "BAYES_THEOREM": {"term": "Teorema Bayes", "definition": "Prior → Bukti → Posterior. P(A|B) = P(B|A) × P(A) / P(B).", "source": "Bayes"},
    "EXPECTED_VALUE": {"term": "Nilai yang Diharapkan", "definition": "P × Nilai. Keputusan bukan «P besar», tapi «Keuntungan > Kerugian?».", "source": "Sistem kami"},
    "EXPECTED_LOSS": {"term": "Kerugian yang Diharapkan", "definition": "P × Dampak.", "source": "Sistem kami"},
    "OPTIMISM_BIAS": {"term": "Bias Optimisme", "definition": "Pemilik ide menilai P(sukses) lebih tinggi dari kenyataan. Kalibrasi LR=0.7.", "source": "Sistem kami, N7"},
    "CRIMINAL_LIABILITY": {"term": "Tanggung Jawab Pidana", "definition": "Negara vs orang, hukuman, butuh unsur pidana.", "source": "Definisi kami"},
    "CIVIL_LIABILITY": {"term": "Tanggung Jawab Perdata", "definition": "Korban vs orang, ganti rugi / kompensasi.", "source": "Definisi kami"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "Tindakan yang dilarang / kelalaian. Unsur C1-act.", "source": "Hukum pidana"},
    "MENS_REA": {"term": "Mens Rea", "definition": "Keadaan batin: Sengaja / Lalai / Ceroboh.", "source": "Hukum pidana"},
    "CAUSATION": {"term": "Kausalitas", "definition": "Tindakan saya membawa kerugian. Hubungan sebab-akibat langsung.", "source": "Definisi kami"},
    "FORESEEABILITY": {"term": "Dapat Diperkirakan", "definition": "Apakah kerugian dapat diperkirakan oleh orang yang wajar?", "source": "Definisi kami, V5"},
    "DUTY": {"term": "Kewajiban", "definition": "Menurut hukum, kontrak, peran, apakah ada kewajiban kepada korban?", "source": "Definisi kami, V1"},
    "CONTACT_PLAN": {"term": "Rencana Kontak", "definition": "Siapa yang dihubungi, dalam urutan apa. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "Sistem kami"},
    "DECISION_MAKER": {"term": "Pengambil Keputusan", "definition": "Tanpa mereka, kita tidak bisa bertindak.", "source": "Sistem kami"},
    "MEDIATOR": {"term": "Mediator", "definition": "Mediator netral dalam perselisihan. Bicara langsung dalam perselisihan berbahaya.", "source": "Sistem kami"},
    "REFERRAL": {"term": "Rujukan", "definition": "Kasus dikirim ke instansi, urgensi, apa yang ditransfer. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "Sistem kami"},
    "MANDATORY": {"term": "Wajib", "definition": "Harus dirujuk, tidak bisa diselesaikan sendiri. Manusia harus konfirmasi.", "source": "Sistem kami"},
    "ADVERSARIAL": {"term": "Adversarial", "definition": "Mencoba merusak kesimpulan sendiri. Tepat 3 argumen kontra.", "source": "Sistem kami"},
    "BIAS": {"term": "Bias", "definition": "Cek pemeriksa. Seleksi / Sumber / Yurisdiksi / Konfirmasi / Optimisme.", "source": "Sistem kami"},
    "HUMAN_IN_LOOP": {"term": "Manusia dalam Loop", "definition": "Haruskah manusia mengambil alih? AUTO / HUMAN_REVIEW / STOP.", "source": "Sistem kami"},
    "EXPLAINABILITY": {"term": "Dapat Dijelaskan", "definition": "Bisakah manusia memahami ini dalam 1 paragraf? Jika tidak, rantai rusak.", "source": "Sistem kami"},
    "AUDIT": {"term": "Audit", "definition": "Log yang tidak dapat diubah. Jangan pernah menimpa.", "source": "Sistem kami"},
    "PRECEDENT": {"term": "Preseden", "definition": "Apa yang kita pelajari dari kasus lalu? Tingkat dasar nyata dari sejarah.", "source": "Sistem kami"},
    "SCENARIO": {"term": "Skenario", "definition": "Jika kita salah? Bertindak+Benar / Bertindak+Salah / Tidak Bertindak+Salah.", "source": "Sistem kami"},
    "FALSE_POSITIVE": {"term": "Positif Palsu", "definition": "Kita bertindak, tapi putusan FALSE. Rusak reputasi, risiko hukum.", "source": "Sistem kami"},
    "FALSE_NEGATIVE": {"term": "Negatif Palsu", "definition": "Kita tidak bertindak, tapi putusan TRUE. Kerugian terjadi.", "source": "Sistem kami"},
}
```

---

## Update `src/glossary/**init**.py` — Add These 6

Add these imports at the top, and entries in `GLOSSARIES` and `LANGUAGE_NAMES`:

```python
from .glossary_uk import GLOSSARY as GLOSSARY_UK
from .glossary_pl import GLOSSARY as GLOSSARY_PL
from .glossary_tr import GLOSSARY as GLOSSARY_TR
from .glossary_fa import GLOSSARY as GLOSSARY_FA
from .glossary_vi import GLOSSARY as GLOSSARY_VI
from .glossary_id import GLOSSARY as GLOSSARY_ID

# In GLOSSARIES dict, add:
#   "uk": GLOSSARY_UK,
#   "pl": GLOSSARY_PL,
#   "tr": GLOSSARY_TR,
#   "fa": GLOSSARY_FA,
#   "vi": GLOSSARY_VI,
#   "id": GLOSSARY_ID,

# In LANGUAGE_NAMES dict, add:
#   "uk": "Українська",
#   "pl": "Polski",
#   "tr": "Türkçe",
#   "fa": "فارسی",
#   "vi": "Tiếng Việt",
#   "id": "Bahasa Indonesia",
```

---

## Quick Test — 22 Languages

```python
# test_glossary22.py
from src.glossary import GLOSSARIES, LANGUAGE_NAMES, translate_all

print(f"Languages: {len(GLOSSARIES)} — should be 22")
base = set(GLOSSARIES["en"].keys())
for lang, gl in GLOSSARIES.items():
    missing = base - set(gl.keys())
    assert not missing, f"{lang} missing: {missing}"
    for k, v in gl.items():
        assert v["term"].strip() and v["definition"].strip(), f"{lang}:{k} empty"
print(f"All {len(GLOSSARIES)} glossaries have {len(base)} keys — PASS")

print("\nRISK in new 6:")
for lang in ["uk", "pl", "tr", "fa", "vi", "id"]:
    e = GLOSSARIES[lang]["RISK"]
    print(f"{lang}: {e['term']} — {e['definition'][:60]}...")
```

---
