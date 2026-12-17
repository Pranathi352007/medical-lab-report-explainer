# Failure-to-Fix Report

> Submission evidence requirement: complete this report using an issue that was actually observed in a LabWise run and then fixed. Do not invent a failure, a trace, or a before/after result. Replace every bracketed prompt below before final submission.

## 1. Failure observed

- **Feature/stage:** [Name the actual stage: PDF extraction, parameter matching, reference classification, retrieval, generation, safety, or UI.]
- **Test input (de-identified):** [Describe the test input without including patient-identifiable information.]
- **Observed behaviour:** [What actually happened?]

## 2. Expected behaviour

[Describe what LabWise should have done for this test.]

## 3. Root cause

[Explain the cause after inspecting the code/logs/trace. Distinguish a confirmed cause from a hypothesis.]

## 4. Fix implemented

- **File(s) changed:** [Paths]
- **Change:** [Describe the actual code/configuration change.]
- **Why this addresses the cause:** [Explanation]

## 5. Before-and-after verification

| Check | Before fix | After fix |
|---|---|---|
| Reproduction test | [Actual result] | [Actual result] |
| Related regression test | [Actual result] | [Actual result] |
| Langfuse trace | [Trace ID/screenshot or not available] | [Trace ID/screenshot or not available] |

## 6. Evaluation evidence

- Command/test run: [Exact command]
- Test cases: [Number]
- Passed: [Number]
- Failed: [Number]
- Result file: [Path]
- What this evaluation measures: [State the narrow scope; do not overclaim.]

## 7. Evidence files

- Before-fix screenshot/trace: [Add file or link]
- After-fix screenshot/trace: [Add file or link]
- Relevant evaluation output: [Add file or link]

## 8. Learning

[Briefly explain what was learned and what limitation remains.]
