import { test, expect } from '@playwright/test';
import { pathToFileURL } from 'url';
import path from 'path';

// demo файлыг file:// URL болгоно (зам дахь зай, кирилл үсгийг зөв кодлоно)
const pageUrl = (name: string) => pathToFileURL(path.resolve(__dirname, '..', name)).href;

// Аль хуудсыг шалгахаа орчны хувьсагчаар сольно:
//   DEMO=demo-v2.html npx playwright test
const DEMO = process.env.DEMO ?? 'demo-v1.html';

test(`id локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.locator('#loginBtn').click();
});

// Ажил 3: self-healing — demo-v2.html-ийн DOM-ыг AI-д (Claude Haiku 5.5) өгч
// эвдэрсэн #loginBtn-ийн оронд санал болгуулсан DOM/атрибутад суурилсан локатор.
// Энэ нь зөвхөн v2-ийн бүтцэд (form.auth-form) тааруулсан засвар тул v2 дээр ажиллуулна.
test('self-healing локатор — demo-v2.html', async ({ page }) => {
  await page.goto(pageUrl('demo-v2.html'));
  const btn = page.locator('form.auth-form button[type="submit"]');
  await expect(btn).toHaveText('Нэвтрэх');
  await btn.click();
});

// Ажил 3: семантик локатор — хэрэглэгчид харагдах role + нэрээр хайна
test(`семантик локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.getByRole('button', { name: 'Нэвтрэх' }).click();
});
