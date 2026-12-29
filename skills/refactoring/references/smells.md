# Diagnose before changing

Fowler and Beck, ch. 3, pp. 93–108. The index on pp. 437–438 suggests starting points. The checks and extra alternatives below are adaptations. In the entry for inappropriate intimacy, use p. 369 for replacing inheritance with delegation. Page 176 describes hiding a delegate.

Trace the cost of one plausible change and one reason to keep the current design. Follow the first candidate that resolves the demonstrated problem.

## Duplicated Code · Дублируемый код (p. 94)

Change one rounding rule. Must the other always change too? Share the calculation if yes, retain separate policies for tax and display if no.

[Extract Method](catalog/extract-method.md) · [Extract Class](catalog/extract-class.md) · [Pull Up Method](catalog/pull-up-method.md) · [Form Template Method](catalog/form-template-method.md)

## Long Method · Длинный метод (p. 94)

Can a maintainer isolate the validation without tracing writes through rendering? Name a coherent span. Keep a linear parser together if splitting would scatter cursor state.

[Extract Method](catalog/extract-method.md) · [Replace Temp with Query](catalog/replace-temp-with-query.md) · [Replace Method with Method Object](catalog/replace-method-with-method-object.md) · [Decompose Conditional](catalog/decompose-conditional.md)

## Large Class · Большой класс (p. 96)

Group fields by methods and owners that change them together. Split independent contact details before touching a tightly coupled balance invariant.

[Extract Class](catalog/extract-class.md) · [Extract Subclass](catalog/extract-subclass.md) · [Extract Interface](catalog/extract-interface.md) · [Replace Data Value with Object](catalog/replace-data-value-with-object.md)

## Long Parameter List · Длинный список параметров (p. 97)

Does every caller pass the same pair of endpoints? Give it a range. Keep independent dependencies explicit when passing a whole request would entangle layers.

[Replace Parameter with Method](catalog/replace-parameter-with-method.md) · [Introduce Parameter Object](catalog/introduce-parameter-object.md) · [Preserve Whole Object](catalog/preserve-whole-object.md)

## Divergent Change · Расходящиеся изменения (p. 98)

One module changes for storage and pricing. Trace each actor’s change and separate the directions. A single coordinated schema transition proves little.

[Extract Class](catalog/extract-class.md) · [Separate Domain from Presentation](catalog/separate-domain-from-presentation.md)

## Shotgun Surgery · Стрельба дробью (p. 98)

One price change requires edits in unrelated screens. Move that decision home. Cross-cutting generated outputs may already have one source.

[Move Method](catalog/move-method.md) · [Move Field](catalog/move-field.md) · [Inline Class](catalog/inline-class.md)

## Feature Envy · Завистливые функции (p. 99)

A calculation reads many parcel fields. Move the rule if the parcel owns it. A presenter legitimately reads the same fields for formatting.

[Move Method](catalog/move-method.md) · [Move Field](catalog/move-field.md) · [Extract Method](catalog/extract-method.md)

## Data Clumps · Группы данных (p. 99)

Remove one endpoint mentally. Does the group lose meaning? Give the interval behavior. Fields that merely travel in one request may remain independent.

[Extract Class](catalog/extract-class.md) · [Introduce Parameter Object](catalog/introduce-parameter-object.md) · [Preserve Whole Object](catalog/preserve-whole-object.md)

## Primitive Obsession · Одержимость примитивами (p. 100)

Are seconds and milliseconds interchangeable by accident? Introduce a unit or constrained code at the conversion boundary. Keep transparent wire primitives there.

[Replace Data Value with Object](catalog/replace-data-value-with-object.md) · [Extract Class](catalog/extract-class.md) · [Introduce Parameter Object](catalog/introduce-parameter-object.md) · [Replace Array with Object](catalog/replace-array-with-object.md) · [Replace Type Code with Class](catalog/replace-type-code-with-class.md) · [Replace Type Code with Subclasses](catalog/replace-type-code-with-subclasses.md) · [Replace Type Code with State or Strategy](catalog/replace-type-code-with-state-or-strategy.md)

## Switch Statements · Инструкции switch (p. 101)

Does one new variant require coordinated switches in several operations? Move behavior to variants. A single exhaustive match for a closed enum can be clearer.

[Replace Conditional with Polymorphism](catalog/replace-conditional-with-polymorphism.md) · [Replace Type Code with Subclasses](catalog/replace-type-code-with-subclasses.md) · [Replace Type Code with State or Strategy](catalog/replace-type-code-with-state-or-strategy.md) · [Replace Parameter with Explicit Methods](catalog/replace-parameter-with-explicit-methods.md) · [Introduce Null Object](catalog/introduce-null-object.md)

