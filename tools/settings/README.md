# Settings: three layers

A **setting** is a named value a script or a check reads. A **rule** is something a check holds for every work of a shelf.
Each has one home, in the layer it belongs to, and `schema.json` declares it once with its reason.

| Layer | File | Holds |
|---|---|---|
| common | `common.json` | what every work shares: the library's order of genres (`library`), the numbers of audio timing (`audio`), a work setting every work has alike (`work`) |
| shelf | `shelves/<rule set>.json` | what every work of one kind shares |
| work | `tools/works/<work>/work.json` | the work's own |

**The nearest layer wins:** a work's value, else its shelf's, else the common one.

## A rule set

```
{"name": "Chalisa and Aarti",
 "settings": {},                         for every shelf of the set
 "replaceable": ["types"],               the settings a work may replace, saying why
 "shelves": {
  "hinduism/chalisa": {"settings": {"lang": "awa"}, "rules": {"title_form": "shri-name-chalisa", …}},
  "hinduism/aarti":   {"settings": {"types": {…}},  "rules": {"titled_by_opening_words": true, …}}}}
```

A shelf is the first two parts of a work's path. It follows the one rule set that lists it. **To move a shelf out of a
rule set**, move its entry under `shelves` into another rule set's file, or into a new file of its own; nothing else
names the set.

## A work

- It leaves out what its shelf already says (`settings.py` refuses a value said again).
- It may replace a shelf's value only for a setting the rule set marks `replaceable`, with its reason in
  `"reasons": {"<setting>": "<why>"}`.
- `python3 tools/settings/settings.py <work>` prints its settings as they end up, each with the layer it came from;
  with no work, it checks them all. `tools/works/export.py` writes a work's settings to the library in the schema's order.

## What the checks refuse

A setting or a rule `schema.json` does not declare; a value outside its list; a shelf in two rule sets or in none; a work
that repeats or replaces its shelf's value without leave or without a reason; an audio number without a name.

## Adding one

A new setting or rule: its entry in `schema.json` (kind, layers, the reason in the owner's words), its value in the layer
it belongs to, and the script or check that reads it through `settings.py`. A number or a shelf's name written inside a
script is a setting that has no home yet.

## Proof

`python3 tools/settings/prove.py` breaks each rule on purpose, in memory, and expects its check to refuse it. A written
rule leaves `docs/PLAYBOOK.md` only when it has a proof there that passes.
