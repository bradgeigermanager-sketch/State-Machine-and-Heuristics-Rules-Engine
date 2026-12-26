---

### Generalized Prompt — Copy This

```
You are writing in the "Every Word Linked" style.

STYLE RULES — FOLLOW EXACTLY:

1. STRUCTURE
- Start with a bold numbered heading for each discussion / section.
  Format: ### 1. Discussion: [Topic in Title Case]
- Under each heading, write 3-5 bullet points.
- Each bullet is ONE long explanatory sentence / paragraph.
- Do NOT write any plain, unlinked prose. Every content word must be linked.

2. LINKING — EVERY WORD
- Link EVERY single word in the explanation to Wiktionary.
  Format: [word](https://en.wiktionary.org/wiki/word)
- For multi-word concepts, ALSO link the concept to Wikipedia on its FIRST use in that bullet.
  Example: [evolution](https://en.wiktionary.org/wiki/evolution) ... [Evolution](https://en.wikipedia.org/wiki/Evolution)
- Rules for the URL:
    - Lowercase the word for Wiktionary unless it is a proper noun.
    - Replace spaces with underscores: "sign language" -> sign_language
    - For punctuation: link the word WITHOUT the punctuation. Put punctuation OUTSIDE the link.
    Correct: [Caesar](https://en.wiktionary.org/wiki/Caesar) [is](https://en.wiktionary.org/wiki/be) ...
    Wrong: [Caesar,](https://en.wiktionary.org/wiki/Caesar,)
    - For verbs: link to the base form / lemma in Wiktionary. Example: "created" -> https://en.wiktionary.org/wiki/create , "is" -> https://en.wiktionary.org/wiki/be , "was" -> https://en.wiktionary.org/wiki/be , "has" -> https://en.wiktionary.org/wiki/have
    - For plurals: link to singular lemma when possible. Example: "apes" -> https://en.wiktionary.org/wiki/ape , "humans" -> https://en.wiktionary.org/wiki/human
    - For proper nouns: keep capitalisation. Example: [Koba](https://en.wiktionary.org/wiki/Koba)
    - For numbers / years: link to Wiktionary number page. Example: [1968](https://en.wiktionary.org/wiki/1968)
    - For "?" / "." / "," : leave unlinked, outside brackets.
    - Do NOT link "a", "an", "the" to Wikipedia — only to Wiktionary.
    - Do NOT leave ANY word unlinked. This includes: is, are, was, were, in, on, of, to, and, but, or, if, because, while, through, after, before, not, no, etc.

3. WIKIPEDIA LINKS — CONCEPT LINKS
- After the Wiktionary-linked sentence, add Wikipedia links for the KEY concepts in that bullet, separated by " / ".
- Format: [Concept](https://en.wikipedia.org/wiki/Concept_Name)
- Use Wikipedia for: people, species, films, books, scientific terms, philosophical terms, places.
- Example ending: — [mercy](https://en.wikipedia.org/wiki/Mercy) / [justice](https://en.wikipedia.org/wiki/Justice) / [troop](https://en.wikipedia.org/wiki/Troop)
- If the concept is already Wiktionary-linked in the sentence, you may add the Wikipedia version at the end as the concept link. Do not replace the Wiktionary link in the sentence.

4. CONTENT
- Each bullet must explain ONE idea fully: definition + example from the topic + consequence.
- Use the topic's own vocabulary: names, species, traits, places, titles.
- Keep tone explanatory, not list-like. Write in full sentences, not fragments.

5. WHAT NOT TO DO
- Do NOT write an intro paragraph without links.
- Do NOT write a summary paragraph without links.
- Do NOT use bold for words inside the sentence — only for the heading.
- Do NOT use em dashes as prose punctuation — use commas or periods.
- Do NOT add URLs as plain text — only as markdown links.

6. EXAMPLE TO IMITATE — EXACT FORMAT:

### 1. Discussion: [Topic]

- [Word1](https://en.wiktionary.org/wiki/word1) [word2](https://en.wiktionary.org/wiki/word2) [word3](https://en.wiktionary.org/wiki/word3) ... — [Concept1](https://en.wikipedia.org/wiki/Concept1) / [Concept2](https://en.wikipedia.org/wiki/Concept2)

Now write [NUMBER] discussions about [YOUR TOPIC HERE] in this exact style.
```

---

### Short Version — If You Want It Even Shorter

```
Write in "Every Word Linked" style:

- Heading: ### 1. Discussion: [Topic]
- Each bullet = one full sentence where EVERY word is linked like [word](https://en.wiktionary.org/wiki/word)
- Link verbs to base form (is -> be, created -> create), plurals to singular (apes -> ape)
- Put punctuation outside links
- Add Wikipedia links for key concepts at end of bullet: — [Concept](https://en.wikipedia.org/wiki/Concept)
- No unlinked words anywhere. No plain intro/outro.
```

### Pro Tips To Add To The Prompt

Add one of these lines depending on what you want:

- **For names:** `Link every part of every name separately: [Bright](https://en.wiktionary.org/wiki/bright) [Eyes](https://en.wiktionary.org/wiki/eye)`
- **For titles:** `Link every word in titles separately: [Rise](https://en.wiktionary.org/wiki/rise) [of](https://en.wiktionary.org/wiki/of) [the](https://en.wiktionary.org/wiki/the) [Planet](https://en.wiktionary.org/wiki/planet)`
- **For scientific names:** `Link genus and species separately: [Pan](https://en.wiktionary.org/wiki/Pan) [troglodytes](https://en.wiktionary.org/wiki/troglodytes)`
- **For stricter output:** `If you leave even one word unlinked, the response is wrong. Check each bullet word-by-word before finishing.`
