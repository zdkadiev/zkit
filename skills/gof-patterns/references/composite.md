# Composite · Компоновщик

GoF pp. 198–200 · Head First pp. 385–387 · Shvets pp. 183–187

**Evidence.** A playlist can contain tracks or other playlists to arbitrary depth. Several callers independently distinguish the two and disagree about empty groups or repeated tracks. The same operation, playback here, makes sense for both.

**Collaboration.** A leaf emits one track. A group delegates to each child under a declared traversal order. Callers need only the common operation. Keep group-only editing operations off leaves. Decide whether repeated references count per occurrence or per identity. A shared mutable child can make changes visible in several parents. Guard cycles and depth when accepting external graphs.

**Simplify when** nesting is absent or bounded to one layer. Keep a slice, or flatten at import if group identity has no future use. [Iterator](iterator.md) moves traversal into a cursor. [Visitor](visitor.md) separates many operations from a stable set of node kinds. A common interface that makes callers downcast every child has lost its value.

**Refactor.** Capture playback order for a nested group, an empty group and a repeated track. Introduce the common operation on a leaf, then wrap one group and delegate recursively. Compare the output before switching other callers. The examples assume finite, acyclic inputs and count each occurrence.

```go
package playlist

import (
	"slices"
	"testing"
)

type playable interface{ play(func(string)) }
type track string
type group []playable

func (t track) play(emit func(string)) { emit(string(t)) }
func (g group) play(emit func(string)) {
	for _, child := range g {
		child.play(emit)
	}
}

func TestPlayback(t *testing.T) {
	intro := track("intro")
	album := group{intro, group{group{}, track("song")}, intro}
	var got []string
	album.play(func(name string) { got = append(got, name) })
	if !slices.Equal(got, []string{"intro", "song", "intro"}) {
		t.Fatal(got)
	}
}
```

```rust
enum Item<'a> {
    Track(&'a str),
    Group(Vec<Item<'a>>),
}

impl<'a> Item<'a> {
    fn play(&self, emit: &mut impl FnMut(&'a str)) {
        match self {
            Self::Track(name) => emit(name),
            Self::Group(items) => {
                for item in items {
                    item.play(emit);
                }
            }
        }
    }
}

#[test]
fn playback() {
    use Item::*;
    let album = Group(vec![
        Track("intro"),
        Group(vec![Group(vec![]), Track("song")]),
        Track("intro"),
    ]);
    let mut got = Vec::new();
    album.play(&mut |name| got.push(name));
    assert_eq!(got, ["intro", "song", "intro"]);
}
```
