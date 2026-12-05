# TypeScript

Source: [Google TypeScript Style Guide](https://google.github.io/styleguide/tsguide.html). Indentation and line width are left to the formatter here (Prettier: 2 spaces, 80 columns).

## Naming

| Thing | Style |
|---|---|
| variable, parameter, function, method, property | `lowerCamelCase` |
| class, interface, type, enum, decorator, type parameter | `UpperCamelCase` |
| global constant, enum value | `CONSTANT_CASE` |
| file | `snake_case.ts` (many projects use kebab-case; follow the project) |

Acronyms are words (`loadHttpUrl`). No `I` prefix on interfaces, no `_` around private members.

## Modules

- Named exports only; no default exports, no `export let`, no `namespace`, no `require`.
- Relative imports within a project. `import type` for type-only imports.

## Language

- `const` by default, `let` when reassigned, never `var`.
- `===` and `!==`; `== null` is acceptable to match both `null` and `undefined`.
- Single quotes; template literals for interpolation; always semicolons.
- `interface` for object shapes; `type` for unions and tuples.
- Avoid `any`; use `unknown` and narrow it. Avoid `!` and `as` without a comment saying why it is safe.
- `private` modifier rather than `#fields`; `readonly` where possible. No `const enum`.
- Throw only `Error` (or subclasses). An empty `catch` needs a comment. `switch` has a `default`; no fall-through between non-empty cases.
- Await or handle every promise.
- Public APIs get `/** TSDoc */`; do not repeat types in it.

## Example

```typescript
/** One order line. */
export interface Item {
  readonly price: number;
  readonly quantity: number;
}

const TAX_RATE = 0.18;

/** Returns the total in the smallest currency unit, including tax. */
export function totalWithTax(items: readonly Item[]): number {
  if (items.length === 0) {
    throw new Error('cannot total an order without items');
  }
  const subtotal = items.reduce(
    (sum, item) => sum + item.price * item.quantity,
    0,
  );
  return Math.round(subtotal * (1 + TAX_RATE));
}
```

## Tool config

`tsconfig.json`:

```json
{
  "compilerOptions": {
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "noImplicitOverride": true,
    "noFallthroughCasesInSwitch": true,
    "module": "nodenext",
    "target": "es2022",
    "noEmit": true
  },
  "include": ["src"]
}
```

`eslint.config.mjs`:

```javascript
import eslint from '@eslint/js';
import {defineConfig} from 'eslint/config';
import tseslint from 'typescript-eslint';

export default defineConfig(
  eslint.configs.recommended,
  tseslint.configs.strictTypeChecked,
  {
    languageOptions: {parserOptions: {projectService: true}},
    rules: {
      eqeqeq: ['error', 'always', {null: 'ignore'}],
      'no-restricted-syntax': [
        'error',
        {selector: 'ExportDefaultDeclaration', message: 'Use named exports.'},
      ],
    },
  },
  {files: ['**/*.mjs'], extends: [tseslint.configs.disableTypeChecked]},
  {files: ['eslint.config.mjs'], rules: {'no-restricted-syntax': 'off'}},
);
```

`.prettierrc`:

```json
{"singleQuote": true, "semi": true, "trailingComma": "all"}
```

```bash
npx tsc --noEmit
npx eslint .
npx prettier --check .
```
