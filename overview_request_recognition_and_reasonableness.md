Here's a curated link library, grouped by what you'd actually use it for. I've kept it to links that are either authoritative, practical, or the original research — not random blog posts.

### 1. Start here — the big picture

- [How people really use smart speakers](https://blog.mozilla.org/ux/2019/12/how-people-really-really-use-smart-speakers/) — Mozilla / Rutgers study of 259,164 real commands. Music, search, IoT are the top three. Useful for grounding the "likely requests" discussion in data, not vibes.
- [Smart Speaker Usage Statistics (2026)](https://voxbooster.com/blog/smart-speaker-usage-statistics-2026/) — Music 86%, weather 72% — the everyday baseline.
- [Voice Biometrics and Voiceprint Authentication vs Cloning](https://nhimg.org/voice-biometrics-and-voiceprint-authentication-guide) — Good plain-English summary of why NIST now says voice comparison should not be used as authentication.

### 2. Standards + official guidance — the ones to cite

- [NIST Speaker and Language Recognition](https://www.nist.gov/programs-projects/speaker-and-language-recognition) — NIST's program on speaker recognition metrology, best practices, forensics.
- [NIST SP 800-63B-4 — Digital Identity Guidelines](https://pages.nist.gov/800-63-4/sp800-63b.html) — The 2025 revision. Key line for this whole doc: "Biometric comparison based on voice SHALL NOT be used" as authentication, and biometrics must be part of multi-factor with a physical authenticator.
- [EDPB Guidelines 02/2021 on Virtual Voice Assistants](https://edpb.europa.eu/system/files/2021-07/edpb_guidelines_202102_on_vva_v2.0_adopted_en.pdf) — EU guidance: transparency, even on screenless devices, for registered users, guests, *and* accidental users. The source for the "7 questions a good system should answer" checklist.
- [GDPR — Purpose Limitation](https://commission.europa.eu/law/law-topic/data-protection/reform/rules-business-and-organisations/principles-gdpr/what-data-can-we-process-and-under-which-conditions_en) — European Commission explainer: data must be collected for specified, explicit, legitimate purposes, not further processed incompatibly.
- [FTC — Bringing Dark Patterns to Light (2022)](https://www.ftc.gov/reports/bringing-dark-patterns-light) — FTC staff report grouping dark patterns into: inducing false beliefs, hiding/delaying material info, leading to unauthorized charges, obscuring privacy choices. See also: [Dark Patterns and Deceptive Design: Law and Fixes](https://nhimg.org/dark-patterns-and-deceptive-design-guide) for GDPR / DSA / CCPA comparison.

### 3. How it works — pipeline + embeddings

- [ASR vs. NLU](https://capacity.com/glossary/automatic-speech-recognition/) — ASR = audio to text, NLU = meaning. The cleanest short distinction.
- [X-Vector Speaker Embeddings](https://aiunderstanding.org/learn/x-vector-speaker-embeddings) — What an embedding is, how statistics pooling works, why a few hundred numbers can represent a voice.
- [ECAPA-TDNN Speaker Recognition Explained](https://aiunderstanding.org/learn/ecapa-tdnn-speaker-recognition) — The modern successor to x-vector: 192-number embedding, channel attention, attentive pooling.
- [MFCC Explained](https://dev.to/taniaalwan/mfcc-explained-how-machines-describe-the-timbre-of-a-voice-with-a-python-example-djf) — How machines describe timbre: 13–20 numbers per frame, mel scale, DCT.
- [Pitch, Formants, and Prosody](https://app.readytensor.ai/publications/speech-ai-day-5-pitch-formants-and-prosody-zSJQkEPIVsef) — F0, formants, prosody — what's anatomical vs. behavioural.
- [Prosody — AI Glossary](https://www.superteams.ai/glossary/prosody/) — Pitch, duration, energy — the delivery layer.
- [Slot Filling](https://inferensys.com/glossary/retrieval-augmented-generation-architectures/query-understanding-engines/slot-filling) — Extracting the parameters needed to fulfill an intent.
- [Intent + Slot Filling — research paper](https://arxiv.org/html/2309.14485) — Intent = action, slots = entity phrases required to complete it.
- [How Voice AI Agents Work: ASR, TTS, and Latency](https://www.cognigy.com/ai-voice-agents/how-voice-ai-agents-work) — ASR → NLU → dialogue manager → TTS, and why the dialogue manager is the brain.
- [On-Device vs. Cloud Speech Recognition](https://www.speechflux.com/2026/11/on-device-speech-recognition-vs-cloud.html) — Trade-offs: latency, offline, privacy vs. model size. See also: [On-device vs cloud ASR](https://www.reson8.dev/wiki/on-device-vs-cloud-asr)
- [Push-to-Talk vs. Always-Listening](https://vaitlyvoice.com/productivity/push-to-talk-vs-always-listening/) — Why push-to-talk's privacy claim requires no trust, and always-listening's requires trust in software. See also: [Push-to-Talk vs. Wake Words](https://pcnmobile.com/push-to-talk-vs-always-listening-voice-interfaces-which-works-better-for-ai/)

### 4. Measuring + scoring — the tuning layer

- [What Is Equal Error Rate (EER)?](https://www.voicevantage.com/blog/what-is-equal-error-rate-eer-voice-biometrics) — FAR = FRR point, why it's a benchmark not a deployment target.
- [What Is an Operating Point?](https://www.margensoftware.com/publications/what-is-an-operating-point) — Threshold is a *choice by the deployer*, not a property of the model.
- [Biometric FAR, FRR & EER Simulator](https://inventivehq.com/tools/security/biometric-performance-simulator) — Interactive: move the threshold, watch FAR/FRR trade off.
- [The DET Curve in Assessment of Detection Task Performance](http://dihana.cps.unizar.es/proceedings/IS/1997/pdf/th1c/a0086.pdf) — Original DET paper, with speaker-recognition examples. Why DET is preferred over ROC for low-error systems.
- [Speaker Recognition — Scholarpedia](http://www.scholarpedia.Org/w/index.php?title=Speaker_recognition&diff=prev&oldid=14363) — ROC vs. DET, in one place.
- [PLDA for Speaker Embeddings](https://lacuna.tiptreesystems.com/direction/probabilistic-linear-discriminant-analysis-for-speaker-embeddings/txn_1faa6eff6feb41cca19ef5cda0ce9f1d) — $w = m + \Phi y + \Gamma z + \epsilon$ — between-speaker vs. within-speaker variability. See also: [Discriminative PLDA for x-vectors](https://www.ll.mit.edu/sites/default/files/publication/doc/discriminative-PLDA-speaker-verification-borgstrom-121037.pdf)
- [Speaker Embedding: Definition & AI Audio Guide](https://inferensys.com/glossary/synthetic-data-generation/synthetic-speech-and-audio/speaker-embedding) — Cosine similarity: $1$ = identical direction, $0$ = unrelated.
- [Measure and Improve Speech Accuracy — Google Cloud](https://cloud.google.com/speech-to-text/docs/speech-accuracy) — WER = (S+D+I)/N, and why confidence ≠ accuracy.

### 5. Attacks — original research, not summaries

- [DolphinAttack: Inaudible Voice Commands](https://acmccs.github.io/papers/p103-zhangAemb.pdf) — Ultrasound modulated commands, demodulated by mic non-linearity. See also: [TechCrunch summary](https://techcrunch.com/2017/09/06/hackers-send-silent-commands-to-speech-recognition-systems-with-ultrasound/)
- [Light Commands: Laser-Based Audio Injection](https://arxiv.org/html/2006.11946) — Laser → MEMS mic → command, from 300+ feet through glass. See also: [University of Michigan summary](https://news.umich.edu/a-laser-pointer-could-hack-your-voice-controlled-virtual-assistant/)
- [Audio Adversarial Examples: Targeted Attacks on Speech-to-Text](http://arxiv.org/pdf/1801.01944v1) — Any waveform, 99.9% similar, transcribes as any phrase attacker chooses. See also: [Carlini's page](https://nicholas.carlini.com/code/audio_adversarial_examples)
- [Enrollment-Stage Backdoor Attacks via Adversarial Ultrasound (TUNER)](https://arxiv.org/html/2306.16022v1) — Poisoning the voiceprint *during* enrollment with inaudible ultrasound.
- [Voice Morphing: Two Identities in One Voice](https://arxiv.org/pdf/2309.02404) — One morphed voice that matches two people, >80% success in lab conditions.
- [VoxMorph: Scalable Zero-Shot Voice Identity Morphing](https://arxiv.org/html/2601.20883v1) — Morphs from as little as 5 seconds per person.
- [Introducing Model Inversion Attacks on Automatic Speaker Recognition](https://ar5iv.labs.arxiv.org/abs/2301.03206) — Reconstructing audio from a stolen embedding.
- [What Is Voice Spoofing?](https://www.voicevantage.com/blog/what-is-voice-spoofing) — Replay, cloning, mimicry, deepfake — taxonomy of presentation attacks.
- [Text-Dependent vs. Text-Independent Voice Biometrics](https://www.voicevantage.com/blog/text-dependent-vs-text-independent-voice-biometrics) — Why text-independent (what speakers use) is weakest. See also: [Microsoft Research overview](https://www.microsoft.com/research/project/speaker-verification-text-dependent-vs-text-independent/)
- [Challenge-Response in WebRTC + AI Voice Biometrics](https://callsphere.ai/blog/vw5e-webrtc-ai-voice-biometrics-authentication-2026) — Random phrase + liveness + replay/synthesis detection, as a 2026 stack. See also: [Replay-Attack Defense](https://callsphere.ai/blog/vw8e-replay-attack-defense-voice-biometrics-2026)

### 6. Privacy, law, and consent

- [Voice Biometrics and Data Privacy: What to Know](https://www.voicevantage.com/blog/voice-biometrics-and-data-privacy) — Why storing a template instead of audio helps, but doesn't make it safe.
- [Voiceprint – Privacy](https://webiano.digital/knowledge-base/privacy/ai-privacy/voiceprint/) — Voiceprint as sensitive biometric: identifies, can't be changed, can be extracted without noticing.
- [What Is the Illinois Biometric Information Privacy Act?](https://legalclarity.org/illinois-biometric-privacy-act-key-provisions-and-updates/) — BIPA: written notice + written release *before* collecting a voiceprint, retention policy, no sale. See also: [Recording Law for Voiceprints in Illinois](https://www.live.law/guides/illinois/biometric-voiceprints)
- [Voice Biometrics Consent and Enrolment](https://www.redstonesystems.com/blog/voice-biometrics-consent-2026.html) — What to say at enrollment: what template, what purpose, where stored, how long.
- [Can You Meaningfully Consent in Eight Seconds?](https://ar5iv.labs.arxiv.org/html/2206.11027) — Research paper on verbal consent for voice assistants — why "say yes to continue" isn't meaningful consent.
- [Exploring Deceptive Design Patterns in Voice Interfaces](http://www.franziroesner.com/pdf/owens-deceptivevoice-eurousec22.pdf) — Dark patterns specific to voice: no button to screenshot, friction asymmetry, anthropomorphism as extraction.
- [Deceptive Choice Architecture in Digital Consent Interfaces](https://lacuna.tiptreesystems.com/direction/regulatory-dark-patterns/rdr_9f77cf9697104062b98c20990bd8c5ba) — Why consent obtained by dark pattern isn't consent under CCPA / GDPR.
- [You Can Change a Password. What Happens When Your Fingerprint Leaks?](https://www.crayonic.com/blog/biometric-template-leak-what-happens) — ISO/IEC 24745: renewability / revocability, cancelable biometrics.
- [Cancelable Biometrics: A Review](https://engineering.jhu.edu/vpatel36/wp-content/uploads/2018/08/SPM_CB_v6.pdf) — Distorting the template so a leaked version can be cancelled and reissued.
- [What to Do If a Breach Exposes Your Voice Recording or Voiceprint](https://dataremovalacademy.com/breach-exposes-stored-voice-recording-voiceprint-what-to-do/) — Practical incident checklist: confirm, disable voice auth, delete profiles, rotate PINs/codes.
- [Differential Privacy for End-to-End Speech Recognition](https://www.amazon.science/blog/better-differential-privacy-for-end-to-end-speech-recognition) — Adding calibrated noise to training, quantified by ε. What it protects, and what it doesn't.
- [Voice Data Privacy and On-Device Processing](https://www.symple.kr/blog/en/voice-ai/voice-data-privacy/) — Data minimization, purpose limitation, on-device / de-identified processing, access control.
- [What Is Data Retention?](https://www.cartesia.ai/glossary/data-retention) — How long each kind of data is kept, and what happens at the end.

### 7. Accessibility

- [Voice Interfaces & Accessibility](https://accessi-scan.com/blog/accessible-voice-interfaces-2026) — 31% WER on Parkinson's / ALS / Down syndrome speech vs. 4% general population. Multimodal fallback, forgiving recognition, generous timing.
- [DARIA — Non-Verbal Voice Cues for Dysarthria](https://a11ybob.com/writing/reviews/69ca777aaef817d612151ec1) — Mapping /a/, /i/, /u/, humming to lights / news / weather / music, for people who can't produce clear words.

### 8. Security for builders + teams

- [Why Voice Assistants Need Stronger Controls Than Text Chatbots](https://nhimg.org/faq/why-do-voice-enabled-ai-assistants-need-stronger-controls-than-text-chatbots/) — OWASP Agentic AI Top 10: identity & privilege abuse, tool misuse, prompt injection via speech.
- [How to Govern Multimodal AI Systems That Accept Voice Input](https://nhimg.org/faq/how-should-security-teams-govern-multimodal-ai-systems-that-accept-voice-input/) — Treat voice as a distinct trust boundary, audio-layer screening + transcript-layer filtering, never let voice directly trigger privileged actions.
- [Observability for Production Voice AI](https://nhimg.org/faq/how-should-security-teams-implement-specialized-observability-for-production-voi/) — Structured logs: timestamps, confidence, policy decisions, exceptions, tool calls.
- [How to Investigate an AI Agent Incident](https://nirmata.com/2026/10/28/how-to-investigate-an-ai-agent-incident/) — Rebuild from uneditable records: tool calls, inputs/results, identity, order. Preserve, pause/revoke, investigate, remediate.

### 9. Vendor settings — the pages to actually open

- [Alexa: Require a Voice Code for Purchases](https://www.amazon.com/gp/help/customer/display.html?nodeId=GAA2RYUEDNT5ZSNK) — Alexa app → More → Settings → Account Settings → Voice Purchasing → Voice code ON, set 4-digit code.
- [Alexa / Google / HomePod Voice Recognition Setup](https://www.engadget.com/2279051/smart-speaker-misunderstands-you-how-to-fix/) — Alexa: More → Settings → Account Management → Your Profile → Voice ID. Google: Home app → Settings → Google Assistant → Voice Match. HomePod: Home app → More → Home Settings → your profile → Recognize My Voice.
- [How to Stop Accidental Voice Purchases](https://www.popsci.com/how-to-stop-amazon-alexa-buying-things-you-dont-want/) — The dollhouse incident, and the fix: confirmation code.
- [TV Anchor Says "Alexa, Order Me a Dollhouse"](https://www.theregister.com/on-prem/2017/01/07/tv-anchor-says-live-on-air-alexa-order-me-a-dollhouse-guess-what-happens-next/1158951) — Why TV can order for you, and why a purchase code matters.

### 10. How to use this library

| If you're... | Start with |
| --- | --- |
| **A homeowner** | Sections 9 + 6 (incident) + the setup checklist |
| **A parent / shared-household** | Sections 1 + 9 + the "likely + dangerous" sorted list |
| **A designer / PM** | Sections 2 (EDPB, FTC) + 6 (consent, dark patterns) + 7 (accessibility) |
| **A builder / security team** | Sections 2 (NIST), 4, 5, 8 |
| **A researcher / student** | Sections 3, 4, 5 — the original papers |