## Parallel Inheritance Hierarchies · Параллельные иерархии (p. 102)

Do new exporters require corresponding formatter subclasses? Move behavior or compose independent dimensions. Preserve independently evolving protocols.

[Move Method](catalog/move-method.md) · [Move Field](catalog/move-field.md) · [Tease Apart Inheritance](catalog/tease-apart-inheritance.md)

## Lazy Class · Ленивый класс (p. 102)

After a migration does a wrapper still enforce units, compatibility, ownership or test isolation? Absorb it only if none would disappear.

[Inline Class](catalog/inline-class.md) · [Collapse Hierarchy](catalog/collapse-hierarchy.md)

## Speculative Generality · Теоретическая общность (p. 102)

Locate a real second policy, extension or consumer for each hook. Remove unused variation after checking plug-ins and tests that depend on the seam.

[Collapse Hierarchy](catalog/collapse-hierarchy.md) · [Inline Class](catalog/inline-class.md) · [Remove Parameter](catalog/remove-parameter.md) · [Rename Method](catalog/rename-method.md)

## Temporary Field · Временное поле (p. 103)

Does a total make sense only during one run? Move it to invocation-local state. Distinguish genuinely missing business data from computation scratch space.

[Extract Class](catalog/extract-class.md) · [Replace Method with Method Object](catalog/replace-method-with-method-object.md) · [Introduce Null Object](catalog/introduce-null-object.md)

## Message Chains · Цепочки сообщений (p. 103)

Does a caller know how a queue stores its capacity? Hide that traversal or move the calculation. A fluent builder may express deliberate sequencing.

[Hide Delegate](catalog/hide-delegate.md) · [Move Method](catalog/move-method.md)

## Middle Man · Посредник (p. 104)

Trace one forwarded failure. Remove forwarding when the layer contributes no translation, access decision, scheduling or compatibility guarantee.

[Remove Middle Man](catalog/remove-middle-man.md) · [Inline Method](catalog/inline-method.md) · [Replace Delegation with Inheritance](catalog/replace-delegation-with-inheritance.md)

## Inappropriate Intimacy · Неуместная близость (p. 104)

Who repairs the reverse link on reassignment? Give one owner authority and reduce cross-writes. A deliberate local collaboration may be cohesive.

[Move Method](catalog/move-method.md) · [Move Field](catalog/move-field.md) · [Change Bidirectional Association to Unidirectional](catalog/change-bidirectional-association-to-unidirectional.md) · [Replace Inheritance with Delegation](catalog/replace-inheritance-with-delegation.md) · [Hide Delegate](catalog/hide-delegate.md)

## Alternative Classes with Different Interfaces · Альтернативные классы с разными интерфейсами (p. 105)

Run the same input and failure through both. Align names only after checking units, absence and error semantics. Different guarantees need adapters.

[Rename Method](catalog/rename-method.md) · [Move Method](catalog/move-method.md) · [Extract Interface](catalog/extract-interface.md)

## Incomplete Library Class · Неполный библиотечный класс (p. 105)

Check the current library for the missing operation. Add one local helper for a query, a wrapper for a family. Avoid maintaining a fork for convenience.

[Introduce Foreign Method](catalog/introduce-foreign-method.md) · [Introduce Local Extension](catalog/introduce-local-extension.md)

## Data Class · Класс данных (p. 106)

Find clients repeating checks before mutating this record. Move those checks with the write. A boundary DTO may correctly contain no policy.

[Move Method](catalog/move-method.md) · [Encapsulate Field](catalog/encapsulate-field.md) · [Encapsulate Collection](catalog/encapsulate-collection.md)

## Refused Bequest · Отказ от наследства (p. 106)

Can a subtype honor every operation promised to callers? Move an irrelevant operation down or restrict the contract. Unused inherited implementation alone is weak evidence.

[Replace Inheritance with Delegation](catalog/replace-inheritance-with-delegation.md) · [Push Down Method](catalog/push-down-method.md) · [Push Down Field](catalog/push-down-field.md)

## Comments · Комментарии (p. 107)

Does the comment translate an opaque expression or preserve reasoning absent from code? Name the expression, retain the rationale and test assumptions.

[Extract Method](catalog/extract-method.md) · [Introduce Assertion](catalog/introduce-assertion.md) · [Introduce Explaining Variable](catalog/introduce-explaining-variable.md)
