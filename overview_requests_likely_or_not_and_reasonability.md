A request can be very likely and harmless, or very unlikely and catastrophic. You need different rules for each quadrant.

### The 2×2 that matters

|  | **Low impact if wrong** | **High impact if wrong** |
| --- | --- | --- |
| **Likely** | **A. Everyday** — allow, with voice match for personalization | **B. Likely + dangerous** — the real risk zone. Require step-up *every time*, even though it's annoying. |
| **Unlikely** | **C. Weird but harmless** — allow, but log it. Don't build security around it. | **D. Rare + catastrophic** — never by voice alone. Design so it *can't* happen by voice, even if someone tries. |

Most people design for A, worry about D, and get bitten by B — because B happens *all the time*.

---

### A. Likely + Low Impact — Everyday

These are what speakers are actually used for. Research on 259,164 real commands across Alexa and Google Home found the top three categories were music, hands-free search, and IoT control. See: [How people really use smart speakers](https://blog.mozilla.org/ux/2019/12/how-people-really-really-use-smart-speakers/). Other surveys put music at 70–86% of owners, weather at 64–72%. See: [Smart Speaker Usage Statistics (2026)](https://voxbooster.com/blog/smart-speaker-usage-statistics-2026/)

| Request type | Examples | Handling |
| --- | --- | --- |
| Media | "Play jazz," "Next," "Pause," "Play the news" | Allow for anyone, including guests. No identity needed. |
| Info | "What's the weather?", "How tall is Everest?", "What time is it?" | Allow for anyone. No personal data. |
| Timers / alarms / reminders (generic) | "Set a timer for 10 minutes," "Wake me at 7" | Allow. Be careful: a *shared* timer can be cancelled by anyone — that's annoying, not dangerous. |
| Lights / plugs / thermostat (non-security) | "Turn on kitchen light," "Set thermostat to 70" | Allow for household + guests. Low risk, high convenience. |
| Volume / routine (low-stakes) | "Turn it down," "Good morning routine" | Allow. |

**Rule:** Don't add friction here. If you make people confirm on their phone to play music, they'll disable the security for *everything* else too.

---

### B. Likely + High Impact — The Real Risk Zone

These happen *constantly* in real homes — and they're the ones that cause the famous incidents.

| Request type | Why it's likely | Real examples / failure mode | Handling |
| --- | --- | --- | --- |
| **Kids asking for things** | Kids talk to speakers like people, don't understand "ordering" vs. "asking" | 6-year-old in Dallas asked Alexa to "play dollhouse with me and get me a dollhouse" — it ordered a \$150 dollhouse + 4 pounds of cookies. See: [How Alexa accidentally ordered dollhouses](https://www.edn.com/how-amazons-alexa-accidentally-ordered-a-bunch-of-dollhouses-across-san-diego/) and [How to stop it](https://www.popsci.com/how-to-stop-amazon-alexa-buying-things-you-dont-want/) | Voice purchasing OFF, or purchase code + phone confirmation + read-back: "That will cost \$X, say your code to confirm." Never allow a child's profile to purchase. |
| **Guests asking for personal stuff** | Guests don't know the boundaries. They'll ask "What's on my calendar?" meaning *their* calendar, but the speaker hears *your* calendar. | Guest: "Read my messages" → speaker reads *owner's* messages, because it treats everyone as owner. | Guest mode by default. Personal data requires voice match + high confidence. Borderline → "I can't show that, please check your phone." |
| **TV / radio / podcast triggering it** | TV is on for hours, speakers are always listening. | Burger King ad said "OK Google, what is the Whopper burger?" — triggered Google Homes across the country. See: [Burger King TV spot](https://digiday.com/marketing/watch-burger-kings-using-tv-spots-trigger-google-home/). TV anchor said "Alexa, order me a dollhouse" on air — viewers' Echos tried to order dollhouses. See: [TV anchor incident](https://www.theregister.com/on-prem/2017/01/07/tv-anchor-says-live-on-air-alexa-order-me-a-dollhouse-guess-what-happens-next/1158951) | Never allow high-stakes actions from a single voice trigger. Require a second factor that a TV can't provide. Consider placement: don't put speaker next to TV. |
| **Misheard commands** | ASR is imperfect, especially with noise, accents, kids, atypical speech. | "Unlock" vs. "unplug," "Call Mom" vs. "Call Tom," "Order cookies" vs. "Play cookies" | For any irreversible action, read back *what* you heard + *what it will do* + *cost / consequence*, and require explicit confirmation. |
| **Household member asking for another member's stuff** | Siblings, partners, roommates share a device, and boundaries are fuzzy. | Partner: "Show my photos" → gets owner's photos. Teen: "Turn off the alarm" → disarms house. | Per-person profiles, per-person permissions. If system can't confidently distinguish two people, fall back to guest, not to owner. |
| **"Just turn it off" for security** | Someone wants to disable a camera, alarm, or lock because it's annoying / beeping / in the way. | "Turn off the camera," "Disable the alarm," "Unlock the back door so I can get in" — said by a guest, a kid, a burglar, or a TV ad. | **Never by voice alone.** Require phone confirmation + PIN / code. This is the single most important rule in the whole doc. |
| **Calls / messages** | "Call Mom," "Text Sarah" are common, and easy to misdirect. | Wrong contact, wrong message, message sent to a group instead of one person, or a guest sending a message *as you*. | Read back recipient + first line, require "yes, send" for first-time contacts. For guests, don't allow sending as owner at all. |

**Rule for B:** If it's likely *and* it can cost money, open a door, send a message, or change security — **step-up every time**. No exceptions for "but it's usually me." The annoyance is the point: it's the friction that stops the TV, the kid, and the guest.

---

### C. Unlikely + Low Impact — Weird but Harmless

| Request type | Examples | Handling |
| --- | --- | --- |
| Pets triggering it | Parrot mimicking "Alexa," dog barking that sounds like a wake word | Allow, log it. Don't build security around parrots — just don't let voice alone do anything sensitive. |
| Sleep-talking / mumbling | "Alexa, turn off..." in your sleep | Allow for low-stakes, require step-up for high-stakes. If it keeps happening, raise threshold or use push-to-talk at night. |
| Jokes / pranks | "Alexa, tell me a joke," "Alexa, order 100 pizzas" (as a joke, by a friend) | Allow jokes. For orders, read-back + code stops the prank from becoming a real order. |
| Accidental wake + nonsense | Speaker wakes, hears "my pants on" or "he clearly," transcribes gibberish | Allow it to do nothing. Log it. This is why accidental wakes shouldn't trigger *any* action without a clear intent. |
| Foreign language / code-switching | "Alexa, pon la música" / mixing languages | Allow if system supports it. If not, fail gracefully: "I didn't understand, can you repeat?" — not a guess. |

**Rule:** Don't over-engineer for these. The cost of getting them wrong is a laugh, not a loss.

---

### D. Unlikely + Catastrophic — Rare, But Design So It Can't Happen

| Request type | Why it's unlikely (but real) | Handling — must be *impossible* by voice alone, not just "unlikely" |
| --- | --- | --- |
| **Inaudible / laser command** | Needs attacker + equipment + line-of-sight. Rare in a home, demonstrated in research. | Hardware mute when away/asleep. Placement away from windows. Never allow locks / alarm / purchases by voice alone — then even a successful injection can't do anything catastrophic. |
| **Adversarial audio** | Needs attacker to craft audio that fools ASR but sounds benign to humans. | Same as above: voice alone can't authorize irreversible actions. Read-back + second factor breaks it. |
| **Cloned voice of owner** | Needs samples of your voice (social media, voicemail) + cloning tool. Increasingly easy, still needs intent. | Challenge-response (random phrase) + phone confirmation for high-stakes. Don't rely on voice match alone. |
| **Morphed voice (two people)** | Needs attacker to blend two voices to match both. Research-level, but getting easier. | Same as cloning: voice match = suggestive, not proof. Require second factor when score is borderline. |
| **Enrollment poisoning** | Needs access during setup, or gradual drift via template updating. | Enroll alone, quiet room. Log template updates, cap drift, re-enroll yearly. Require admin/phone to add a profile. |
| **Account takeover via voice** | "Change my password," "Delete my account," "Remove [person] from the household" — said by someone who shouldn't be able to. | **Never by voice.** Require app + password + 2FA. Voice should not be able to change who is admin. |
| **Emergency / safety-critical** | "Call 911," "Unlock the door, there's a fire," "Turn off the gas" — said by someone in panic, or by a child, or misheard. | This is the hardest one. Don't block emergency calls by voice. But *do* require a different path for unlocking / disabling safety systems: e.g. "I can call emergency services, but I can't unlock the door by voice — use the keypad." Design the *failure mode* in advance, don't improvise it in a crisis. |
| **Medical / health** | "What's my blood pressure?", "Order my medication," "Read my health records" | Treat as Tier 3: voice match + phone confirmation. Never allow ordering medication by voice alone. |

**Rule for D:** Don't try to make D *unlikely* — make it *impossible* by design. If the only thing stopping a laser command from unlocking your door is "well, nobody would do that," you haven't designed security, you've designed hope.

---

### The Sorted List — From Most to Least Likely, With Risk

| Likelihood | Request | Impact if wrong | Rule |
| --- | --- | --- | --- |
| **Very likely, daily** | Play music, weather, timer, lights | Low | Allow, anyone |
| **Very likely, daily** | "Turn off the alarm / camera" (by anyone) | High | **Step-up, always** |
| **Likely, weekly** | Kids / guests ordering, asking for personal data | High | Purchase code + guest mode + voice match |
| **Likely, weekly** | TV / podcast triggering a command | Medium–High | No high-stakes by single voice trigger |
| **Likely, weekly** | Misheard contact / message / order | Medium–High | Read-back + explicit confirmation |
| **Occasional** | Sleep-talking, pet, prank | Low | Allow, log |
| **Occasional** | Household member asking for another's data | High | Per-person profiles, borderline → guest |
| **Rare** | Cloned voice, replay, morph | High | Challenge-response + second factor |
| **Rare** | Inaudible / laser / adversarial audio | Catastrophic | Hardware mute + placement + never voice-alone for irreversible |
| **Very rare** | Enrollment poisoning, account takeover via voice | Catastrophic | Enroll cleanly, log updates, never allow admin changes by voice |

---

### A decision tree you can actually use

For *any* request that comes in, ask in order:

1. **Is it reversible and cheap?** → Allow
   - Music, lights, timer, weather: yes → allow
2. **Does it touch money, messages, personal data, or security?** → Step-up
   - Purchase, lock, alarm, camera, message, calendar: yes → require phone / PIN / challenge-response
3. **Is it irreversible or admin?** → Refuse by voice
   - Delete profile, change admin, factory reset, disable security: yes → "I can't do that by voice, use the app"
4. **Is the speaker confident it's you?**
   - High confidence + low stakes → allow
   - Borderline + any stakes → guest mode or step-up, never default to owner
   - Low confidence + high stakes → refuse, ask for phone
5. **Could this have come from TV, a guest, a kid, or a recording?**
   - If yes, and it's Tier 2+ → step-up. A TV can't provide a phone confirmation.
