## Search Query Constructor System

### Inputs

| Input | Options | Default |
| --- | --- | --- |
| `subject` | `individuals` / `charges` / `prosecutions` / `lawsuits` | `individuals` |
| `stage` | `arrested` / `charged` / `indicted` / `prosecuted` / `convicted` / `sentenced` / `acquitted` / `exonerated` / `sued` | `charged` |
| `target` | `planet Earth` / `Earth` / `planet Earth or any person associated with it` / `planet Earth or anyone on it` / `Earth or any human` / `Earth or anybody` / `Earth or any person` | `planet Earth` |
| `scope` | `list` / `everyone ever` / `which` / `quoted` | `which` |
| `quoted` | `yes` / `no` | `no` |

### Construction Rules

**1. If `scope = which`:**

```
which {stage_noun} have originated from any individual's actions regarding {target}
```

- `stage` → `stage_noun` mapping:
    - arrested → `arrests`
    - charged → `individuals have been charged` *(use person form)*
    - indicted → `indictments`
    - prosecuted → `prosecutions`
    - convicted → `convictions`
    - sentenced → `sentences`
    - acquitted → `acquittals`
    - exonerated → `exonerations`
    - sued → `civil lawsuits`

**2. If `scope = list`:**

```
list of all {people_or_charges}
```

- If `subject = individuals` → `list of all people {stage_past}`
- If `subject = charges` → `list of all criminal charges`
- If `subject = prosecutions` → `list of all criminal prosecutions`

**3. If `scope = everyone ever`:**

```
everyone ever {stage_past} / every {stage_noun} ever
```

- Example: `everyone ever arrested`, `everyone ever prosecuted for a crime`, `every criminal charge ever`

**4. If `quoted = yes`:**

```
"{stage_noun_phrase}" "{target_phrase}"
```

- Example: `"criminal charges" "planet Earth"`
- Example: `"any person associated with" "planet Earth" crime`

**5. If `subject = charges` and `scope = which`:**

```
which criminal charges have originated from actions regarding {target}
```

**6. If `subject = lawsuits`:**

```
which civil lawsuits have originated from actions regarding {target}
```

---

## Example Outputs From The Constructor

| subject | stage | target | scope | Generated Query |
| --- | --- | --- | --- | --- |
| individuals | charged | planet Earth | which | which individuals have been charged with crimes actions regarding planet Earth |
| individuals | convicted | planet Earth | which | which criminal convictions have originated from actions regarding planet Earth |
| individuals | acquitted | planet Earth | which | which criminal acquittals have originated from actions regarding planet Earth |
| individuals | prosecuted | planet Earth | which | which criminal prosecutions have originated from actions regarding planet Earth |
| charges | charged | planet Earth | which | which criminal charges have originated from actions regarding planet Earth |
| individuals | charged | planet Earth or any person associated with it | which | which individuals have been charged with crimes actions regarding planet Earth or any person associated with it |
| individuals | charged | planet Earth or anyone on it | which | individuals charged with crimes actions regarding planet Earth or anyone on it |
| individuals | charged | Earth or any human | which | individuals charged with crimes actions regarding Earth or any human |
| individuals | charged | Earth or anybody | which | individuals charged with crimes actions regarding Earth or anybody |
| charges | charged | Earth or any person | which | criminal charges actions regarding Earth or any person |

---

## CSV — Components + Full Query + What Search Heard

