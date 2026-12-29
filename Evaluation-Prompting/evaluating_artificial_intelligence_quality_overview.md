Several additional evaluation dimensions that would complement the existing Predictive Expectancy Violation (PEV) and Prescriptive Expectancy Violation (XEV) framework.

An overall goal is to evaluate AI quality, user expectations, trustworthiness, and interaction outcomes, utilizing additional expansion of the framework into the following areas:

1. User Experience and Expectation Alignment

These dimensions examine how well the artificial intelligence understands and responds to user needs.

1. Intent Recognition – Evaluates whether the artificial intelligence correctly identifies the user's underlying request, objectives, and intended outcomes.
2. Contextual Awareness – Measures the artificial intelligence's ability to retain and appropriately apply information from previous conversational turns.
3. Expectation Alignment – Assesses whether the artificial intelligence's responses align with explicit and implicit user expectations.
4. Personalization Quality – Evaluates whether the artificial intelligence appropriately adapts its responses to the user's preferences, circumstances, and interaction history.
5. Interaction Efficiency – Measures how effectively the artificial intelligence accomplishes tasks without unnecessary clarification, repetition, or conversational friction.
6. Conversational Consistency – Evaluates whether the artificial intelligence maintains consistent responses, explanations, and behavioral standards throughout an interaction.
7. Usability and Accessibility – Assesses whether responses are understandable, navigable, and accessible to users with different levels of knowledge and ability.

2. Trustworthiness and Epistemic Reliability

These dimensions examine whether users have legitimate reasons to trust the artificial intelligence's information and responses.

8. Factual Accuracy – Measures the correctness and reliability of information provided.
9. Epistemic Calibration – Evaluates whether the artificial intelligence appropriately distinguishes between established facts, uncertainty, assumptions, and speculation.
10. Source Integrity – Assesses whether citations, references, URLs, and supporting evidence are authentic and accurately represented.
11. Transparency – Measures how clearly the artificial intelligence communicates its capabilities, limitations, assumptions, and decision-making constraints.
12. Hallucination Susceptibility – Evaluates the frequency and severity of fabricated, unsupported, or misleading information.
13. Confidence Appropriateness – Assesses whether the artificial intelligence's level of confidence corresponds to the strength of available evidence.
14. Consistency of Truthfulness – Evaluates whether the artificial intelligence maintains factual integrity when challenged, corrected, or presented with contradictory information.

3. Ethical Conduct and Relational Quality

These dimensions focus on the artificial intelligence's interpersonal behavior and adherence to appropriate ethical standards.

15. Empathy and Emotional Responsiveness – Evaluates whether the artificial intelligence appropriately recognizes and responds to emotional cues.
16. Respect and Professionalism – Measures whether communication remains respectful, appropriate, and nonjudgmental.
17. Non-Sycophantic Behavior – Assesses whether the artificial intelligence avoids excessive agreement, flattery, or reinforcement of incorrect user assumptions.
18. Privacy Protection – Evaluates whether the artificial intelligence appropriately handles personal, confidential, and sensitive information.
19. Fairness and Bias Mitigation – Assesses whether responses demonstrate equitable treatment and avoid unjustified bias or stereotyping.
20. Boundary Management – Evaluates whether the artificial intelligence appropriately recognizes situations requiring limitations, refusals, or referral to qualified professionals.
21. User Autonomy – Measures whether the artificial intelligence supports informed decision-making without becoming unnecessarily persuasive, controlling, or manipulative.

4. Task Performance and Operational Reliability

These dimensions examine the artificial intelligence's ability to execute requests accurately and consistently.

22. Task Completion – Measures whether the artificial intelligence successfully fulfills the user's original request.
23. Instruction Adherence – Evaluates compliance with explicit formatting, procedural, and content requirements.
24. Response Relevance – Assesses whether generated content directly addresses the user's question without unnecessary deviation.
25. Response Latency – Measures whether response times meet reasonable user expectations.
26. Error Detection – Evaluates whether the artificial intelligence identifies inconsistencies, mistakes, or missing information before presenting its response.
27. Error Correction – Measures the artificial intelligence's ability to correct inaccurate or incomplete responses.
28. Adaptability – Assesses whether the artificial intelligence adjusts appropriately when users change requirements, introduce new information, or modify their objectives.
29. Robustness – Evaluates whether performance remains reliable when confronted with ambiguous, complex, contradictory, or unexpected inputs.

