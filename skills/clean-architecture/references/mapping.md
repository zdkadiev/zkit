# Choosing what crosses a boundary

Hombergs, ch. 8 (pp. 70–76). See also ch. 4 (pp. 33–38) and ch. 11 (pp. 95–96) on operation-specific models and sharing.

Martin, ch. 16 (PDF pp. 182–183), ch. 20 (PDF pp. 224–225) and ch. 22 (PDF pp. 233–239).

Compare what each side believes a value means, who may set or see it, and how long it remains valid. Equal field names can hide differences in units, nullability, ownership or allowed transitions. Conversely, different package names alone give no reason to copy a value.

## When the authors favor different choices

Martin recommends protecting an inner rule from transport records, database rows and the evolution of request and response models. Hombergs allows sharing on simple paths. Test a plausible change in each direction. If renaming a wire field would force edits to the rule, or changing the entity would silently change a published response, isolate that representation. A shared, application-owned value that keeps the same meaning and permissions may need no copy.

For example, an adapter can translate a generated request into two ordinary arguments. The public function keeps its signature, existing callers keep working, and the rule can be tested without generated types. If the operation later needs to report several outcomes to different callers, consider an application-owned result. A [presenter](testing.md) can translate that result into a particular display.

## Four choices, made per boundary and operation

| Book term | Who translates | When the cost pays off | Failure to watch for |
|---|---|---|---|
| No mapping | Both sides use one representation | A stable, trusted lookup needs the same information with the same meaning | A new stored field silently becomes public, or storage constraints shape every caller |
| Two-way mapping | An adapter converts its own model to the inner model and back | Wire or database representations change independently | Boilerplate grows, conversions can lose information, and outer callers still depend on the inner model |
| Full mapping | Participants translate to explicit input and output types for each operation | Create and edit allow different fields, or callers must see only a subset of state | Duplicate types and conversions accumulate even for identical operations |
| One-way mapping | Models expose a shared read-only view of state. Each receiver builds its own model only when needed | Consumers need a common view while the owner retains mutation behavior | Conversion work is distributed and the shared view can grow to satisfy unrelated consumers |

Here **one-way** describes who converts. Data can still travel in both directions. A read-only view also needs to avoid leaking mutable references.

A query can return a shared projection while an edit accepts only explicitly writable fields. A narrow input protects against unauthorized updates. It does nothing by itself to prevent a serializer exposing private fields on output. Follow both directions through the actual decoder, storage update and encoder. Preserve fields the operation does not own.

## Rust example — three meanings behind two types

An existing wire contract uses omission to leave a time limit untouched and zero to remove it. Positive values set seconds up to 65,535. Storage represents an unlimited duration as absence. Converting the input directly to an optional stored duration would collapse two distinct commands. This original example gives the distinction a name at the boundary.

```rust
use std::num::{NonZeroU16, TryFromIntError};

#[derive(Debug, PartialEq)]
enum LimitChange {
    Keep,
    Remove,
    Set(NonZeroU16),
}

fn decode_limit(seconds: Option<u32>) -> Result<LimitChange, TryFromIntError> {
    let Some(value) = seconds else {
        return Ok(LimitChange::Keep);
    };
    Ok(match NonZeroU16::new(u16::try_from(value)?) {
        Some(limit) => LimitChange::Set(limit),
        None => LimitChange::Remove,
    })
}

#[test]
fn distinguishes_omission_removal_and_replacement() {
    assert_eq!(decode_limit(None), Ok(LimitChange::Keep));
    assert_eq!(decode_limit(Some(0)), Ok(LimitChange::Remove));
    assert_eq!(
        decode_limit(Some(65_535)),
        Ok(LimitChange::Set(NonZeroU16::MAX))
    );
    assert!(decode_limit(Some(65_536)).is_err());
}
```

Keep the wire convention and numeric conversion error in the adapter. The application can handle the three changes without knowing the encoding. Check that the real decoder preserves omission before it calls this function. If null is distinct as well, `Option<u32>` alone cannot carry all four meanings. No conversion framework or extra read model follows from this one write-side difference.
