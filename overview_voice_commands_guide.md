````markdown
---
title: "Voice in the Home — A Complete Guide"
subtitle: "How smart speakers hear, decide, fail, and how to use them safely"
version: "Consolidated — Glossary + Sorted Requests + Link Library"
---

# Voice in the Home: A Complete Guide

## The Core Principle

A smart speaker should **not** treat every voice as the owner.

Voice is good at *requesting*. It is bad at *proving*.

Use it for:

- **Requesting:** "Turn on the lights," "Play music," "Set a timer"

Don't let it alone authorize:

- **Unlocking, disarming, purchasing, reading messages, changing accounts, controlling cameras, or sending money**

### Tiered Access + Step-Up

| Tier | Examples | Voice alone? |
| --- | --- | --- |
| **1. Low stakes** | Lights, music, timers, weather, volume | Yes |
| **2. Personal** | Your calendar, your messages, your routines, your photos | Voice + voice match, with guest fallback |
| **3. Sensitive** | Purchases, door locks, alarm, cameras off, account changes, payments | Voice + phone confirmation / PIN / challenge-response |
| **4. Never by voice** | Factory reset, deleting profiles, changing who is admin, disabling security | No — require app / physical presence |

If a system can't do tiers, it isn't safe for a shared home — no matter how accurate its voice matching claims to be.

---

## Part 1: The Connected Chain — How Everything Fits Together

A glossary makes everything look like separate boxes. In real life it's one chain, and a failure in one link breaks all the others.

Think of a smart speaker not as a device, but as a **trust chain**:

> **Ear → Brain → Identity → Permission → Action → Record → Memory**

Every term in this doc lives somewhere on that chain. Every attack, privacy failure, or design flaw is a break in one link that cascades into the next.

### The Chain, in Order

