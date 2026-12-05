---
name: your-skill-name
description: What it does, in one clause. Use when the user asks to [specific phrase], mentions [keyword], or works with [file type]. Do NOT use for [adjacent case] (use the [other-skill] skill instead).
---

# Your Skill Name

One or two sentences on what this owns and what it does not. Cut this section if the description already says it.

## Critical

The two or three rules that must survive everything else. Omit this heading if there are none; do not pad it.

## Instructions

### Step 1: [first major step]

What happens, and what success looks like.

```bash
python scripts/fetch_data.py --project-id PROJECT_ID
```

Expected output: [describe it, so a wrong result is recognizable]

### Step 2: [second major step]

Name the pass condition before moving on.

## Examples

**User says:** "Set up a new marketing campaign"

Actions:
1. Fetch existing campaigns
2. Create the new campaign with the given parameters

Result: campaign created, confirmation link returned.

## Troubleshooting

**Error: [message the user will actually see]**
Cause: [why]
Fix: [what to do]

## References

- `references/detail.md` - [what is in it and when to open it]

## See Also

- parent-name: parent skill; apply first, this skill adds [x]
- skill-name: sibling; [what it owns or when to go there]
