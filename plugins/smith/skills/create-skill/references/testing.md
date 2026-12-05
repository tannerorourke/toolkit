# Testing a skill

Testing here is vibes-adjacent by nature. Aim for rigor, accept that some of the assessment is judgment, and prefer the cheap tests that catch the common failures.

## Build order: one hard task first

The most effective way to build a skill is backwards from a success. Take one genuinely difficult instance of the task, iterate in a normal conversation until the output is right, then extract what worked into `SKILL.md`. This uses in-context learning to find the winning approach and gives faster signal than writing a skill from imagination and testing it broadly.

Only once one hard case works reliably should the test set widen for coverage.

## Three test areas

### 1. Triggering

The goal is that the skill loads at the right times, without being asked.

Write the list before testing, in three groups:

```
Should trigger (obvious):
- "Help me set up a new ProjectHub workspace"

Should trigger (paraphrased, user's own words):
- "I need somewhere to track Q4 planning, we use ProjectHub"

Should NOT trigger:
- "What's the weather in San Francisco?"
- "Create a spreadsheet"          # unless this skill owns spreadsheets
```

The paraphrase group is the one that finds real problems. A description written from the internal vocabulary matches the obvious phrasings and misses everything a user would actually say.

Target roughly 10 to 20 queries, and track how many load the skill automatically rather than needing explicit invocation. Something near 90 percent on the should-trigger set is a reasonable bar.

Cheap diagnostic, no test set needed: in a fresh session, ask *"When would you use the [name] skill?"* The reply is the description working as intended, and the gaps in it are the gaps in the description.

### 2. Functional

The goal is correct output. State each case as given/when/then so the pass condition is unambiguous:

```
Test: Create project with 5 tasks
Given: project name "Q4 Planning", 5 task descriptions
When:  the skill runs
Then:  project exists; 5 tasks created with correct properties;
       all tasks linked to the project; no failed calls
```

Cover valid output, tool calls succeeding, error handling actually firing on a forced error, and at least one edge case. A skill whose error path has never been exercised does not have one.

### 3. Baseline comparison

The goal is proving the skill beats no skill. Run the same task with the skill disabled and again with it enabled, and compare:

| | Without skill | With skill |
| --- | --- | --- |
| Back-and-forth turns | 15 | 2 clarifying questions |
| Failed calls needing retry | 3 | 0 |
| Tokens consumed | 12,000 | 6,000 |

If the two columns look the same, the skill is documentation, not a skill. That is worth knowing before distributing it.

## Consistency check

Run one request three to five times. Compare the outputs structurally rather than word by word. Structural divergence means the skill names an outcome without naming the procedure that gets there.

## Reading the failures

| Signal | Meaning | Fix |
| --- | --- | --- |
| Skill does not load when it should; you keep invoking it manually | Undertriggering | Add detail and keywords to the description, especially technical terms |
| Skill loads for irrelevant queries; you want to disable it | Overtriggering | Add negative triggers, narrow scope, name the sibling skill to use instead |
| Loads correctly, results still inconsistent or need correction | Execution | Tighten instructions, add error handling, move a critical check into a script |

Skills are living documents. When a real edge case or failure shows up in use, bring the transcript back and revise the skill against it rather than patching around it in the moment.
