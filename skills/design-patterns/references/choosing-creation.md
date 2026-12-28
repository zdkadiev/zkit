# What must be created together?

## Factory Method versus Abstract Factory

Ask what a new supplier must deliver, then try changing just one product.

- An established operation needs a fresh result sink, and each extension supplies a different sink. [Factory Method](factory-method.md) lets the operation decide **when** to create and use that one product. The classic hook is overridable. In Go or Rust an injected creator can serve the same purpose. A free function switching on a format is an ordinary factory.
- A session needs a reader, writer and index that agree on a format version. [Abstract Factory](abstract-factory.md) selects **which family** once and supplies its compatible members. Try a v2 reader with a v1 index. If that is valid and useful, bundling them may obstruct change. When mixing is invalid, keep selection together and prevent escape or validate compatibility. A factory with several methods alone offers no such guarantee.
- One family may implement each product operation as a factory method. Test adding another family, then adding a product required by every family. The second change exposes the cost of the shared contract.

If the question is how to complete a multi-step assembly, compare [Builder](builder.md). To start from an existing configured instance, compare [Prototype](prototype.md). If every call should see one instance, first try owning that value at startup and passing it down. Check the [Singleton](singleton.md) lifetime separately.

## Worked decision · adding a billing provider

**Before.** Validation, price calculation and invoice rendering each switch on provider. Inspect the last additions. Compare what each branch reads, rejects, returns and emits. Try running a new price rule with the existing validation and rendering. Changing three files proves little about compatibility.

| Evidence | Smallest useful change | What would overturn it |
|---|---|---|
| Only a rate, currency label or limit differs | Validate a configuration row at setup | A provider changes the algorithm or rounding point |
| Calculations differ but take the same inputs | Choose a [Strategy](strategy.md) function | Each calculation needs its own incompatible data model |
| Only the remote representation or errors differ | Translate at an [Adapter](adapter.md) | The provider cannot express a required guarantee |
| A validator, calculator and renderer are valid only as matched sets | Construct a checked family once | Products can be mixed independently |
| The order is fixed across providers and several steps really vary | Compose the steps under one [workflow](template-method.md) | Providers require different orders or commit points |

**Suppose the tests establish** that all providers reject negative quantities before pricing and render the same invoice. A charges 10 cents per unit, B charges 25 cents per started block of three. A rate alone cannot express the block rule, but a unit is a block of one. Use one formula, `ceil(quantity / blockSize) × blockCents`, with integer ceiling division. Validate positive block sizes and keep the existing overflow policy.

**After.** Resolve one row, validate, calculate and render only on success. Keep the existing error precedence. A and B use `(1, 10)` and `(3, 25)`. Add C at 60 cents per started five with just `(5, 60)` and tests. The table needs validation, but avoids two duplicated switches and separate code for equivalent arithmetic. A family would tie two unchanged operations to every addition. If a partner must supply its own calculation, [accept a pricing function](strategy.md) before growing a configuration language.

**Regression test.** Before extraction, capture the complete B invoice for four units, including 50 cents, and the absence of both pricing and rendering on a negative quantity. Replay after each move. Also check three units cost 25 cents and an unknown provider produces no invoice. Changing B to linear pricing or rendering before validation must fail.

GoF pp. 46–48, 52–55 and 166–168. Head First pp. 191–194 and 599–603. Shvets pp. 81–84 and 96–99.