```text
Sound in room
  ↓  [VAD, wake word, far-field, beamforming, AEC]
Audio cleaned
  ↓  [ASR → NLU: intent + slots]
Meaning extracted
  ↓  [Speaker embedding: MFCCs → ECAPA-TDNN → cosine / PLDA]
Who is speaking?
  ↓  [Threshold / operating point → FAR / FRR trade-off]
Decision: allow / step-up / deny / guest
  ↓  [Dialogue manager]
Action executed
  ↓  [Audit log]
Record kept
  ↓  [Retention, minimization, purpose limitation, DP, consent]
Memory kept / deleted / reused
````

### A Single Evening, Traced Through Every Idea

**6:47pm. You're cooking. Your partner is in the living room with the TV on. Your 7-year-old is doing homework at the table. A guest is visiting.**

#### 1. Ear — The Speaker Doesn't Know What "Listening" Means

The mic is **always-listening** in the wake-word sense: **VAD** decides frame-by-frame if there's speech, **KWS** waits for "Hey Google," the **far-field mic** picks up the kitchen *and* the TV, **beamforming** tries to steer toward you, **AEC** subtracts its own music.

Already, three ideas collide:

- **Push-to-talk vs. always-listening:** You're relying on *trust in software* that it discards everything except the wake word.
- **Accessibility:** Your partner has a cold, your kid has a high voice, the guest has an accent. The same **ASR** that gets ∼4% **WER** on typical speech gets ∼31% on atypical speech.
- **False wakes:** The TV says something that sounds like the wake word. The speaker wakes, records 2 seconds, decides it was a false wake. What happens to that clip? That's **retention** + **purpose limitation** + **consent** — and the guest never consented to anything.

> **Connection:** *Privacy isn't a setting at the end. It's decided in the first 200 milliseconds, by whether the mic is on, what it keeps, and who was told.*

#### 2. Brain — It Heard Words, But Did It Understand Them?

You say: "Turn off the camera in the backyard."

**ASR** transcribes it. **NLU** extracts:

- Intent = `TurnOffDevice`
- Slot = `device=camera, location=backyard`

But:

- What if ASR misheard "camera" as "alarm"? That's a **WER** error becoming a security error.
- What if you meant "turn off the camera *light*," not the camera? That's an **intent** error.
- What if a TV ad just said "turn off the camera"? That's a **replay / TV trigger**.

> **Connection:** *ASR accuracy, NLU, and security are not separate topics. A transcription error is a security error if the action is irreversible.*

This is why the dialogue manager should **read back** for anything sensitive: "You want me to turn off the backyard camera — is that right?"

#### 3. Identity — Who Is Speaking, and How Sure Are We?

The system builds a **speaker embedding**: your **prosody**, **formants**, **MFCCs** → **ECAPA-TDNN** → 192 numbers → **cosine similarity** or **PLDA** score against your enrolled **voiceprint**.

Here, *every* measurement idea converges:

- **Cosine / PLDA:** PLDA downweights the fact you have a cold (within-speaker variation) and upweights your anatomy (between-speaker variation). Cosine doesn't.
- **Threshold / operating point:** Low threshold = kid passes as you. High threshold = you get rejected with a cold. No threshold makes both errors zero.
- **FAR / FRR / EER:** Vendor quoted **EER** (FAR = FRR). But for turning off a camera, a false accept is *much* worse than a false reject. Operating at EER is the wrong target.
- **Text-dependent vs. text-independent:** This was text-independent — any speech. That's the weakest form.
- **Template drift / updating:** Your voiceprint was enrolled 2 years ago. System has been **updating** it from "high-confidence" matches. What if one was actually your partner, or a **morphed** voice, or a **poisoned** enrollment? Then the template has drifted *toward* someone else, slowly, with no single moment where it broke.
- **Voice morphing / biometric collision:** Your partner and you sound similar. A morphed voice could sit in the middle of your two embeddings and match *either* of you.

> **Connection:** *Identity is not a yes/no. It's a score, compared to a threshold someone else chose, on a template that may have drifted, using a model trained on people who don't sound like you.*

#### 4. Permission — The Moment Where Tiers Should Save You

In our story, the speaker is set to "treat everyone as me." So:

- Your kid can turn off the camera.
- Your guest can read your messages — because the speaker thinks the guest *is* you.
- The TV can order a dollhouse — because it heard wake word + intent, and there was no step-up.
- A **cloned voice** could pass, because threshold is low and there's no **challenge-response**.
- An **inaudible / laser / adversarial** command could do the same, because "I heard a command" = "a trusted person gave a command."

> **Connection:** *Attacks don't need to beat the whole chain. They only need to beat the weakest link — and if permission is "voice alone = owner," then beating ASR is enough.*

**Challenge-response** + **liveness** + **second factor** matter *together*:

- Challenge-response beats replay (attacker doesn't have you saying *this* random phrase)
- Liveness beats loudspeaker replay (live mic, not a speaker?)
- Second factor beats cloning, morphing, inaudible commands (TV can't provide phone confirmation)

None alone is enough.

#### 5. Action — What Happens, and What Can't Be Undone

You say "turn off the camera." The speaker does it.

Now **revocability** enters:

- Turning camera back on is easy. "Unlock the door," "order $200," "send a message as you," "delete your voice history" — some actions can't be undone.
- If voiceprint was leaked, cloned, or morphed, you can't change your voice. No password reset. **Cancelable biometrics** would help, but most consumer speakers don't do it.

> **Connection:** *The cost of a false accept is not the same as the cost of a false reject. A false reject is friction. A false accept can be irreversible.*

#### 6. Record — What the System Remembers

Every action creates:

- Transcript
- Audio clip (you cooking, kid in background, TV on)
- Embedding
- Decision: "Matched owner, confidence 0.71, allowed"
- Action: "Camera off"

Now **minimization**, **retention**, **purpose limitation**, **differential privacy**, **audit log** collide:

- **Minimization:** Did it need raw audio? No — it needed intent + slots. Delete audio immediately.
- **Retention:** How long is transcript kept? Audio shortest, transcripts a bit longer, event logs longest.
- **Purpose limitation:** Audio collected to "turn off camera" shouldn't be reused to train a general model without separate consent.
- **Differential privacy:** If vendor *does* use data to improve models, DP is how they should do it — calibrated noise, quantified by ε. But DP protects *aggregate learning*, not a single stored voiceprint.
- **Audit log:** Can you answer: when, device, transcript, confidence, profile, intent, step-up, action? If not, you can't tell sleep-talking from guest from TV from attacker.

> **Connection:** *Privacy and security are the same problem here. The less you store, the less there is to leak, clone, subpoena, or poison.*

#### 7. Memory — Consent, Dark Patterns, and Who Was Never Asked

- **Consent:** Did you *meaningfully* consent to enrollment? Or say "yes" in 8 seconds while setting up, with no copy, no way to review? That's the **8-second problem**.
- **Dark patterns:** Was voice matching on by default? Was deleting 4 menus deep, while enrolling took 15 seconds? If withdrawing is harder than giving, it's not consent — it's capture.
- **Enrolling others:** Did you enroll kid / partner / guest without telling them? That's **BIPA** territory in Illinois, and ethically risky everywhere.
- **Accessibility:** Whole chain tuned for typical speakers. Kid, cold, accent, dysarthria → more false rejects. If system updates templates only from high-confidence matches, they never get adapted. System systematically fails people who need hands-free control *most*.

> **Connection:** *Consent, accessibility, and security are not separate chapters. A system that is hard to opt out of, that fails atypical speakers, and that treats everyone as owner is not "inconvenient" — it's insecure, because users will disable the security to make it usable.*

### The Three Feedback Loops That Make It Worse

#### Loop 1: Convenience → Weaker Security → More Incidents → Less Trust → Disable Security

1. You make voice the *only* way to do something, because it's convenient.
2. To make it work, you lower threshold (fewer false rejects).
3. Lower threshold → more false accepts (kids, guests, TV, clones).
4. Incidents → lose trust → disable voice matching entirely.
5. Now you have *no* identity check at all — worse than before.

**Break it:** Keep thresholds *high* for sensitive actions, *low* for music/lights. Don't use one threshold for everything.

#### Loop 2: Template Drift → More False Rejects → More Updates → More Poisoning → More Drift

1. Voice drifts (aging, cold, new room).
2. System rejects you more.
3. System updates template from "successful" matches.
4. One match was actually someone else / morph / poisoned sample.
5. Template drifts toward attacker → more false accepts → more updates.

**Break it:** Only update from *high-confidence* + *explicitly verified* sessions (e.g. after phone confirmation). Cap total drift. Log every update. Let user see / revert. Re-enroll cleanly yearly.

#### Loop 3: More Data → More Value → More Retention → More Leak Surface → More Cloning

1. System stores audio + transcripts + embeddings "just in case."
2. More data = more useful for training, debugging, personalization.
3. Retention gets longer, purpose gets broader.
4. Leak / subpoena / cloning risk grows.
5. Once leaked, voice can't be revoked. Clones can be reused forever.

**Break it:** Minimization + retention limits + purpose limitation. Delete audio immediately. Delete transcripts on schedule. Don't store embeddings you don't need. If you don't have it, it can't leak.

### Connected Principles — One List, in Order

1. **Ear:** Mic on = trust. Use hardware mute, placement, push-to-talk for sensitive rooms.
2. **Brain:** ASR ≠ understanding ≠ permission. Read back sensitive actions.
3. **Identity:** A score is not proof. Different thresholds for different actions. Borderline → guest or step-up, never default to owner.
4. **Permission:** Tiers + step-up. Voice for requesting, voice + something else for authorizing. Never voice alone for irreversible / admin actions.
5. **Action:** Design failure mode in advance. What if it's a kid, guest, TV, clone, or laser? If answer is "it would just work," you haven't designed security.
6. **Record:** Log enough to investigate: when, device, transcript, confidence, profile, intent, step-up, action.
7. **Memory:** Minimize, limit purpose, set retention, delete on schedule. Safest data is data you never stored.
8. **Consent:** Specific, timely, reversible, separate from conversation. Deleting should be as easy as enrolling.
9. **Accessibility:** If it fails atypical speakers, it fails security — users will disable it. Multimodal fallback, forgiving recognition, generous timing.
10. **Revocability:** You can't change your voice. Never make voice the *only* thing standing between attacker and something you can't undo.

---

## Part 2: The Pipeline — How a Command Becomes an Action

| Stage | What happens | What can go wrong |
| --- | --- | --- |
| **1. [Voice activity detection (VAD)](https://exabase.io/glossary/voice-activity-detection)** | Decides frame-by-frame (10–30 ms) whether audio contains human speech vs. silence / music / noise | Misclassifies TV, music, cough as speech |
| **2. [Wake word / keyword spotting (KWS)](https://webiano.digital/knowledge-base/artificial-intelligence/edge-ai/keyword-spotting/)** | Listens for small predefined trigger — "Alexa," "Hey Google," "Hey Siri" | False wakes from similar words, TV ads, other people |
| **3. [Far-field microphone](https://webiano.digital/knowledge-base/smart-home/voice-assistants/far-field-microphone/)** | Picks up speech from meters away, despite echo and noise | Picks up speech from *another room*, neighbour, visitor |
| **4. [Beamforming](https://aiunderstanding.org/am/learn/beamforming-and-microphone-arrays)** | Combines mic array to "steer" toward one direction, suppress others | Steers toward TV, or loudest person, not owner |
| **5. [Acoustic echo cancellation (AEC)](https://buildwithaitoday.com/wiki/echo-cancellation)** | Subtracts device's own playback from what mic hears | Fails in echoey rooms, or when volume is high |
| **6. [Automatic speech recognition (ASR)](https://capacity.com/glossary/automatic-speech-recognition/)** | Converts audio to text. Answers "what was said?" — not what it means, or who said it | Mishears, especially with accents, noise, kids, atypical speech |
| **7. [Natural language understanding (NLU)](https://capacity.com/glossary/automatic-speech-recognition/)** | Extracts meaning: [intent](https://arxiv.org/html/2309.14485) + [slots](https://inferensys.com/glossary/retrieval-augmented-generation-architectures/query-understanding-engines/slot-filling) | Correct transcript, wrong intent: "unlock" vs. "unplug" |
| **8. [Dialogue manager](https://www.sematicai.com/blogs/how-modern-voice-agents-actually-understand-what-you-say-1787133556597)** | Tracks conversation state, decides next action: answer, clarify, call tool, confirm, escalate | Forgets context, or executes without confirming high-risk action |
| **9. [Text-to-speech (TTS)](https://www.cognigy.com/ai-voice-agents/how-voice-ai-agents-work)** | Converts reply back into spoken audio | Sounds human — which is why cloned voices are convincing |

**Insert checks *between* stages:**

- After NLU: "Is this intent sensitive?"
- After slot filling: "Is this slot value dangerous — e.g. `door=front`, `action=unlock`?"
- In dialogue manager: "Score is borderline → ask for phone confirmation, don't guess."

---

## Part 3: Glossary

### 3A. What's Inside a Voice

| Term | What it means |
| --- | --- |
| [Prosody](https://www.superteams.ai/glossary/prosody/) | How something is said, not the words: pitch contour, rhythm, stress, loudness, pauses. |
| [Fundamental frequency (F0) / pitch](https://app.readytensor.ai/publications/speech-ai-day-5-pitch-formants-and-prosody-zSJQkEPIVsef) | Rate of vocal-fold vibration, perceived as pitch. Basic identity cue — easiest to imitate. |
| [Formants](https://app.readytensor.ai/publications/speech-ai-day-5-pitch-formants-and-prosody-zSJQkEPIVsef) | Resonant frequencies boosted by vocal tract — throat, mouth, nose. F1/F2/F3 depend on physical anatomy. |
| [MFCCs — Mel-frequency cepstral coefficients](https://dev.to/taniaalwan/mfcc-explained-how-machines-describe-the-timbre-of-a-voice-with-a-python-example-djf) | Classic compact summary: 13–20 numbers per short frame describing shape of spectrum, warped to match human hearing. Captures timbre. |
| [Speaker diarization](https://www.audiomoo.com/en/glossary/speaker-diarization/) | Splitting recording by speaker: "who spoke when?" Labels segments as Speaker 1, Speaker 2, etc., without necessarily knowing real names. |

An attacker who only copies pitch will fail a good system. An attacker who copies formants + prosody + MFCC patterns — which is what modern cloning does — has a much better chance.

### 3B. Identity — From Audio to Embedding to Decision

| Term | What it means |
| --- | --- |
| [Voiceprint](https://webiano.digital/knowledge-base/privacy/ai-privacy/voiceprint/) | Mathematical template of vocal characteristics, built from speech. Not a recording — a compact numeric model used for comparison. |
| [Voice biometrics](https://www.nice.com/glossary/voice-biometrics) | Using measurable properties of voice — pitch, cadence, resonance, accent, patterns — as biometric identifier. |
| [Enrollment](https://learn.microsoft.com/en-us/contact-center-intelligence/administer/voice-biometrics-basics) | Setup step where person speaks sample phrases so system can build their voiceprint. Without enrollment, nothing to match against. |
| [Speaker embedding](https://aiunderstanding.org/learn/x-vector-speaker-embeddings) | Variable-length speech compressed into fixed-length vector of a few hundred numbers, supposed to capture *who* while discarding *what*. |
| [i-vector](https://aiunderstanding.org/learn/ecapa-tdnn-speaker-recognition) | Older generative approach: one low-dimensional vector per speaker in "total variability" space. |
| [x-vector](https://aiunderstanding.org/learn/ecapa-tdnn-speaker-recognition) | 2018 neural successor: time-delay network + statistics pooling, trained to classify thousands of speakers. |
| [ECAPA-TDNN](https://aiunderstanding.org/learn/ecapa-tdnn-speaker-recognition) | Current state-of-the-art family: converts speech of any length into 192-number embedding. Channel attention focuses on most speaker-informative parts; attentive pooling weights most informative frames. |
| [Cosine similarity](https://inferensys.com/glossary/synthetic-data-generation/synthetic-speech-and-audio/speaker-embedding) | How alike two embeddings are, as cosine of angle between vectors: `1` = identical direction, `0` = unrelated, `-1` = opposite. For normalized embeddings, just dot product. |
| [PLDA — Probabilistic Linear Discriminant Analysis](https://lacuna.tiptreesystems.com/direction/probabilistic-linear-discriminant-analysis-for-speaker-embeddings/txn_1faa6eff6feb41cca19ef5cda0ce9f1d) | Scoring backend that models embedding as `w = m + Φy + Γz + ε`, where `Φy` is between-speaker variability, `Γz` is within-speaker / session variability, `ε` is residual noise. Asks: "How much more likely same speaker than different speaker?" Outputs log-likelihood ratio. See also: [Discriminative PLDA for x-vectors](https://www.ll.mit.edu/sites/default/files/publication/doc/discriminative-PLDA-speaker-verification-borgstrom-121037.pdf) |

**Cosine treats every dimension equally. PLDA doesn't.** It learns to downweight dimensions that vary a lot within one person and upweight dimensions that vary a lot between people.

#### Text-Dependent vs. Text-Independent

| Type | What it means | When to use it |
| --- | --- | --- |
| [Text-dependent](https://www.microsoft.com/research/project/speaker-verification-text-dependent-vs-text-independent/) | Must say specific enrolled passphrase, e.g. "My voice is my password." System knows what words to expect, so it can check *what* + *how*. Works with shorter utterances, better for security. | Sensitive actions |
| [Text-independent](https://www.voicevantage.com/blog/text-dependent-vs-text-independent-voice-biometrics) | Verify from *any* speech — natural conversation, any command. More convenient, needs longer speech, assumes cooperation. | Everyday personalization |

Smart speakers are almost entirely text-independent. That's convenient, and it's the weakest form of voice verification.

### 3C. How We Measure It — And How Vendors Tune It

| Term | What it means |
| --- | --- |
| [False accept rate (FAR)](https://learn.microsoft.com/en-us/contact-center-intelligence/administer/voice-biometrics-basics) | How often impostors are wrongly accepted. |
| [False reject rate (FRR)](https://learn.microsoft.com/en-us/contact-center-intelligence/administer/voice-biometrics-basics) | How often genuine user is wrongly rejected. |
| [Threshold / operating point](https://www.margensoftware.com/publications/what-is-an-operating-point) | Cutoff that turns similarity score into yes/no. A *choice by deployer*, not property of model. See: [FAR/FRR/EER simulator](https://inventivehq.com/tools/security/biometric-performance-simulator) |
| [Equal error rate (EER)](https://www.voicevantage.com/blog/what-is-equal-error-rate-eer-voice-biometrics) | Point where FAR = FRR. Useful as benchmark, wrong as deployment target — treats false accept and false reject as equally bad. They aren't. |
| [ROC curve](http://www.scholarpedia.Org/w/index.php?title=Speaker_recognition&diff=prev&oldid=14363) | Plots true positive rate (1 − FRR) vs. FAR as threshold sweeps. Perfect system hugs top-left. |
| [DET curve](http://dihana.cps.unizar.es/proceedings/IS/1997/pdf/th1c/a0086.pdf) | Same info as ROC, but miss rate vs. false alarm rate on probit axes. Preferred in speaker recognition because it spreads out low-error region where real systems live. |
| [Word error rate (WER)](https://cloud.google.com/speech-to-text/docs/speech-accuracy) | ASR accuracy: (substitutions + deletions + insertions) / words in reference. Measures transcription, not understanding. |
| [Confidence score](https://cloud.google.com/speech-to-text/docs/speech-accuracy) | System's own estimate of correctness. Confidence and WER don't necessarily correlate — system can be confidently wrong. Never treat high confidence as proof of identity. |

**The Tuning Trap:**

| If you... | FAR | FRR | Feels like |
| --- | --- | --- | --- |
| Lower threshold | ↑ worse | ↓ better | Convenient, guests / clones get in |
| Raise threshold | ↓ better | ↑ worse | Secure, you get rejected with a cold |
| Operate at EER | = FRR | = FAR | Fair on paper, wrong for security |

**Use different thresholds for different actions.** Low for music/lights, high for locks/purchases, borderline → step-up, never guess.

**Never accept a single EER number.** Ask for full DET curve, and FAR/FRR at *at least* two operating points: one low-stakes, one high-stakes.

### 3D. Attacks — How Voice Systems Are Fooled

#### Presentation Attacks / Spoofing

| Term | What it means |
| --- | --- |
| [Presentation attack / voice spoofing](https://www.voicevantage.com/blog/what-is-voice-spoofing) | Presenting fake audio — recording, synthesized speech, cloned voice, mimicry — to impersonate legitimate user. |
| [Replay attack](https://www.voicevantage.com/blog/what-is-voice-spoofing) | Recording target's voice (call, voicemail, social video) and playing it back. Most accessible attack — a phone is enough. |
| [Voice cloning](https://www.ultralytics.com/glossary/voice-cloning) | AI model of specific person's voice from samples, then generating new speech in that voice — saying things they never said. See also: [What is voice cloning?](https://www.usefini.com/glossary/what-is-voice-cloning) |
| [Impersonation / mimicry](https://www.voicevantage.com/blog/what-is-voice-spoofing) | Human intentionally imitating target. Less effective against machines than against humans, but still risk for similar voices / family members. |

#### Attacks That Don't Need a Human Voice at All

| Term | What it means |
| --- | --- |
| [Adversarial audio / adversarial examples](https://nicholas.carlini.com/code/audio_adversarial_examples) | Audio crafted to fool ASR while sounding benign to human. Researchers showed you can take any waveform, add tiny perturbation — over 99.9% similar — and make it transcribe as *any phrase attacker chooses*. See: [Targeted Attacks on Speech-to-Text](http://arxiv.org/pdf/1801.01944v1) |
| [DolphinAttack — ultrasound](https://techcrunch.com/2017/09/06/hackers-send-silent-commands-to-speech-recognition-systems-with-ultrasound/) | Commands modulated onto ultrasonic carrier above 20 kHz. Humans can't hear it, but mic circuits demodulate it back into audio recognizer interprets. See paper: [DolphinAttack](https://acmccs.github.io/papers/p103-zhangAemb.pdf) |
| [Light Commands — laser injection](https://arxiv.org/html/2006.11946) | Amplitude-modulated laser aimed at mic aperture. MEMS mics convert light to electrical signals as if it were sound. Demonstrated from over 300 feet, through glass. See: [University of Michigan summary](https://news.umich.edu/a-laser-pointer-could-hack-your-voice-controlled-virtual-assistant/) |

**If speaker treats all input as you, an inaudible / laser / adversarial command doesn't just play music — it can unlock, purchase, or message *as you*.**

#### Attacks on the Template Itself

| Term | What it means |
| --- | --- |
| [Enrollment poisoning](https://arxiv.org/html/2306.16022v1) | Corrupting voiceprint *at setup*, so it later accepts both real user *and* attacker. Research example **TUNER**: inaudible ultrasound during enrollment pollutes stored template. Mundane versions: someone else speaks during enrollment, TV in background, housemate enrolls into your profile as joke. |
| [Template updating / speaker adaptation](https://www.speechtechmag.com/Articles/Editorial/Features/Model-Adaptation-for-Speaker-Verification-29445.aspx) | Automatically adjusting stored voiceprint from new verification data, to compensate for drift. Helpful, but slow poisoning vector if unchecked. |
| [Temporal drift / vocal aging](https://lacuna.tiptreesystems.com/direction/temporal-speaker-drift/rdr_cb928cce498944c2956ecac8bc37f3d4) | Voice changes over time — aging, illness, weight, dental work, stress. Fixed template becomes less representative, similarity drops. |
| [Voice morphing / biometric collision](https://arxiv.org/pdf/2309.02404) | Blending *two* people into one in-between voice that system accepts as *either*. Research on Voice Identity Morphing (VIM) found >80% success against ECAPA-TDNN / x-vector at 1% false-match rate in lab conditions. Newer [VoxMorph](https://arxiv.org/html/2601.20883v1) claims morphs from as little as 5 seconds per person. |
| [Template inversion / model inversion](https://ar5iv.labs.arxiv.org/abs/2301.03206) | Using stolen embedding to reconstruct audio that sounds enough like victim to fool verification. Storing embeddings instead of recordings is *better* — no casual playback — but not safe. Embedding still identifies you, and if leaked, you can't rotate it like password. |

#### Defenses That Actually Help

| Term | What it means | Limits |
| --- | --- | --- |
| [Challenge-response](https://callsphere.ai/blog/vw5e-webrtc-ai-voice-biometrics-authentication-2026) | System gives fresh, unpredictable prompt — "Say: 7-3-9-1-4-8-2-5" — and checks *content* + *voice*. One-time, expires in minutes. See also: [Replay-attack defense](https://callsphere.ai/blog/vw8e-replay-attack-defense-voice-biometrics-2026), [ValidSoft FAQ](https://www.validsoft.com/faq/) | Real-time cloning + fast attacker can still generate challenge phrase. Adds friction — don't use for lights. |
| [Liveness detection](https://callsphere.ai/blog/vw5e-webrtc-ai-voice-biometrics-authentication-2026) | Checking if audio came from live human at live mic, not loudspeaker / recording — mic artefacts, room reverb, breath patterns, codec artefacts. | Can be bypassed, can falsely reject atypical speech. |
| [Continuous authentication](https://www.ibm.com/think/topics/continuous-authentication) | Re-verifying identity throughout session, not just once at login. Trust is earned continuously and can be revoked. | Needs good UX, or users disable it. |

**Layered rule:** Voice for requesting, voice + something else for authorizing. Challenge-response + liveness + second factor for high-stakes. Never voice alone.

### 3E. Where Audio Goes, and What Should Constrain It

| Term | What it means |
| --- | --- |
| [On-device vs. cloud processing](https://www.speechflux.com/2026/11/on-device-speech-recognition-vs-cloud.html) | **On-device:** Wake word, transcription, sometimes intent run on speaker. Audio never leaves house. Lower latency, offline, stronger privacy, smaller models. **Cloud:** After wake word, audio / transcript goes to vendor servers, interpreted there, command comes back. Bigger models, easier updates, but copy exists elsewhere. See also: [On-device vs cloud ASR](https://www.reson8.dev/wiki/on-device-vs-cloud-asr). Most mainstream speakers are hybrids: wake word on-device, everything else in cloud. |
| [Push-to-talk vs. always-listening](https://vaitlyvoice.com/productivity/push-to-talk-vs-always-listening/) | **Push-to-talk:** Mic off by default, opens only while you hold button. Privacy claim requires *no trust*. **Always-listening / wake-word:** Mic continuously processes audio locally, waiting for trigger. Privacy claim requires *trust in software* that it discards everything except wake word. See also: [Push-to-Talk vs. Wake Words](https://pcnmobile.com/push-to-talk-vs-always-listening-voice-interfaces-which-works-better-for-ai/). Use always-listening for low stakes, push-to-talk / hardware mute for bedrooms, offices, guests, and any device that controls locks / cameras / purchases. |
| [Data minimization](https://www.symple.kr/blog/en/voice-ai/voice-data-privacy/) | Collect and retain only minimum needed. If you only need intent + slots, don't store raw audio. If you only need embedding, delete enrollment audio immediately. |
| [Purpose limitation](https://commission.europa.eu/law/law-topic/data-protection/reform/rules-business-and-organisations/principles-gdpr/what-data-can-we-process-and-under-which-conditions_en) | Data collected for specified, explicit, legitimate purpose must not be further processed incompatibly. Audio collected to "turn on light" shouldn't be reused to train general model without separate basis / consent. |
| [Data retention](https://www.cartesia.ai/glossary/data-retention) | How long each kind of data is kept, and what happens at end — deletion or anonymization. Good practice: audio shortest, transcripts a bit longer, plain event logs longest. |
| [Differential privacy (DP)](https://www.amazon.science/blog/better-differential-privacy-for-end-to-end-speech-recognition) | Formal guarantee that output changes so slightly when one person's data is added/removed that observer can't tell if they were involved. In practice: clip each contribution, add calibrated noise. Quantified by ε — smaller ε = stronger privacy, usually lower utility. Protects *aggregate learning*, not single stored voiceprint. Ask: what's ε, applied to what, and what's *not* covered? |
| [Cancelable biometrics](https://engineering.jhu.edu/vpatel36/wp-content/uploads/2018/08/SPM_CB_v6.pdf) | Apply intentional, repeatable distortion to biometric before matching. If distorted template leaks, throw it away and re-enroll with different distortion. Raw voice stays same, but stored credential changes. Most consumer speakers *don't* do this for you. |

#### Revocability — The Password Question, But for Voice

You can change a password. You can revoke a certificate. You **cannot** change your voice.

That property is **irrevocability**. ISO/IEC 24745 says a good biometric system should have renewability / revocability — compromised template should be cancellable and replaceable — precisely because biology *isn't* replaceable. See: [What happens when a biometric leaks?](https://www.crayonic.com/blog/biometric-template-leak-what-happens)

If a voiceprint is compromised, there is no "reset my voice" button. The playbook is damage control — see Incident Response below.

### 3F. Consent, Dark Patterns, and Accessibility

#### Consent — What "Yes" Has to Mean

| Term | What it means |
| --- | --- |
| [Informed consent (voice)](https://www.redstonesystems.com/blog/voice-biometrics-consent-2026.html) | At enrollment, in plain language, at moment it happens: voice sample will be used to create template, what it will be used for, where stored, how long. Separate acts need separate consent: enrolling ≠ agreeing to training ≠ agreeing to sharing. |
| [Biometric privacy law](https://www.live.law/guides/illinois/biometric-voiceprints) | In some places, voiceprint is legally biometric data. Illinois BIPA is clearest example: private entity must tell person in writing what's collected, why, for how long, and get written release *before* collecting voiceprint. Also requires retention/destruction policy, limits disclosure, forbids profiting. See also: [What is BIPA?](https://legalclarity.org/illinois-biometric-privacy-act-key-provisions-and-updates/) Other states + EU GDPR treat voice similarly when used to uniquely identify someone. |
| [Verbal consent / the 8-second problem](https://ar5iv.labs.arxiv.org/html/2206.11027) | Can you meaningfully consent in eight seconds? Voice assistants often broker consent verbally while you're mid-task, with no screen, no written summary, no pause to think. Users often say "yes" to get on with task, not because they understood scope. |

**Good consent is:** specific (one question per purpose), timely (at moment data is needed), reversible (see every choice, change in one place, withdrawing actually deletes template), and on a *separate* surface from conversation.

**Bad consent is:** one "Agree and continue" covering enrollment + training + sharing + retention, presented verbally, with no copy sent to you, and no way to review later.

**Enrolling other people is where it gets messy.** Enrolling yourself is usually fine. Enrolling kids, guests, partner, housemates, or employees without telling them is legally and ethically risky. Don't secretly enroll guests to "improve security."

#### Dark Patterns — When Design Tricks You Into Saying Yes

| Term | What it means |
| --- | --- |
| [Dark patterns / deceptive design (voice)](http://www.franziroesner.com/pdf/owens-deceptivevoice-eurousec22.pdf) | Design that tricks, deceives, or misleads users into behaviours benefiting implementer. Harder to spot in voice than on screen, because there's no button to screenshot. See also: [Deceptive Choice Architecture](https://lacuna.tiptreesystems.com/direction/regulatory-dark-patterns/rdr_9f77cf9697104062b98c20990bd8c5ba) |

| Pattern | How it shows up in voice |
| --- | --- |
| **Friction asymmetry** | "Yes" takes one word. "No" / opt-out takes 4 menus, or phrase assistant keeps mishearing. |
| **Anthropomorphism as extraction** | Friendly human-like voice makes disclosure feel like conversation, not data entry. You share birthday / address / health detail because it *sounds* like person asking. |
| **Consent buried in conversation** | "To continue, just say 'okay'" — where "okay" was actually agreement to share data with third-party skill. |
| **Pre-checked / assumed consent** | Voice matching / history saving on by default, you have to discover it to turn it off. |
| **Hidden training** | "We use recordings to improve" only in terms nobody reads, no in-the-moment notice when recording is used for training. |
| **Hard to withdraw** | Enrolling took 15 seconds by voice. Deleting takes web dashboard, login, and page called "Voice & Audio Activity." |

**Test:** If withdrawing consent is harder than giving it, it's not consent — it's capture.

#### Accessibility — Who Voice Systems Fail First

| Term | What it means |
| --- | --- |
| [Voice accessibility / dysarthria](https://accessi-scan.com/blog/accessible-voice-interfaces-2026) | Designing for atypical speech — dysarthria, stutter, mutism, Parkinson's, ALS, Down syndrome, and others. Mainstream ASR has been measured at ∼31% WER on speech from users with Parkinson's, ALS, or Down syndrome, vs. ∼4% on general population. |

That gap breaks everything in this doc:

- Wake word fails → can't use it at all
- Embedding less stable → lower cosine scores → more false rejects
- Template updating from "high-confidence only" → never updates → stuck in rejection loop
- Challenge-response with short expiry → expires before user finishes

**Design patterns that help:**

- **Multimodal fallback:** Always offer non-voice way — button, app, typed command. Voice should never be *only* way to unlock, call for help, or control medical device.
- **Forgiving recognition + easy repair:** "Did you mean *kitchen* light?" with one-word correction, not restart from scratch.
- **Generous timing:** Longer end-of-speech timeouts, no rushing, no 5-second challenge expiry.
- **Non-verbal cues:** Systems like [DARIA](https://a11ybob.com/writing/reviews/69ca777aaef817d612151ec1) map non-verbal sounds — /a/ for lights, humming for music — to commands.
- **Personalized models:** Train on *their* speech, don't force them to match generic model.

**Fairness point:** System tuned for "average" speakers will systematically fail people who need hands-free control *most*. If you evaluate only on typical speakers, you'll miss that entirely.

#### What a Good System Should Tell You Before It Ever Listens

From [EDPB Guidelines 02/2021 on Virtual Voice Assistants](https://edpb.europa.eu/system/files/2021-07/edpb_guidelines_202102_on_vva_v2.0_adopted_en.pdf): controllers must inform users in concise, transparent, intelligible, easily accessible form — even on screenless devices. That means voice-based interfaces for mandatory information, not just link to 40-page policy. It covers registered users, non-registered guests, *and* accidental users.

A good system should answer, in voice, in under a minute, *before* you start using it:

1. **Who is listening?** "This speaker is linked to [account]. Voice matching is on/off."
2. **What's stored?** "Transcripts X days, audio Y days, embeddings until you delete them."
3. **What's it used for?** "To answer you, and [yes/no] to improve models."
4. **Who else gets it?** "Third-party skills get only transcript of request, not your voiceprint."
5. **How do I stop it?** "Say 'delete my voice history' or press mute — here's what each actually does."
6. **What about guests?** "Guests are guests by default. Not enrolled, not used to train, unless they opt in."
7. **What if it mishears?** "If it wakes by accident, that clip is [deleted / kept X days]. Review it in [place]."

If it can't answer those seven, it hasn't earned always-listening access to your home.

---

## Part 4: Sorted Requests — Likely vs. Unlikely, Harmless vs. Dangerous

Sort by **two axes at once**: how *likely* is it, and how *bad* is it if it goes wrong?

### The 2×2 That Matters

|  | **Low impact if wrong** | **High impact if wrong** |
| --- | --- | --- |
| **Likely** | **A. Everyday** — allow, with voice match for personalization | **B. Likely + dangerous** — real risk zone. Require step-up *every time*, even though it's annoying. |
| **Unlikely** | **C. Weird but harmless** — allow, but log it. Don't build security around it. | **D. Rare + catastrophic** — never by voice alone. Design so it *can't* happen by voice, even if someone tries. |

Most people design for A, worry about D, and get bitten by B — because B happens *all the time*.

### A. Likely + Low Impact — Everyday

These are what speakers are actually used for. Research on 259,164 real commands across Alexa and Google Home found top three categories were music, hands-free search, and IoT control. See: [How people really use smart speakers](https://blog.mozilla.org/ux/2019/12/how-people-really-really-use-smart-speakers/). Other surveys put music at 70–86% of owners, weather at 64–72%. See: [Smart Speaker Usage Statistics (2026)](https://voxbooster.com/blog/smart-speaker-usage-statistics-2026/)

| Request type | Examples | Handling |
| --- | --- | --- |
| Media | "Play jazz," "Next," "Pause," "Play the news" | Allow for anyone, including guests. No identity needed. |
| Info | "What's the weather?", "How tall is Everest?", "What time is it?" | Allow for anyone. No personal data. |
| Timers / alarms / reminders (generic) | "Set a timer for 10 minutes," "Wake me at 7" | Allow. Be careful: shared timer can be cancelled by anyone — annoying, not dangerous. |
| Lights / plugs / thermostat (non-security) | "Turn on kitchen light," "Set thermostat to 70" | Allow for household + guests. Low risk, high convenience. |
| Volume / routine (low-stakes) | "Turn it down," "Good morning routine" | Allow. |

**Rule:** Don't add friction here. If you make people confirm on phone to play music, they'll disable security for *everything* else too.

### B. Likely + High Impact — The Real Risk Zone

These happen *constantly* in real homes — and they're the ones that cause famous incidents.

| Request type | Why it's likely | Real examples / failure mode | Handling |
| --- | --- | --- | --- |
| **Kids asking for things** | Kids talk to speakers like people, don't understand "ordering" vs. "asking" | 6-year-old in Dallas asked Alexa to "play dollhouse with me and get me a dollhouse" — it ordered \$150 dollhouse + 4 pounds of cookies. See: [How Alexa accidentally ordered dollhouses](https://www.edn.com/how-amazons-alexa-accidentally-ordered-a-bunch-of-dollhouses-across-san-diego/) and [How to stop it](https://www.popsci.com/how-to-stop-amazon-alexa-buying-things-you-dont-want/) | Voice purchasing OFF, or purchase code + phone confirmation + read-back: "That will cost \$X, say your code to confirm." Never allow child's profile to purchase. |
| **Guests asking for personal stuff** | Guests don't know boundaries. They'll ask "What's on my calendar?" meaning *their* calendar, but speaker hears *your* calendar. | Guest: "Read my messages" → speaker reads *owner's* messages, because it treats everyone as owner. | Guest mode by default. Personal data requires voice match + high confidence. Borderline → "I can't show that, please check your phone." |
| **TV / radio / podcast triggering it** | TV is on for hours, speakers are always listening. | Burger King ad said "OK Google, what is the Whopper burger?" — triggered Google Homes across country. See: [Burger King TV spot](https://digiday.com/marketing/watch-burger-kings-using-tv-spots-trigger-google-home/). TV anchor said "Alexa, order me a dollhouse" on air — viewers' Echos tried to order dollhouses. See: [TV anchor incident](https://www.theregister.com/on-prem/2017/01/07/tv-anchor-says-live-on-air-alexa-order-me-a-dollhouse-guess-what-happens-next/1158951) | Never allow high-stakes actions from single voice trigger. Require second factor TV can't provide. Consider placement: don't put speaker next to TV. |
| **Misheard commands** | ASR is imperfect, especially with noise, accents, kids, atypical speech. | "Unlock" vs. "unplug," "Call Mom" vs. "Call Tom," "Order cookies" vs. "Play cookies" | For any irreversible action, read back *what* you heard + *what it will do* + *cost / consequence*, and require explicit confirmation. |
| **Household member asking for another member's stuff** | Siblings, partners, roommates share device, boundaries are fuzzy. | Partner: "Show my photos" → gets owner's photos. Teen: "Turn off the alarm" → disarms house. | Per-person profiles, per-person permissions. If system can't confidently distinguish two people, fall back to guest, not to owner. |
| **"Just turn it off" for security** | Someone wants to disable camera, alarm, or lock because it's annoying / beeping / in the way. | "Turn off the camera," "Disable the alarm," "Unlock the back door so I can get in" — said by guest, kid, burglar, or TV ad. | **Never by voice alone.** Require phone confirmation + PIN / code. Single most important rule in whole doc. |
| **Calls / messages** | "Call Mom," "Text Sarah" are common, and easy to misdirect. | Wrong contact, wrong message, message sent to group instead of one person, or guest sending message *as you*. | Read back recipient + first line, require "yes, send" for first-time contacts. For guests, don't allow sending as owner at all. |

**Rule for B:** If it's likely *and* it can cost money, open a door, send a message, or change security — **step-up every time**. No exceptions for "but it's usually me." Annoyance is the point: it's friction that stops TV, kid, and guest.

### C. Unlikely + Low Impact — Weird but Harmless

| Request type | Examples | Handling |
| --- | --- | --- |
| Pets triggering it | Parrot mimicking "Alexa," dog barking that sounds like wake word | Allow, log it. Don't build security around parrots — just don't let voice alone do anything sensitive. |
| Sleep-talking / mumbling | "Alexa, turn off..." in your sleep | Allow for low-stakes, require step-up for high-stakes. If it keeps happening, raise threshold or use push-to-talk at night. |
| Jokes / pranks | "Alexa, tell me a joke," "Alexa, order 100 pizzas" (as joke, by friend) | Allow jokes. For orders, read-back + code stops prank from becoming real order. |
| Accidental wake + nonsense | Speaker wakes, hears "my pants on" or "he clearly," transcribes gibberish | Allow it to do nothing. Log it. Accidental wakes shouldn't trigger *any* action without clear intent. |
| Foreign language / code-switching | "Alexa, pon la música" / mixing languages | Allow if system supports it. If not, fail gracefully: "I didn't understand, can you repeat?" — not a guess. |

**Rule:** Don't over-engineer for these. Cost of getting them wrong is a laugh, not a loss.

### D. Unlikely + Catastrophic — Rare, But Design So It Can't Happen

| Request type | Why it's unlikely (but real) | Handling — must be *impossible* by voice alone, not just "unlikely" |
| --- | --- | --- |
| **Inaudible / laser command** | Needs attacker + equipment + line-of-sight. Rare in home, demonstrated in research. | Hardware mute when away/asleep. Placement away from windows. Never allow locks / alarm / purchases by voice alone — then even successful injection can't do anything catastrophic. |
| **Adversarial audio** | Needs attacker to craft audio that fools ASR but sounds benign to humans. | Same as above: voice alone can't authorize irreversible actions. Read-back + second factor breaks it. |
| **Cloned voice of owner** | Needs samples of your voice (social media, voicemail) + cloning tool. Increasingly easy, still needs intent. | Challenge-response (random phrase) + phone confirmation for high-stakes. Don't rely on voice match alone. |
| **Morphed voice (two people)** | Needs attacker to blend two voices to match both. Research-level, but getting easier. | Same as cloning: voice match = suggestive, not proof. Require second factor when score is borderline. |
| **Enrollment poisoning** | Needs access during setup, or gradual drift via template updating. | Enroll alone, quiet room. Log template updates, cap drift, re-enroll yearly. Require admin/phone to add profile. |
| **Account takeover via voice** | "Change my password," "Delete my account," "Remove [person] from household" — said by someone who shouldn't be able to. | **Never by voice.** Require app + password + 2FA. Voice should not be able to change who is admin. |
| **Emergency / safety-critical** | "Call 911," "Unlock the door, there's a fire," "Turn off the gas" — said by someone in panic, or by child, or misheard. | Hardest one. Don't block emergency calls by voice. But *do* require different path for unlocking / disabling safety systems: e.g. "I can call emergency services, but I can't unlock door by voice — use keypad." Design failure mode in advance, don't improvise it in crisis. |
| **Medical / health** | "What's my blood pressure?", "Order my medication," "Read my health records" | Treat as Tier 3: voice match + phone confirmation. Never allow ordering medication by voice alone. |

**Rule for D:** Don't try to make D *unlikely* — make it *impossible* by design. If only thing stopping laser command from unlocking your door is "well, nobody would do that," you haven't designed security, you've designed hope.

### Sorted List — From Most to Least Likely, With Risk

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

### Decision Tree You Can Actually Use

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
5. **Could this have come from TV, guest, kid, or recording?**
   - If yes, and it's Tier 2+ → step-up. TV can't provide phone confirmation.

That tree is the whole glossary in five questions.

---

## Part 5: Setup Checklist — Audit a Real System

Use this for Alexa, Google, HomePod, or any voice assistant. Do it once, then quarterly.

### 1. Who Is Enrolled?

- [ ] Each household member has their *own* profile, enrolled alone, in quiet room, no TV / music / other people talking
- [ ] No one is enrolled without knowing it
- [ ] Guests are *not* enrolled, and are treated as guests by default
- [ ] You can list all profiles, and delete any one in <1 minute

### 2. What Can Voice Do?

- [ ] Voice purchasing: OFF, or requires phone confirmation + PIN
- [ ] Locks / alarm / garage: require phone confirmation, never voice alone
- [ ] Cameras off / privacy mode: never by voice alone
- [ ] Messages / calendar / photos: voice match required, guest fallback = "I can't show that"
- [ ] Skills / third-party integrations: review list, remove anything you don't recognize
- [ ] Factory reset / admin changes: not possible by voice

### 3. Where Does Audio Go?

- [ ] Know which parts are on-device vs. cloud for your model
- [ ] Auto-delete for voice history: ON (shortest setting you can tolerate)
- [ ] "Use recordings to improve / train": OFF unless you explicitly want it
- [ ] Check: does deleting history also delete embeddings / voiceprints, or just transcripts? If unclear, assume no.

### 4. When Is the Mic Open?

- [ ] Hardware mute used when away, asleep, guests over, or sensitive conversations
- [ ] Speaker placement: not facing window / door where laser / ultrasound / overheard speech could reach it
- [ ] Push-to-talk considered for bedroom / office speakers

### 5. How Will You Know If It Goes Wrong?

- [ ] Voice history review: weekly for first month, then monthly
- [ ] Look for: entries at odd hours, entries with no profile match, entries you don't recognize, low-confidence matches that still executed sensitive action
- [ ] Template updates: if platform updates profiles silently with no log / revert, note that as risk

---

## Part 6: Audit Log — What "Good" Looks Like

For any action, you should be able to answer:

1. When, and on which device?
2. What was the transcript, and what was the confidence?
3. Which profile matched, if any — and was score high, borderline, or low?
4. What intent + slots were extracted? ("UnlockDoor, door=front")
5. Was step-up required? Passed, skipped, or failed?
6. What actually happened as a result?

If history only shows "Unlocked door at 2:14am" with no profile, no confidence, no step-up record — you can't tell sleep-talking from guest from TV ad from attacker. That's not a log, that's a mystery.

**For production / enterprise voice systems:** each step should emit structured logs with timestamps, confidence scores, policy decisions, and policy exceptions. See: [Observability for production voice AI](https://nhimg.org/faq/how-should-security-teams-implement-specialized-observability-for-production-voi/)

---

## Part 7: Incident Response — If Something Goes Wrong

**Trigger examples:** Speaker does something nobody remembers saying. History shows entry at odd hour. Lock / purchase / message happens with no profile match. You suspect clone, replay, or inaudible command.

### First 24–48 Hours

1. **Preserve:** Screenshot / export voice history *before* deleting anything. Note timestamps, device, transcript, profile, confidence.
2. **Pause:** Mute speaker, disable voice purchasing / unlocking / disarming, revoke linked skills / third-party integrations.
3. **Check:** Review recent history for entries you don't recognize, especially low-confidence or no-profile matches that still executed sensitive actions.
4. **Disable voice auth everywhere it was enabled:** Bank, carrier, smart home, any service with "voice ID." Don't just change password — turn voice factor *off*. See: [What to do if a breach exposes your voice](https://dataremovalacademy.com/breach-exposes-stored-voice-recording-voiceprint-what-to-do/)

### Within 1–2 Weeks

5. **Reset trust:** Delete voice profiles, re-enroll cleanly, alone, in quiet room. Change PINs, lock codes, alarm codes that voice could have touched.
6. **Rotate everything voice could have unlocked:** Passwords, security questions, lock codes. Voice was key, so assume locks it opened are suspect.
7. **Harden:** Voice back to Tier 1 only (lights, music, timers). Everything Tier 2+ requires phone confirmation. Turn on auto-delete.
8. **Monitor:** Check history weekly for a month. If it happens again, assume problem is architectural (placement, permissions, compromised account), not one-off glitch.

**For AI agent incidents generally:** rebuild what it did from records it couldn't edit — each tool call, inputs/results, identity it acted for, order of events — then preserve, pause/revoke, investigate, remediate. See: [How to investigate an AI agent incident](https://nirmata.com/2026/10/28/how-to-investigate-an-ai-agent-incident/)

**Assume permanence:** Cloned / morphed version of your voice can be reused indefinitely. That doesn't mean panic. It means you stop treating "sounds like me" as proof, forever.

---

## Part 8: Vendor Questions — Ask Before You Trust

If vendor can't answer these, treat "private" / "secure" as marketing:

**Identity**

1. What embedding model do you use? What are FAR/FRR at *our* operating points, not just EER?
2. Can we set different thresholds for different actions?
3. What happens on borderline score — allow, step-up, or guest mode?

**Storage**

4. Do you store raw audio, embeddings, transcripts, or all three? For how long? Can I delete each separately?
5. Are embeddings on-device, in cloud, or both? Encrypted at rest? Who can access them?
6. Do you use cancelable biometrics? If embedding leaks, can it be revoked and reissued?

**Learning**

7. Is differential privacy used? For training, telemetry, both, or neither? What's ε, and what's *not* covered?
8. Are recordings used to train models? Is that opt-in or opt-out? Can I withdraw and have prior data deleted?

**Updating**

9. Does template update automatically? From what confidence level? Is there log, cap on drift, and revert?
10. Can I re-enroll cleanly and fully delete old profile?

**Consent & Transparency**

11. Can you answer the 7 pre-listening questions in voice, in plain language, before I start?
12. Is deleting my voiceprint as easy as enrolling it?
13. How do you handle guests, kids, and accidental wakes?

---

## Part 9: Link Library

### 9A. Start Here — Big Picture

- [How people really use smart speakers](https://blog.mozilla.org/ux/2019/12/how-people-really-really-use-smart-speakers/) — Mozilla / Rutgers study of 259,164 real commands. Music, search, IoT are top three.
- [Smart Speaker Usage Statistics (2026)](https://voxbooster.com/blog/smart-speaker-usage-statistics-2026/) — Music 86%, weather 72% — everyday baseline.
- [Voice Biometrics and Voiceprint Authentication vs Cloning](https://nhimg.org/voice-biometrics-and-voiceprint-authentication-guide) — Plain-English summary of why NIST now says voice comparison should not be used as authentication.

### 9B. Standards + Official Guidance

- [NIST Speaker and Language Recognition](https://www.nist.gov/programs-projects/speaker-and-language-recognition) — NIST program on speaker recognition metrology, best practices, forensics.
- [NIST SP 800-63B-4 — Digital Identity Guidelines](https://pages.nist.gov/800-63-4/sp800-63b.html) — 2025 revision. Key line: "Biometric comparison based on voice SHALL NOT be used" as authentication, and biometrics must be part of multi-factor with physical authenticator.
- [EDPB Guidelines 02/2021 on Virtual Voice Assistants](https://edpb.europa.eu/system/files/2021-07/edpb_guidelines_202102_on_vva_v2.0_adopted_en.pdf) — EU guidance: transparency, even on screenless devices, for registered users, guests, *and* accidental users.
- [GDPR — Purpose Limitation](https://commission.europa.eu/law/law-topic/data-protection/reform/rules-business-and-organisations/principles-gdpr/what-data-can-we-process-and-under-which-conditions_en) — European Commission explainer.
- [FTC — Bringing Dark Patterns to Light (2022)](https://www.ftc.gov/reports/bringing-dark-patterns-light) — FTC staff report grouping dark patterns. See also: [Dark Patterns and Deceptive Design: Law and Fixes](https://nhimg.org/dark-patterns-and-deceptive-design-guide)

### 9C. How It Works — Pipeline + Embeddings

- [ASR vs. NLU](https://capacity.com/glossary/automatic-speech-recognition/) — ASR = audio to text, NLU = meaning.
- [X-Vector Speaker Embeddings](https://aiunderstanding.org/learn/x-vector-speaker-embeddings) — What embedding is, how statistics pooling works.
- [ECAPA-TDNN Speaker Recognition Explained](https://aiunderstanding.org/learn/ecapa-tdnn-speaker-recognition) — Modern successor to x-vector: 192-number embedding, channel attention, attentive pooling.
- [MFCC Explained](https://dev.to/taniaalwan/mfcc-explained-how-machines-describe-the-timbre-of-a-voice-with-a-python-example-djf) — How machines describe timbre.
- [Pitch, Formants, and Prosody](https://app.readytensor.ai/publications/speech-ai-day-5-pitch-formants-and-prosody-zSJQkEPIVsef) — F0, formants, prosody — what's anatomical vs. behavioural.
- [Prosody — AI Glossary](https://www.superteams.ai/glossary/prosody/) — Pitch, duration, energy — delivery layer.
- [Slot Filling](https://inferensys.com/glossary/retrieval-augmented-generation-architectures/query-understanding-engines/slot-filling) — Extracting parameters needed to fulfill intent.
- [Intent + Slot Filling — research paper](https://arxiv.org/html/2309.14485) — Intent = action, slots = entity phrases required to complete it.
- [How Voice AI Agents Work: ASR, TTS, and Latency](https://www.cognigy.com/ai-voice-agents/how-voice-ai-agents-work) — ASR → NLU → dialogue manager → TTS.
- [On-Device vs. Cloud Speech Recognition](https://www.speechflux.com/2026/11/on-device-speech-recognition-vs-cloud.html) — Trade-offs. See also: [On-device vs cloud ASR](https://www.reson8.dev/wiki/on-device-vs-cloud-asr)
- [Push-to-Talk vs. Always-Listening](https://vaitlyvoice.com/productivity/push-to-talk-vs-always-listening/) — Why push-to-talk's privacy claim requires no trust. See also: [Push-to-Talk vs. Wake Words](https://pcnmobile.com/push-to-talk-vs-always-listening-voice-interfaces-which-works-better-for-ai/)

### 9D. Measuring + Scoring — Tuning Layer

- [What Is Equal Error Rate (EER)?](https://www.voicevantage.com/blog/what-is-equal-error-rate-eer-voice-biometrics) — FAR = FRR point, why it's benchmark not deployment target.
- [What Is an Operating Point?](https://www.margensoftware.com/publications/what-is-an-operating-point) — Threshold is *choice by deployer*, not property of model.
- [Biometric FAR, FRR & EER Simulator](https://inventivehq.com/tools/security/biometric-performance-simulator) — Interactive: move threshold, watch FAR/FRR trade off.
- [The DET Curve in Assessment of Detection Task Performance](http://dihana.cps.unizar.es/proceedings/IS/1997/pdf/th1c/a0086.pdf) — Original DET paper, with speaker-recognition examples.
- [Speaker Recognition — Scholarpedia](http://www.scholarpedia.Org/w/index.php?title=Speaker_recognition&diff=prev&oldid=14363) — ROC vs. DET, in one place.
- [PLDA for Speaker Embeddings](https://lacuna.tiptreesystems.com/direction/probabilistic-linear-discriminant-analysis-for-speaker-embeddings/txn_1faa6eff6feb41cca19ef5cda0ce9f1d) — `w = m + Φy + Γz + ε`. See also: [Discriminative PLDA for x-vectors](https://www.ll.mit.edu/sites/default/files/publication/doc/discriminative-PLDA-speaker-verification-borgstrom-121037.pdf)
- [Speaker Embedding: Definition & AI Audio Guide](https://inferensys.com/glossary/synthetic-data-generation/synthetic-speech-and-audio/speaker-embedding) — Cosine similarity.
- [Measure and Improve Speech Accuracy — Google Cloud](https://cloud.google.com/speech-to-text/docs/speech-accuracy) — WER = (S+D+I)/N, and why confidence ≠ accuracy.

### 9E. Attacks — Original Research

- [DolphinAttack: Inaudible Voice Commands](https://acmccs.github.io/papers/p103-zhangAemb.pdf) — Ultrasound modulated commands. See also: [TechCrunch summary](https://techcrunch.com/2017/09/06/hackers-send-silent-commands-to-speech-recognition-systems-with-ultrasound/)
- [Light Commands: Laser-Based Audio Injection](https://arxiv.org/html/2006.11946) — Laser → MEMS mic → command, from 300+ feet through glass. See also: [University of Michigan summary](https://news.umich.edu/a-laser-pointer-could-hack-your-voice-controlled-virtual-assistant/)
- [Audio Adversarial Examples: Targeted Attacks on Speech-to-Text](http://arxiv.org/pdf/1801.01944v1) — Any waveform, 99.9% similar, transcribes as any phrase attacker chooses. See also: [Carlini's page](https://nicholas.carlini.com/code/audio_adversarial_examples)
- [Enrollment-Stage Backdoor Attacks via Adversarial Ultrasound (TUNER)](https://arxiv.org/html/2306.16022v1) — Poisoning voiceprint *during* enrollment with inaudible ultrasound.
- [Voice Morphing: Two Identities in One Voice](https://arxiv.org/pdf/2309.02404) — One morphed voice that matches two people, >80% success in lab conditions.
- [VoxMorph: Scalable Zero-Shot Voice Identity Morphing](https://arxiv.org/html/2601.20883v1) — Morphs from as little as 5 seconds per person.
- [Introducing Model Inversion Attacks on Automatic Speaker Recognition](https://ar5iv.labs.arxiv.org/abs/2301.03206) — Reconstructing audio from stolen embedding.
- [What Is Voice Spoofing?](https://www.voicevantage.com/blog/what-is-voice-spoofing) — Replay, cloning, mimicry, deepfake — taxonomy of presentation attacks.
- [Text-Dependent vs. Text-Independent Voice Biometrics](https://www.voicevantage.com/blog/text-dependent-vs-text-independent-voice-biometrics) — Why text-independent (what speakers use) is weakest. See also: [Microsoft Research overview](https://www.microsoft.com/research/project/speaker-verification-text-dependent-vs-text-independent/)
- [Challenge-Response in WebRTC + AI Voice Biometrics](https://callsphere.ai/blog/vw5e-webrtc-ai-voice-biometrics-authentication-2026) — Random phrase + liveness + replay/synthesis detection. See also: [Replay-Attack Defense](https://callsphere.ai/blog/vw8e-replay-attack-defense-voice-biometrics-2026)

### 9F. Privacy, Law, and Consent

- [Voice Biometrics and Data Privacy: What to Know](https://www.voicevantage.com/blog/voice-biometrics-and-data-privacy) — Why storing template instead of audio helps, but doesn't make it safe.
- [Voiceprint – Privacy](https://webiano.digital/knowledge-base/privacy/ai-privacy/voiceprint/) — Voiceprint as sensitive biometric: identifies, can't be changed, can be extracted without noticing.
- [What Is the Illinois Biometric Information Privacy Act?](https://legalclarity.org/illinois-biometric-privacy-act-key-provisions-and-updates/) — BIPA: written notice + written release *before* collecting voiceprint. See also: [Recording Law for Voiceprints in Illinois](https://www.live.law/guides/illinois/biometric-voiceprints)
- [Voice Biometrics Consent and Enrolment](https://www.redstonesystems.com/blog/voice-biometrics-consent-2026.html) — What to say at enrollment: what template, what purpose, where stored, how long.
- [Can You Meaningfully Consent in Eight Seconds?](https://ar5iv.labs.arxiv.org/html/2206.11027) — Research paper on verbal consent for voice assistants.
- [Exploring Deceptive Design Patterns in Voice Interfaces](http://www.franziroesner.com/pdf/owens-deceptivevoice-eurousec22.pdf) — Dark patterns specific to voice.
- [Deceptive Choice Architecture in Digital Consent Interfaces](https://lacuna.tiptreesystems.com/direction/regulatory-dark-patterns/rdr_9f77cf9697104062b98c20990bd8c5ba) — Why consent obtained by dark pattern isn't consent under CCPA / GDPR.
- [You Can Change a Password. What Happens When Your Fingerprint Leaks?](https://www.crayonic.com/blog/biometric-template-leak-what-happens) — ISO/IEC 24745: renewability / revocability, cancelable biometrics.
- [Cancelable Biometrics: A Review](https://engineering.jhu.edu/vpatel36/wp-content/uploads/2018/08/SPM_CB_v6.pdf) — Distorting template so leaked version can be cancelled and reissued.
- [What to Do If a Breach Exposes Your Voice Recording or Voiceprint](https://dataremovalacademy.com/breach-exposes-stored-voice-recording-voiceprint-what-to-do/) — Practical incident checklist.
- [Differential Privacy for End-to-End Speech Recognition](https://www.amazon.science/blog/better-differential-privacy-for-end-to-end-speech-recognition) — Adding calibrated noise to training, quantified by ε.
- [Voice Data Privacy and On-Device Processing](https://www.symple.kr/blog/en/voice-ai/voice-data-privacy/) — Data minimization, purpose limitation, on-device / de-identified processing, access control.
- [What Is Data Retention?](https://www.cartesia.ai/glossary/data-retention) — How long each kind of data is kept, and what happens at end.

### 9G. Accessibility

- [Voice Interfaces & Accessibility](https://accessi-scan.com/blog/accessible-voice-interfaces-2026) — 31% WER on Parkinson's / ALS / Down syndrome speech vs. 4% general population. Multimodal fallback, forgiving recognition, generous timing.
- [DARIA — Non-Verbal Voice Cues for Dysarthria](https://a11ybob.com/writing/reviews/69ca777aaef817d612151ec1) — Mapping /a/, /i/, /u/, humming to lights / news / weather / music.

### 9H. Security for Builders + Teams

- [Why Voice Assistants Need Stronger Controls Than Text Chatbots](https://nhimg.org/faq/why-do-voice-enabled-ai-assistants-need-stronger-controls-than-text-chatbots/) — OWASP Agentic AI Top 10: identity & privilege abuse, tool misuse, prompt injection via speech.
- [How to Govern Multimodal AI Systems That Accept Voice Input](https://nhimg.org/faq/how-should-security-teams-govern-multimodal-ai-systems-that-accept-voice-input/) — Treat voice as distinct trust boundary, audio-layer screening + transcript-layer filtering, never let voice directly trigger privileged actions.
- [Observability for Production Voice AI](https://nhimg.org/faq/how-should-security-teams-implement-specialized-observability-for-production-voi/) — Structured logs: timestamps, confidence, policy decisions, exceptions, tool calls.
- [How to Investigate an AI Agent Incident](https://nirmata.com/2026/10/28/how-to-investigate-an-ai-agent-incident/) — Rebuild from uneditable records: tool calls, inputs/results, identity, order.

### 9I. Vendor Settings — Pages to Actually Open

- [Alexa: Require a Voice Code for Purchases](https://www.amazon.com/gp/help/customer/display.html?nodeId=GAA2RYUEDNT5ZSNK) — Alexa app → More → Settings → Account Settings → Voice Purchasing → Voice code ON, set 4-digit code.
- [Alexa / Google / HomePod Voice Recognition Setup](https://www.engadget.com/2279051/smart-speaker-misunderstands-you-how-to-fix/) — Alexa: More → Settings → Account Management → Your Profile → Voice ID. Google: Home app → Settings → Google Assistant → Voice Match. HomePod: Home app → More → Home Settings → your profile → Recognize My Voice.
- [How to Stop Accidental Voice Purchases](https://www.popsci.com/how-to-stop-amazon-alexa-buying-things-you-dont-want/) — Dollhouse incident, and fix: confirmation code.
- [TV Anchor Says "Alexa, Order Me a Dollhouse"](https://www.theregister.com/on-prem/2017/01/07/tv-anchor-says-live-on-air-alexa-order-me-a-dollhouse-guess-what-happens-next/1158951) — Why TV can order for you, and why purchase code matters.

### How to Use This Library

| If you're... | Start with |
| --- | --- |
| **A homeowner** | Part 5 (Setup) + Part 7 (Incident) + 9I (Vendor settings) |
| **A parent / shared-household** | Part 4 (Sorted Requests) + 9A + 9I |
| **A designer / PM** | 9B (EDPB, FTC) + 3F (Consent, dark patterns) + 9G (Accessibility) |
| **A builder / security team** | 9B (NIST), 3C, 3D, 9H |
| **A researcher / student** | 3A–3D + 9E (Original papers) |

---

## One-Line Summary to Keep

> Voice is a *request* channel, not a *proof* channel. Use embeddings for personalization, thresholds for risk, challenge-response + a second factor for anything sensitive, and never make a non-revocable biometric the only thing standing between an attacker and something you can't undo.
