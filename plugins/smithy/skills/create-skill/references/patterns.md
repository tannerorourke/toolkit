# Skill patterns

Structural shapes that work. Most skills lean on one; a few compose two. Pick the shape before writing the body, because the shape decides the heading structure.

## Framing: problem-first or tool-first

- **Problem-first**: the user describes an outcome ("set up a project workspace") and the skill orchestrates the right calls in the right order. The skill owns the sequence.
- **Tool-first**: the user already has access ("I have the Notion MCP connected") and the skill supplies the expertise for using it well. The skill owns the judgment.

Knowing which one a skill is prevents the common failure of writing a workflow skill that never says what triggers the workflow.

## Category taxonomy

| Category | Used for | Key techniques |
| --- | --- | --- |
| Document and asset creation | Consistent, high-quality output: documents, decks, designs, code, notes | Embedded style guides, template structures, quality checklist before finalizing, no external tools needed |
| Workflow automation | Multi-step processes that need one consistent methodology | Step order with validation gates, templates, built-in review, refinement loops |
| MCP or tool enhancement | Turning raw tool access into a reliable workflow | Sequenced calls, embedded domain expertise, defaults the user would otherwise specify, error handling for common failures |

A house writing standard or a document format is category 1 with a strong contract, and a research method is category 2.

## Pattern 1: Sequential workflow orchestration

Use when the steps have a required order and later steps consume earlier output.

```markdown
## Workflow: Onboard new customer

### Step 1: Create account
Call `create_customer`. Parameters: name, email, company.

### Step 2: Set up payment
Call `setup_payment_method`. Wait for verification before continuing.

### Step 3: Create subscription
Call `create_subscription`. Parameters: plan_id, customer_id (from Step 1).
```

Carry explicit step ordering, named dependencies between steps, a validation point at each stage, and rollback instructions for failure.

## Pattern 2: Multi-source coordination

Use when one workflow spans several services or several tools.

Separate into phases, one per service, and state what data crosses each boundary:

```markdown
### Phase 1: Design export (Figma)
Export assets, generate specs, create an asset manifest.

### Phase 2: Storage (Drive)
Create the project folder, upload assets, generate shareable links.

### Phase 3: Task creation (Linear)
Create tasks, attach the asset links from Phase 2, assign.
```

Carry clear phase separation, explicit data passing, validation before the next phase, and one place that handles errors rather than per-phase improvisation.

## Pattern 3: Iterative refinement

Use when output quality improves with a second and third pass, and there is a way to tell whether it improved.

Draft, run an explicit quality check (ideally a script), address each identified issue, re-validate, and stop at a stated threshold. The part skills usually omit is the stopping rule. Write it down: without one, the loop either runs once or runs forever.

## Pattern 4: Context-aware selection

Use when the same outcome routes to different tools depending on the input.

State the decision criteria as a table or a short decision tree, give a fallback for the unmatched case, and require the skill to tell the user which branch it took and why. Silent routing is the failure mode.

## Pattern 5: Domain-specific intelligence

Use when the value is knowledge, not orchestration: compliance rules, house style, epistemic standards, a review rubric.

The structure is a gate before the action, not a wrapper around it. Check first, act only on pass, and record the decision. A skill that checks every status claim against a record is this pattern: it carries no workflow at all, only the standard that text has to meet.

## Composing with other primitives

A skill is one option among several. Before writing one, confirm it is the right shape:

| Reach for | When |
| --- | --- |
| Plain prompt | One-off. Cheapest, keeps full context and back-and-forth. |
| Skill | Behavior or knowledge reused across many tasks, loaded only when relevant. |
| Command | The user, not the model, decides exactly when it fires. |
| Hook | Deterministic and non-negotiable; must fire every time with no judgment. |
| Script or job | No judgment call at all, just a lookup or fixed transform. |

A skill that must fire every time without exception is a hook wearing the wrong hat. A skill that should only fire on explicit request should be a command, or a skill whose description says so.
