# TypeScript and JavaScript

Routes here: `.ts`, `.tsx`, `.js`, `.jsx` files, anywhere.

- Types carry the contract, so a comment never restates one. No JSDoc `@param` or `@returns` that repeats the signature.
- A comment explains why a cast, an escape hatch (`as unknown as`, `// @ts-expect-error`, `!`), or a non-obvious dependency exists.
- The top-of-file comment is a `/** ... */` block: intent, then the commands that run or build it.
- Single-line comments are `// -- short comment`.
- No hook checks these files; the ceilings in the core are applied by hand before returning.
