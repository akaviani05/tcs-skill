# Writing mathematics and theoretical computer science

Read the sections relevant to the deliverable. See [Writing principles](writing-principles.md) only to examine or revise the rationale.

## Scope and reader

Default to a mathematically mature TCS reader with standard undergraduate background and no familiarity with this paper's specialized tools. Adapt to the actual audience. At each passage the reader should know the objects, goal, claim status, and how the passage advances the argument.

Match the intervention to the task. Draft from supplied mathematics, review for mathematical and expository problems, and preserve claims, assumptions, notation and strategy in expository revisions. For a local edit, check nearby context and affected interfaces. For shortening, remove repetition, peripheral material and dispensable derivations before conceptual connections. Flag mathematical repairs separately and justify them. Preserve strong passages. Derive motivation from the actual argument and keep credit, history, novelty and proof status accurate.

Before substantial drafting, identify the main theorem, hypotheses, parameters, prior-work comparison, obstacles, mechanism, and proof obligations. Plan the result hierarchy, exact proof dependencies, reader's path, choices to motivate and details to defer. Include planning material only where it helps the reader.

## Architecture and paper components

Introduce milestones early. Organize around goals, obstacles, needed properties, constructions, guarantees and applications as appropriate. Explain both what each significant choice accomplishes and what suggests it, such as a failed direct attempt, a symmetry, a special case, or the inequalities needed for the final bound. Present the reasoning without attributing an invented discovery history. Give the decisive insight space according to its role, including when it sits inside a technical calculation.

Teaching order can differ from proof order. State the needed guarantee before using a deferred result, mark where it is proved, and check for circularity. Supply definitions and hypotheses needed at the point of inference. Put reusable conventions near the start once their roles are clear and local machinery close to use. At major transitions identify the milestone reached, the exported facts, and the next obligation. Use section titles and roadmaps that expose goals and dependencies.

| Component | Reader's task |
| --- | --- |
| Title | Identify the subject and distinctive contribution. |
| Abstract | Identify the problem, main guarantee, consequential conditions and significance independently of the body. Explain abbreviations, avoid internal references and body-only notation, and follow venue length and citation rules. |
| Introduction | Understand why this question matters, the main result early, and how it advances prior work. If needed, state an exact special case or a scoped summary pointing to the general result. Make model, restrictions, parameters and guarantee clear. Use genuine mathematical significance or supported applications. |
| Technical overview | Reconstruct the approach and why it works. |
| Preliminaries | Find shared definitions, conventions, and precise contracts for imported tools. |
| Technical sections | Verify the full argument, organized by obligations. |
| Discussion or conclusion | Learn consequences, limits or questions that build on the argument. Include if useful or required. |
| Appendices | Find deferred proofs or supplementary material through exact pointers. Keep contracts, applicability and core insights in the main text. |

Combine components where useful and give each repetition a distinct purpose. Compare related work under comparable models, hypotheses and regimes, including tradeoffs and limitations. Organize extensive comparisons by problem or approach. Introduce background before it is needed and defer comparisons that require understanding the method. Distinguish borrowed tools, adaptations, new combinations and new ideas. Cite original work for credit and accessible expositions as useful. Locate precise imported statements and flag limits on verification and novelty.

## Technical overview

