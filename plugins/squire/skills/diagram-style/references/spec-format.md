# Spec format

A spec is one JSON object. `scripts/spec_tool.py check` enforces every limit below, the node count and node label length as warnings and the rest as errors; `scripts/spec_tool.py mermaid` renders the same object as a Mermaid flowchart, and `scripts/spec_tool.py drawio` as a grid-placed draw.io skeleton.

| Field | Required | Rule |
| --- | --- | --- |
| `title` | no | At most 6 words. Used as the diagram name and the caption's lead. |
| `direction` | no | `LR` (default) or `TB`. One per figure. |
| `groups` | no | At most 4 objects of `id`, `label` (at most 3 words). Rendered as dashed containers. |
| `roles` | no | At most 4 entries of `role-name: colour`. Colour is one of `blue`, `green`, `orange`, `red`, `purple`, `yellow`, `grey`. Each role becomes a legend entry. |
| `nodes` | yes | At least 1 object, target at most 12, of `id`, `label` (target 1 to 4 words, no trailing punctuation), `type`, optional `group`, optional `role`, optional `icon` (a `search_shapes` query, route A only). |
| `edges` | no | Objects of `from`, `to`, optional `label` (at most 2 words). No self-loops, no duplicates. |

Ids are lowercase letters, digits and hyphens, unique across nodes and groups.

`type` is one of:

| Type | Meaning | Shape |
| --- | --- | --- |
| `process` | a step, service or function | rounded rectangle |
| `model` | a learned component | rounded rectangle, model colour role |
| `store` | a database, index, file set | cylinder |
| `data` | an artifact that flows | parallelogram |
| `decision` | a branch | rhombus |
| `external` | a system outside the boundary | dashed rectangle |
| `actor` | a person or client | circle |

## Example

`assets/example-retrieval.spec.json`:

```json
{
  "title": "Retrieval pipeline",
  "direction": "LR",
  "groups": [{"id": "offline", "label": "Offline"}, {"id": "online", "label": "Online"}],
  "roles": {"data": "blue", "service": "green", "model": "orange"},
  "nodes": [
    {"id": "corpus", "label": "Corpus", "type": "store", "group": "offline", "role": "data"},
    {"id": "embed", "label": "Embed", "type": "process", "group": "offline", "role": "service"},
    {"id": "index", "label": "Vector index", "type": "store", "group": "offline", "role": "data"},
    {"id": "query", "label": "Query", "type": "data", "group": "online", "role": "data"},
    {"id": "rerank", "label": "Cross-encoder rerank", "type": "model", "group": "online", "role": "model"},
    {"id": "context", "label": "Context", "type": "data", "group": "online", "role": "data"}
  ],
  "edges": [
    {"from": "corpus", "to": "embed"},
    {"from": "embed", "to": "index"},
    {"from": "index", "to": "rerank", "label": "top-k"},
    {"from": "query", "to": "rerank"},
    {"from": "rerank", "to": "context"}
  ]
}
```

## Writing the spec from a request

1. List every noun the user named. Each becomes a node, a group, or prose outside the figure.
2. Cut a node's label to the shortest name that still distinguishes it from its neighbours. "Nightly embedding job over the corpus" is `Embed`.
3. Assign a type by what the thing is, never by what it is called.
4. Assign a role only where colour carries a distinction the user cares about (owner, runtime, trust boundary). Three roles is the common case.
5. Drop an edge label unless two edges leaving one node would otherwise be ambiguous.
6. Over 12 nodes: pick the group boundary and make the overview figure first. Keep one larger figure only when the user asks for it, and name the warning.
