# Which changes should travel together?

Martin, ch. 12 (PDF pp. 114–115), ch. 13 (PDF pp. 123–131), ch. 14 (PDF pp. 132–158), ch. 33 (PDF pp. 329–334) and ch. 34 (PDF pp. 344–359). Simon Brown wrote chapter 34.

Start by identifying what the team calls a component. Martin considers a unit of deployment. Brown also describes related functionality behind an interface inside one running application. A package, a published library and a process can have different boundaries. Draw the dependencies for the unit involved in the decision.

## Grouping a release

Look at a representative change from the perspective of both the maintainer and the consumer. Three principles pull the grouping in different directions.

| Principle | Question | Cost when taken too far |
|---|---|---|
| Reuse/Release Equivalence (REP) | Can users adopt a coherent, versioned capability and tell what changed? | Independently publishing every helper creates versions and compatibility work nobody needed. |
| Common Closure (CCP) | Which pieces must change together for the same reason? | A broad release can force every consumer to upgrade for a change that affects only one. |
| Common Reuse (CRP) | Which dependencies do consumers actually need together? | Splitting every occasionally unused function can scatter a single change across many releases. |

For a document reader, a new file format can change decoding and validation together. Keep those rules together if they must agree on every version. If adding a preview widget forces headless tools to pull in a UI toolkit, move the widget toward its actual caller. An internal module may suffice. Publish it separately only if consumers need that release choice.

Check the dependency graph and build inputs after the move. A folder rename can leave the toolkit in the headless build. Likewise, files changed in the same commit might share only a formatting pass. Ask which rule made both edits necessary.

## Find a cycle before prescribing a port

For the **Acyclic Dependencies Principle (ADP)**, draw `A → B` when A requires B to build. Keep runtime call order and data flow on separate diagrams if relevant. A request followed by a response does not imply a source cycle.

Suppose `scheduling → calendar → scheduling`. The calendar imports the scheduler to find its current time zone. Possible repairs depend on what the calendar actually needs.

- If the zone is already known, pass it as a value and remove the reverse import.
- If the calendar needs a changing capability, let it define a small operation and supply the implementation at assembly.
- If both sides implement one stable calendar convention, extract just that convention. A general `common` package can recreate the cycle.
- If the two parts cannot meaningfully change or be used separately, keep one cohesive module.

Build and test the intended independent side without the other implementation. Check the original behavior too. Moving an import to a runtime lookup can merely hide the dependency.

## Stability and extension

The **Stable Dependencies Principle (SDP)** favors dependencies toward components that are hard to change. A widely consumed contract can be expensive to revise even if it changes every week. That combination deserves attention. Look for an import from such a contract into a volatile provider.

The **Stable Abstractions Principle (SAP)** asks how clients can extend a hard-to-change component without rewriting it. A small contract can allow new implementations. A settled concrete value such as a unit of measure may need no extension at all. An unused abstraction has a cost even if its dependency graph looks tidy.

### Optional diagnostics

Use these only when the counts answer a question. State the component boundary, units and exclusions. For the class-based convention in figure 14.7, count distinct external client classes for fan-in and distinct external classes used for fan-out. The wording on PDF page 145 also describes counting internal users for fan-out. These conventions can disagree. Declare which you used before comparing results.

- Instability `I = fan-out / (fan-in + fan-out)`. With no edges, report I as undefined.
- Abstractness `A = (interfaces + abstract classes) / total types`, counting each type once. A is undefined for an empty set. Mapping Go packages or Rust traits to these counts requires an explicit convention.
- Normalized distance from the main sequence `D = |A + I - 1|`. D is undefined if either input is undefined.

With eight incoming and two outgoing dependencies and one abstract type out of five, `I = 0.2`, `A = 0.2` and `D = 0.6`. Investigate actual change history, unused dependencies and forced releases. These measures cannot show how often a contract changes or whether a new interface helps. Avoid turning a target distance into a CI gate.