Copy everything between the ```csv fences into a file named `query_constructor.csv`:

```csv
subject,stage,target,scope,quoted,generated_query,what_search_heard,example_hit
individuals,arrested,planet Earth,list,no,list of all people arrested,Booking / police word,"Jan 6 Location of Arrest table; Ohio offenders arrested"
individuals,arrested,planet Earth,everyone ever,no,everyone ever arrested,Prevalence stats,"By age 23 roughly 30% of Americans have been arrested"
individuals,charged,planet Earth,which,no,which individuals have been charged with crimes actions regarding planet Earth,News / indictment word,"Climate Criminals list; Jan 6 defendants"
individuals,charged,planet Earth,list,no,list of all people charged with a crime,News lists,"DOJ Capitol Breach Cases"
individuals,charged,planet Earth,everyone ever,no,everyone ever charged with a crime,Philosophy,"We Are All Criminals essays"
individuals,indicted,planet Earth,which,no,which criminal indictments have originated from actions regarding planet Earth,Ecocide theory,"ICC ecocide proposal; Polly Higgins"
individuals,indicted,planet Earth,list,no,list of all people indicted,Grand-jury press releases,"Licking County grand jury indicts 21"
individuals,prosecuted,planet Earth,which,no,which criminal prosecutions have originated from actions regarding planet Earth,Institutional counts,"751 indictments 549 convictions since 1982 - DOJ Environmental Crimes Section"
individuals,prosecuted,planet Earth,list,no,list of all criminal prosecutions,DOJ databases,"DOJ Criminal Division Chronological List 2024"
individuals,prosecuted,planet Earth,everyone ever,no,everyone ever prosecuted for a crime,Unprosecuted crime,"Crimes are common but not prosecuted"
individuals,convicted,planet Earth,which,no,which criminal convictions have originated from actions regarding planet Earth,Environmental crime + curated lists,"Charles Donahoo - first Superfund felony"
individuals,convicted,planet Earth,list,no,list of all people convicted of a crime,Curated lists by type,"List of cybercriminals; List of politicians convicted"
individuals,convicted,planet Earth,everyone ever,no,everyone ever convicted of a crime,Prevalence stats,"8% of US adults have felony convictions"
individuals,sentenced,planet Earth,which,no,which criminal sentences have originated from actions regarding planet Earth,Sentencing law,"Vietnam ecocide 10-20 years / life / death; EU sanctions"
individuals,acquitted,planet Earth,which,no,which criminal acquittals have originated from actions regarding planet Earth,Climate-necessity acquittals,"Kingsnorth Six acquitted for defending Earth"
individuals,acquitted,planet Earth,list,no,list of all people acquitted of a crime,Famous verdicts + exonerations,"Lizzie Borden; OJ Simpson; 3696 exonerations by June 2025"
individuals,exonerated,planet Earth,which,no,which exonerations have originated from actions regarding planet Earth,Collapses into acquittals,"Kingsnorth Six; Extinction Rebellion cleared"
individuals,sued,planet Earth,list,no,everyone ever sued,Civil trivia,"Jonathan Lee Riches 4000+ lawsuits; $54M pants case"
charges,charged,planet Earth,which,no,which criminal charges have originated from actions regarding planet Earth,Taxonomy of charges,"Wikipedia Environmental crime: wildlife crime; illegal mining; pollution"
charges,charged,planet Earth,list,no,list of all criminal charges,A-to-Z lawyer lists,"FindLaw List of Criminal Charges A to Z"
charges,charged,planet Earth,everyone ever,no,every criminal charge ever,A-to-Z lists,"FindLaw; 12 Most Common Types of Criminal Charges"
lawsuits,sued,planet Earth,which,no,which civil lawsuits have originated from actions regarding planet Earth,Climate litigation database,"Connecticut v AEP; Kivalina v Exxon; Urgenda; Klimaseniorinnen; 600+ cases"
individuals,charged,planet Earth or any person associated with it,which,no,which individuals have been charged with crimes actions regarding planet Earth or any person associated with it,Climate Criminals only,"Climate Criminals list; Green Scare; Jan 6 disappears"
charges,charged,planet Earth or any person associated with it,which,no,which criminal charges have originated actions regarding planet Earth or any person associated with it,Environmental taxonomy only,"Planet Earth Rights Act 2020 - protect Planet Earth and its inhabitants"
individuals,prosecuted,planet Earth or any person associated with it,which,no,which criminal prosecutions have originated actions regarding planet Earth or any person associated with it,ICC gap,"No prosecutor has ever indicted anyone for an international environmental crime"
individuals,charged,planet Earth or anyone on it,which,no,individuals charged with crimes actions regarding planet Earth or anyone on it,Climate Criminals + ecocide victims,"Climate Criminals most wanted; natural persons whose ecosystems destroyed"
individuals,charged,Earth or any human,which,no,individuals charged with crimes actions regarding Earth or any human,Crimes against humanity + environment,"ICC prosecuting individuals for crimes against humanity via environment"
individuals,charged,Earth or anybody,which,no,individuals charged with crimes actions regarding Earth or anybody,Environmental endangerment statutes,"Oregon: places another person in imminent danger of death"
charges,charged,Earth or any person,which,no,criminal charges actions regarding Earth or any person,Environmental injury statutes,"Massachusetts: environmental violation causes serious bodily injury; PA ecoterrorism; EPA 156 defendants FY2025"
individuals,charged,planet Earth,quoted,yes,"""charged with crimes"" ""planet Earth""",Accidental collisions,"Marvel TVA; Satan arrested 2003; Hard Time on Planet Earth"
charges,charged,planet Earth,quoted,yes,"""criminal charges"" ""planet Earth""",Publication-name collision,"Planet Earth News Network - Hungarian / Kenyan / Cambodian charges"
individuals,prosecuted,planet Earth,quoted,yes,"""criminal prosecutions"" ""planet Earth""",Accidental collisions,"Podcast: no prosecutions of senior executives + contained to planet Earth"
individuals,charged,planet Earth or any person associated with it,quoted,yes,"""any person associated with"" ""planet Earth"" crime",Almost no results,"End Ecocide; postericide paper; fantasy story"
```

---

## How To Use It

1. Pick a `subject`
2. Pick a `stage`
3. Pick a `target`
4. Pick a `scope`
5. Run it through the rules above
6. Add a row to the CSV with: `generated_query`, `what_search_heard`, `example_hit`

That gives you a reproducible system — same inputs always produce the same query, and you can compare what each query *actually* returns vs. what it *logically* asks.
