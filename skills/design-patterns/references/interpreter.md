# Interpreter · Интерпретатор

GoF pp. 289–292 · Head First pp. 625–626

**Evidence.** Users compose saved filters from a small stable vocabulary. New filters combine existing terms in different groupings. Adding a dedicated function for each combination is the source of repeated edits.

**Collaboration.** Define the grammar and meaning of each expression. Here `rule = tag | all(rule, rule) | not(rule)`. A terminal reads one tag from the current input. Composite nodes recursively evaluate their children in the same context. The same tree can run over different inputs. Evaluation and parsing are separate. The examples start with a trusted, bounded syntax tree. For textual input, reject malformed syntax and limit size, nesting and evaluation work.

**Simplify when** the only rule is a list of required tags. A set lookup or predicate is enough. [Composite](composite.md) describes the tree and [Visitor](visitor.md) can add independent operations over it. If the language outgrows a small grammar or execution dominates, evaluate an existing parser or query engine. Retire a custom language only after accounting for saved expressions.

**Refactor.** Freeze old outcomes, including absent tags and negation. Introduce terminals first, then one combination at a time. Translate a saved filter and compare both evaluators on the same inputs. Test a nested expression that a flat conjunction would misread. Interpreter is absent from the 22-pattern Shvets edition.

```go
package filter

import "testing"

type tags map[string]bool
type rule interface{ matches(tags) bool }

type tag string

func (k tag) matches(t tags) bool { return t[string(k)] }

type all struct{ left, right rule }

func (a all) matches(t tags) bool { return a.left.matches(t) && a.right.matches(t) }

type not struct{ child rule }

func (n not) matches(t tags) bool { return !n.child.matches(t) }

func TestSavedFilter(t *testing.T) {
	visible := all{tag("public"), not{tag("hidden")}}
	if !visible.matches(tags{"public": true}) {
		t.Fatal("visible tag")
	}
	if visible.matches(tags{}) || visible.matches(tags{"public": true, "hidden": true}) {
		t.Fatal("leaked")
	}
}
```

```rust
enum Rule {
    Tag(&'static str),
    All(Box<Rule>, Box<Rule>),
    Not(Box<Rule>),
}

impl Rule {
    fn matches(&self, tags: &[&str]) -> bool {
        match self {
            Self::Tag(name) => tags.contains(name),
            Self::All(a, b) => a.matches(tags) && b.matches(tags),
            Self::Not(child) => !child.matches(tags),
        }
    }
}

#[test]
fn saved_filter() {
    use Rule::*;
    let visible = All(
        Box::new(Tag("public")),
        Box::new(Not(Box::new(Tag("hidden")))),
    );
    assert!(visible.matches(&["public"]));
    assert!(!visible.matches(&[]));
    assert!(!visible.matches(&["public", "hidden"]));
}
```
