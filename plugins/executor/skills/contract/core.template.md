---
status: draft
goal: One line saying what this plan delivers.
cards: []
needs: []
---

# Word count tool: core plan

The vision is `01 Vision.md`. This file holds what no single subplan owns: the decisions every subplan follows, the crossings between subplans, and their order.

## Subplans

| Subplan | Owns | Builds after |
| --- | --- | --- |
| `cli` | The command line, its flags and exit codes | nothing |
| `report` | The HTML summary | `cli` |

## Crossings

Name each thing two subplans share. A subplan builds against this table while its siblings are still drafts, so change a row after a subplan is `building` only through a new checkpoint below.

| Crossing | Between | Contract |
| --- | --- | --- |
| The count record | `cli` and `report` | A JSON object with `words` and `lines`, both integers |

## Decisions

| Decision | Choice | Why |
| -------- | ------ | --- |
| Language | Python 3.11, stdlib only | No install step for users |

## Checkpoints

Work that belongs to no single subplan. Checkpoint numbers are scoped to this file.

#### Checkpoint 1: the shared count record

**Inputs:** the Crossings table above.

**Deliverable:** `record.py` defining the count record and `test_record.py` with its tests.

**Acceptance:** `$ python3 -m unittest test_record`; `record.py` exists; the tests cover 2 cases: a valid record and a record with a missing key.

**Non-goals:** no command line; no HTML.