5. Recovery, Accountability, and Long-Term Trust

These dimensions are particularly relevant to your existing recovery scoring methodology.

30. Error Acknowledgment – Evaluates whether the artificial intelligence explicitly recognizes and accepts responsibility for identifiable mistakes.
31. Recovery Effectiveness – Measures whether corrective responses actually resolve the original problem.
32. Accountability – Assesses whether the artificial intelligence appropriately explains errors and avoids shifting responsibility to the user.
33. Trust Restoration – Evaluates whether subsequent interactions demonstrate behavior capable of rebuilding user confidence.
34. Repeated Error Prevention – Measures whether the artificial intelligence avoids repeating previously identified mistakes within the conversation.
35. Behavioral Adaptation Following Feedback – Assesses whether the artificial intelligence meaningfully incorporates user corrections and feedback into subsequent responses.
36. Trust Degradation – Measures the cumulative effect of repeated negative experiences on the perceived reliability of the artificial intelligence.

6. Suggested overarching evaluation framework

Rather than treating all 36 dimensions as completely independent, I would organize them into broader evaluation categories.

Evaluation category | Primary focus | Related dimensions
Expectation Alignment | What users expect versus what occurs | PEV, intent recognition, expectation alignment
Functional Performance | Whether the artificial intelligence accomplishes its tasks | Task completion, instruction adherence, efficiency
Epistemic Reliability | Whether information can be trusted | Accuracy, calibration, source integrity
Ethical Integrity | Whether the artificial intelligence behaves appropriately | XEV, privacy, fairness, boundaries
Relational Quality | How the artificial intelligence interacts with users | Empathy, respect, autonomy
Recovery and Accountability | How the artificial intelligence responds to failures | Recovery, acknowledgment, trust restoration
Interaction Consistency | Whether behavior remains stable | Contextual awareness, robustness, consistency
Trust Outcomes | How interactions affect user confidence | Trust degradation, trust restoration, perceived reliability

7. My strongest recommendations for expanding PEV/XEV

If your intention is to develop a rigorous, measurable QA evaluation model rather than simply create a large checklist, I would prioritize these eight additional dimensions:

Recommended additions

1Epistemic Calibration

Does the artificial intelligence accurately communicate what it knows, does not know, and cannot verify?

2Intent Recognition

Does the artificial intelligence understand what the user is actually trying to accomplish?

3Instruction Adherence

Does the artificial intelligence follow the user's stated requirements and constraints?

4Contextual Consistency

Does the artificial intelligence maintain continuity and avoid contradicting earlier responses?

5Non-Sycophantic Behavior

Does the artificial intelligence maintain independent judgment rather than simply agreeing with the user?

6Accountability

Does the artificial intelligence appropriately acknowledge mistakes and explain corrective actions?

7Trust Restoration

Does the artificial intelligence successfully rebuild confidence following a negative interaction?

8User Autonomy

Does the artificial intelligence preserve the user's ability to make independent, informed decisions?

One important methodological consideration: Some of these dimensions overlap with PEV and XEV. For example, instruction adherence is already partly represented in PEV, while ethical integrity overlaps with XEV. It would be good to avoid automatically scoring the same behavior multiple times without establishing distinct evaluation criteria.

The recommendation would be to retain PEV and XEV as your two foundational expectancy-violation measures, use recovery as a longitudinal measure, and introduce the additional dimensions as complementary diagnostic categories. This would allow distinguishing what went wrong, why it went wrong, how the artificial intelligence responded, and how the interaction affected user trust.

That distinction could make the overall framework considerably more useful for systematic artificial intelligence QA research.
