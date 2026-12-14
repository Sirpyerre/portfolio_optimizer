import { expect, test } from '@playwright/test';

test('technical links expose their names and open the configured destinations by keyboard', async ({
  page,
}) => {
  for (const [name, destination] of [
    ['Documentación de la API', 'http://127.0.0.1:18000/docs'],
    ['Repositorio de código fuente', 'https://example.test/portfolio'],
  ]) {
    await page.route(destination, (route) =>
      route.fulfill({ body: 'Destino de prueba' }),
    );
    await page.goto('/');
    const link = page
      .getByRole('navigation', { name: 'Recursos técnicos' })
      .getByRole('link', { name });
    await expect(link).toHaveAttribute('href', destination);
    await link.focus();
    await expect(link).toBeFocused();
    await page.keyboard.press('Enter');
    await expect(page).toHaveURL(destination);
  }
});
