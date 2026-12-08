import { randomUUID } from "node:crypto";
import { test, expect } from "@playwright/test";

test("register, create, reload, sign out, and return to a persisted workspace", async ({
  page,
}) => {
  const email = "browser-" + randomUUID() + "@example.org";
  const password = randomUUID();
  await page.goto("/");
  await page.getByRole("button", { name: "Create an account" }).click();
  await page.getByLabel("Email address").fill(email);
  await page.getByLabel("Password").fill(password);
  await page
    .getByRole("button", { name: "Create account", exact: true })
    .click();
  await page.getByRole("button", { name: "Create workspace" }).click();
  await page.getByLabel("Workspace name").fill("Engineering");
  await page.getByRole("button", { name: "Create workspace" }).click();
  await expect(
    page.getByRole("heading", { name: "Engineering" }),
  ).toBeVisible();
  await expect(page.getByText(/No repositories connected/)).toBeVisible();
  await page.reload();
  await page.getByRole("button", { name: /Engineering/ }).click();
  await page.getByRole("button", { name: "Sign out" }).click();
  await expect(
    page.getByRole("heading", { name: "Welcome back" }),
  ).toBeVisible();
  await page.getByLabel("Email address").fill(email);
  await page.getByLabel("Password").fill(password);
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await expect(page.getByRole("button", { name: /Engineering/ })).toBeVisible();
});
test("sample questions open the cited source lines", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("link", { name: /Explore a sample/ }).click();
  await page
    .getByRole("button", { name: "Where is membership checked?" })
    .click();
  await page.getByRole("button", { name: /Citation 2,/ }).click();
  await expect(page.locator(".viewer h2")).toHaveText("auth/members.py");
  await expect(page.locator(".hl .num")).toHaveText(["2", "3", "4"]);
});
