import { test, expect } from '@playwright/test';

test.describe('SharedBrain End-User UI', () => {
  test('should navigate to Chat Interface', async ({ page }) => {
    await page.goto('http://localhost:3001/');
    

    await expect(page.locator('h1')).toContainText('SharedBrain End-User UI');
    

    await page.click('text=Chat Interface');
    

    await expect(page).toHaveURL(/.*\/chat/);
    await expect(page.locator('h2')).toContainText('SharedBrain Chat');
    

    await expect(page.locator('input[type="text"]')).toBeVisible();
    await expect(page.locator('button[type="submit"]')).toBeVisible();
  });

  test('should navigate to Knowledge Base', async ({ page }) => {
    await page.goto('http://localhost:3001/');
    

    await page.click('text=Knowledge Base');
    

    await expect(page).toHaveURL(/.*\/knowledge/);
    await expect(page.locator('h1')).toContainText('Knowledge Base');
    

    await expect(page.locator('input[type="text"]')).toBeVisible();
    await expect(page.locator('button[type="submit"]')).toBeVisible();
  });
});
