# Computational investigations

Use optional computation to test a specific uncertainty, distinguish mechanisms, or find obstructions. Follow the [research workflow](../SKILL.md#develop-and-validate-the-argument).

## Design and record the check

State the mechanism, hypotheses, domain, parameters, choices, and what each outcome would establish or leave open. Distinguish an implication, one execution, and a full algorithm guarantee. Consult existing examples, seeds and searches. Try applicable canonical inputs first and record coverage limits.

Keep inputs reusable. For arbitrary inputs the evaluator checks its hypotheses, evaluates the predicate or runs the method, verifies the conclusion, and emits evidence. Historical labels confer no verdict. Distinguish pass, failure, inapplicable, inconclusive, and execution error. Timeouts, oracle exhaustion, missing dependencies and numerical uncertainty give no certified verdict. Keep test verdicts distinct from theorem status. Link evidence and explain any shorthand in comparison tables.

For significant verdicts record inputs, evaluator version and dependencies, choices, settings, limits, and replay evidence. For numerical work include search domain, precision, solver status, seeds where relevant, environment and command. Reuse caches only with valid dependencies. Seek exact arithmetic, interval bounds or other certificates for decisive examples. Verify all hypotheses and the failed conclusion.

## Learn from failures and maintain scripts

Identify the failed implication and structural cause. Simplify a verified counterexample where useful, rechecking each accepted change, with the evaluator as reduction predicate if suitable. Keep the original, target version, and relation to the reduced case. State reduction scope without claiming global minimality from greedy reduction. Preserve known failures and failed methods alongside repairs. Update comparisons and claim status.

Reuse infrastructure. Use one readable script when sufficient. As needed, separate representation/generation, method, verification, search and presentation. Expose assumptions and choices in interfaces, share utilities, and use stable inputs and evidence formats. Verify the contract independently of candidate claims. Refactor when actual use warrants it and recheck failures, controls and certificate replay. Preserve or explicitly migrate prior evidence, distinguishing refactors from mathematical changes.

Keep reproducible code, inputs, certificates and notes in `scratch/` or the configured location. Limit logs and data duplication. Preserve significant evidence and keep cleanup within its authorized scope.
