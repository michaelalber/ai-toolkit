# Domain mode — design

Load this when the user wants to model a domain: name its language, draw bounded contexts,
find aggregates and their invariants, or map how contexts relate. Grounding: Evans, *Domain-Driven
Design* (`search_knowledge(query, collection="patterns")`, e.g. "aggregate invariants consistency
boundary", "context map anticorruption layer"). Cite the source path when a rule comes from it.

## Rules

1. **Words come from the business.** A term enters the table in the domain expert's words, with
   one sentence of meaning. Ask; never invent a term to fill a gap. Two meanings for one word means
   two contexts, or one wrong row.
2. **A bounded context is where one model applies.** Each term has one meaning inside its
   context; the same word in another context is a different concept and gets its own row.
3. **An aggregate is a consistency boundary.** Its invariants hold at the end of every
   transaction; it is changed only through its root, and outside code holds a reference to the
   root only. Rules that span aggregates are eventually consistent (events, batch), never assumed
   to hold at every instant (Evans ch. 6).
4. **Keep aggregates small.** Put two objects in one aggregate only when an invariant ties them
   (Evans' purchase-order example: PO and line items yes, the part's price no).
5. **Name every relationship between contexts** on the context map: shared kernel,
   customer/supplier, conformist, anticorruption layer, separate ways, open host service /
   published language. A legacy or external model reaches ours only through an anticorruption
   layer (Evans ch. 14).

## Workflow

```
LANGUAGE   Interview: nouns and verbs the business uses, one question at a time. Fill the
           terms table. Stop and ask on any word with two meanings.
CONTEXTS   Group terms by where their meaning holds. Name each context and what it owns
           (the data it is the source of truth for).
AGGREGATES Per context: list invariants ("must always be true"), then draw the smallest
           boundary that keeps each one transactional. Name the root.
MAP        One row per pair of contexts that talk; name the relationship and who is upstream.
REVIEW     Read the tables back; the human approves or redirects. Record lasting decisions
           (e.g. a context split) with decisions mode (references/decision-journal.md).
```

Size the work to the domain: a few rows for a simple one. Code may be read to find existing
names (cite `file:line`), but this mode writes no code.

## Output

The same tables the QRSPI greenfield spec phase (`architecture.md`) and the QRSPI spec
(`spec.md`) use, so a model made here can be pasted into either:

```markdown
## Domain language
| Term | Meaning | Bounded context |
|------|---------|-----------------|
| [term] | [one sentence, in the business's words] | [context name] |

Invariants: [rules that must always hold, e.g. "a booking never overlaps another for the same room"]

| Bounded context | Owns | Relationship to other contexts | Container |
|-----------------|------|--------------------------------|-----------|
| [name] | [terms / data it is the source of truth for] | [upstream of X / shared kernel with Y / anti-corruption layer to Z] | [deployable unit, if known] |

## Aggregates
| Aggregate (root) | Context | Members | Invariants it enforces |
|------------------|---------|---------|------------------------|
| [Root] | [context] | [entities / value objects inside] | [rule] |
```