For substantial unrestricted papers, budget about **one sixth to one quarter of the main exposition**, including the overview and excluding references and appendices. Measure consistently in words or comparable pages. For supervisor reports use the [shorter opening overview](../PREFERENCES.md#reports). Adjust for short notes, local tasks and venue limits. Keep the chain of ideas under space pressure and expand in a full version when in scope.

Once the reader has the problem and essential context, start with the approach or a concrete subgoal. Define specialized objects precisely before reasoning with them, including domains, conditions, quantifiers and consequential parameter restrictions. Use an interpretation or example to clarify the definition. A simpler setting needs its own exact definitions and a clear account of what changes in the general case. State which obstacle remains or disappears and how the full argument addresses it. Label heuristics and analogies.

Cover the full chain in the order the argument needs:

1. State the target, natural or known baseline, and its precise obstacle or loss. Scope any limitation.
2. Explain the new idea and what suggests it. Specify the state and a general step or transformation.
3. Give contracts for the central ingredients: inputs, hypotheses, outputs, costs and losses. Explain applicability and expose any decisive insight even if its proof is deferred.
4. Compose the contracts. Explain the source of the quantitative improvement, including any decisive factors or compatibility conditions.
5. Close the argument with termination and final correctness, the decisive implication or contradiction, or transfer back through the reduction.
6. Identify what the proofs still verify, which steps need further ideas, and how important extensions or other result branches differ. Unify branches where the mathematics warrants it and allocate detail by contribution.

Read the overview independently with the problem and declared background. Check that the reader can explain the mechanism and recover the guarantee without hidden definitions, unstated interfaces or later proofs. Defer routine derivations while retaining the connections.

Compare the opening with the clearest short explanation already available, especially one the reader endorsed. If necessary, first explain the result as you would in a short conversation. Did the draft bury the key move, drop a decisive formula or lose the reason for a choice? Restore that reasoning before polishing. Use examples to answer a question the argument raises.

## Definitions and theorem interfaces

Explain unfamiliar definitions by the need they serve. State type, domain and conditions, explain consequential clauses, and prove existence or additional properties when needed. Use boundary cases and nonexamples to clarify, and group long sets of conditions by function. Name a package only if it helps the argument.

Define symbols before mathematical use and keep scope and meanings stable. Distinguish object and encoding, function and value, random variable and realization. Keep local notation local. Use stable terms for technical concepts and recall distant facts where useful.

Make the order of quantifiers and allowed dependencies explicit. State parameter ranges, asymptotic variables, uniformity, hidden constants and representation costs when consequential. Specify deterministic, promised, expected or probability-qualified guarantees. For example, a bound for each fixed $d$ can hide a constant depending on $d$ unless uniformity is stated.

For each substantial lemma or theorem, ensure the surrounding text gives the obligation, object roles, needed guarantee, intuition, and intended use. Existing context may suffice. Keep motivation outside the formal statement. Put hypotheses before conclusions and expose exceptions, dependencies and costs. Separate guarantees when their hypotheses differ and keep simultaneous guarantees clear. At application map the objects, check the hypotheses and derive the local consequence.

Extract lemmas for reusable arguments, milestones and proofs that interrupt the main line. Keep simple one-use observations inline. Hide a disposable intermediate object inside a direct implication, or split independent mechanisms when useful. Verify every use when changing hypotheses or granularity. Generalize where it captures the mechanism or serves an application.

## Proofs

State the theorem before its proof. For nontrivial proofs explain the organizing idea and subgoals. Mark backward planning, forward deductions, sketches and open obligations. Track fixed objects, temporary assumptions, witnesses and proved facts. Explain significant choices, nonstandard inferences and important equations, compressing recoverable algebra. Justify symmetry behind a normalization and identify substitutions and changed hypotheses when reusing an argument. Use checkpoints and local claims when they help someone inspect a long proof.

| Method | Check |
| --- | --- |
| Induction or recursion | Exact assertion, base cases, well-founded measure, valid smaller instances, sufficient hypothesis. |
| Cases | Exhaustiveness, equality and boundaries, and the conclusion from each branch. |
| Contradiction or extremality | Negated target, existence of extremal object, and the precise contradiction. |
| Construction or exchange | Existence, legality, preserved properties, improvement and final guarantee. |
| Reduction or lower bound | Direction, valid target instance, witness correspondence, parameters and resources. For lower bounds give model, resources, allowed error, quantifiers, hard family or distribution and the argument for every permitted algorithm. |
| Probability | Space, conditioning, dependencies, applicability of bounds and actual event. |
| Limits and analysis | Domains, convergence, valid interchanges and needed uniformity. |

Check the premises and shared parameters across components. Finish by deriving the stated conclusion, including choices or conversions. Supply missing exposition when the argument exists and mark missing mathematics where it occurs.

## Algorithms and resource analysis

State inputs, representation, promises, outputs, model and guarantee. Explain the strategy and obstacle before full pseudocode. Use prose for reasons and pseudocode for precise control flow. Specify state, initialization, a general iteration or recursive step, consequential tie-breaking and randomness, stopping and return. Give subroutine contracts and costs. An existence proof leaves implementation and its cost to establish.

For iteration, check initialization, the invariant and when it holds, availability and legality of updates, preservation, progress, termination and valid output. Give the potential range and a bound on iterations through a decrement or well-founded argument. Show that stopping certifies the required guarantee. Account for reconstruction, rounding or decoding and its quality loss. For dynamic programs give state meaning, recurrence, coverage, evaluation order, base values and extraction. For approximation justify comparison with the optimum and the direction of loss.

Derive costs for the same execution and assumptions, including preprocessing, calls, updates and extraction. State size measures and relevant bit lengths, precision, data structures, oracle queries and representation growth. Include recurrence base cases and significant terms. Distinguish worst-case, expected, amortized and probability-qualified costs. Explain amortized charging, including endpoint potentials. Verify that all parameter inequalities admit a simultaneous choice.

For randomized algorithms specify randomness, relevant input or adversary model, conditioning and dependencies. Derive total failure from local events and the count of opportunities. State probabilities for correctness and cost separately, justify any conversion from expectation, and specify the size parameter and exponent for high probability when they matter.

## Prose, displays and LaTeX

Give each paragraph one clear purpose. Anchor its opening in known context and use its end to deliver the point or create the next need. Use transitions to express mathematical relationships. Prefer clear referents, direct verbs and precise language. Unpack nested conditions when helpful. Choose active or passive voice by what needs emphasis. Repeat for interpretation, a distant use or a milestone recap. Identify changed conditions in parallel statements.

Integrate displays into sentences, punctuate them, explain their significance and align multi-step derivations. Use labels for referenced material. Use figures and tables when they expose structure or comparisons, with informative captions, defined labels and distinctions visible without color. Justify any inference that relies on a diagram.

Follow the [template rule](../SKILL.md#start-here) and [production guide](reports-and-records.md#production). Preserve supplied originals. For edits start with the manuscript's preamble and preserve macros, notation, labels and conventions. Avoid unnecessary dependencies; keep shared template packages intact. Add bibliography data for actual citations. Record consequential build adaptations. Use `$...$` inline, `$$...$$` for Markdown displays where supported, and in LaTeX use `\[...\]`, `equation` or `align`. Use semantic labels, theorem and proof environments, and `\Cref` where supported. Address overlength in the exposition. When changing LaTeX and a build is available, compile and check references, citations and layout.

## Revision and calibration

For substantial work revise in order: claims and interfaces, architecture and motivation, overview and proofs, definitions and notation, then prose and layout. Check that abstract, introduction, overview, theorems, pseudocode and proofs agree. Check contribution, reader path, hierarchy, formal closure and all composed parameters and bounds. For reviews rank issues by consequence and propose concrete repairs, distinguishing errors, suspected gaps and style. Use reader feedback to locate the underlying confusion and check other passages when feedback identifies a recurring problem.

- **Lemma setup.** A single local change can violate boundary constraints. The lemma supplies a coordinated feasible improvement for every nonterminal state. Claim an efficient update only after bounding how it is found and applied.
- **Overview by example.** Seek a largest set of vertex-disjoint edges in a finite simple bipartite graph $G=(L\cup R,E)$. In the graph with edges $a_1b_1,a_1b_2,a_2b_1$, choosing $a_1b_1$ blocks the other two, so allow earlier choices to be replaced. An augmenting path is a simple path with unmatched endpoints whose edges alternate outside and inside the current matching $M$, starting and ending outside it. Flipping matches both endpoints, keeps each internal vertex matched once and gains one edge. The symmetric difference of $M$ with any larger matching $N$ decomposes into alternating paths and cycles. Cycles have equal counts, so some path has more $N$-edges than $M$-edges. Its endpoints are unmatched by $M$, so absence of an augmenting path certifies optimality. Start with the empty matching. Orient edges outside $M$ from $L$ to $R$ and those in $M$ from $R$ to $L$. Search from unmatched left vertices to unmatched right vertices and flip each path found. With adjacency lists a search and flip cost $O(n+m)$ for $n=|L|+|R|$ and $m=|E|$. At most $k=\min(|L|,|R|)$ flips and one failed search give $O((k+1)(n+m))$ time on nonempty input. The symmetric difference explains why local repairs suffice. Directed search implements the repair.
- **Error composition.** If $E_0=0$ and $E_{t+1}\le E_t+\varepsilon/r$ for at most $r\ge 1$ updates, summing gives $E_t\le\varepsilon$. Multiplicative errors or an unbounded update count need their own argument.
- **Termination.** Strict decrease of a nonnegative real potential alone permits an infinite sequence. A nonnegative integer potential decreasing by at least one bounds iterations by its initial value. For a real potential provide a suitable decrement, stopping threshold with progress bound, or other well-founded argument, and justify the claimed complexity.
