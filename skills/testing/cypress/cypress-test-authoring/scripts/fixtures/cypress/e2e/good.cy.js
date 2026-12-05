describe("login", () => {
  beforeEach(() => {
    cy.visit("/login");
  });

  it("greets the signed-in user", () => {
    cy.env(["adminPassword"]).then(({ adminPassword }) => {
      cy.get('[data-cy="user"]').type("ana");
      cy.get('[data-cy="pass"]').type(adminPassword, { log: false });
    });
    cy.getByRole("button", { name: "Sign in" }).click();
    cy.get('[data-cy="msg"]').should("have.text", "Welcome ana");
  });

  it("reads public settings and runs a node task", () => {
    expect(Cypress.expose("region")).to.equal("eu");
    cy.task("double", 21).should("equal", 42);
  });
});
