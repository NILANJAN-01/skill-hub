// Deliberately bad spec for the audit tests. Comments such as cy.wait(5000) are ignored.
describe.only("checkout", () => {
  it("pays", () => {
    cy.visit("https://shop.example.com/cart");
    cy.wait(3000);
    cy.get(".btn-primary").click({ force: true });
    cy.get('[data-cy="password"]').type("hunter2secret");
    const button = cy.get('[data-cy="pay"]');
    cy.exec("npm run seed");
    cy.log(Cypress.env("apiKey"));
  });

  it("is fine", () => {
    cy.intercept("POST", "/api/pay").as("pay");
    cy.get('[data-cy="pay"]').click();
    cy.wait("@pay");
  });
});
