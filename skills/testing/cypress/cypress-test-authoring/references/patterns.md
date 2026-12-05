# Cypress 16 patterns

## A test without sleeps

```js
describe("checkout", () => {
  beforeEach(() => {
    cy.session("ana", () => {
      cy.visit("/login");
      cy.env(["adminPassword"]).then(({ adminPassword }) => {
        cy.get('[data-cy="user"]').type("ana");
        cy.get('[data-cy="pass"]').type(adminPassword, { log: false });
      });
      cy.getByRole("button", { name: "Sign in" }).click();
      cy.location("pathname").should("eq", "/home");
    });
    cy.visit("/cart");
  });

  it("pays for the cart", () => {
    cy.intercept("POST", "/api/pay").as("pay");
    cy.getByRole("button", { name: "Pay" }).click();
    cy.wait("@pay").its("response.statusCode").should("eq", 201);
    cy.get('[data-cy="receipt"]').should("be.visible");
  });
});
```

## Config with public values, secrets and a task

```js
const { defineConfig } = require("cypress");

module.exports = defineConfig({
  expose: { region: "eu" }, // public, read with Cypress.expose("region")
  e2e: {
    baseUrl: "http://localhost:3000",
    setupNodeEvents(on) {
      on("task", { double: (n) => n * 2 }); // call with cy.task("double", 21)
    },
  },
});
```

Secrets come from `CYPRESS_adminPassword` in the environment or an uncommitted `cypress.env.json`.

## Changes in Cypress 16 that break old code

| Old | Now |
|---|---|
| `Cypress.env()` | `cy.env([...])` for secrets, `Cypress.expose()` for public values; per-test `env` override is `expose` |
| `cy.exec()`, `execTimeout` | `cy.task()`, `taskTimeout` |
| `cy.end()` | delete it |
| `experimentalMemoryManagement` | `manageBrowserMemory` |
| `experimentalFastVisibility` | `visibilityStrategy` (itself deprecated) |
| `experimentalSourceRewriting` | removed |
| `Commands.overwrite` for cookie and storage getters | `Commands.overwriteQuery` |
| `Cypress.config()` for viewport during a test | `cy.viewport()` or test config |
| `.coffee` specs | not supported |
| Electron as test browser | deprecated: use Chrome, Edge or Firefox |
| Node.js 20 or 25 | Node.js 22, 24 or 26+ |

`CYPRESS_*` variables fill `env`, not `expose`: pass public values with `--expose`.

Source: the Cypress changelog and migration guide at docs.cypress.io. Check them for newer releases.
