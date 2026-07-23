const { test, expect } = require("@playwright/test");

test.beforeEach(async ({ page }) => {
  await page.goto("/");
});

test("home page requires a search term", async ({ page }) => {
  const searchInput = page.getByLabel("Search term");

  await expect(searchInput).toBeVisible();
  await expect(searchInput).toHaveAttribute("required", "");
  await expect(page.getByRole("button", { name: "Search" })).toBeVisible();

  await page.getByRole("button", { name: "Search" }).click();
  await expect(page).toHaveURL(/\/$/);
  await expect(searchInput).toBeFocused();
});

test("attack-like input is rejected and cleared", async ({ page }) => {
  const searchInput = page.getByLabel("Search term");

  await searchInput.fill("<script>alert(1)</script>");
  await page.getByRole("button", { name: "Search" }).click();

  await expect(page).toHaveURL(/\/$/);
  await expect(searchInput).toHaveValue("");
  await expect(searchInput).toHaveAttribute("aria-invalid", "true");
  await expect(page.getByRole("status")).toContainText("common search punctuation");
});

test("validated input opens results and can return home", async ({ page }) => {
  await page.getByLabel("Search term").fill("OWASP Top 10");
  await page.getByRole("button", { name: "Search" }).click();

  await expect(page).toHaveURL(/\/result\?term=OWASP%20Top%2010$/);
  await expect(page.getByText("OWASP Top 10", { exact: true })).toBeVisible();

  await page.getByRole("link", { name: "Return to Home" }).click();
  await expect(page).toHaveURL(/\/$/);
  await expect(page.getByLabel("Search term")).toBeVisible();
});
