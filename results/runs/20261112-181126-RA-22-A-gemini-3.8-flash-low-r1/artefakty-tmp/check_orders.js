const puppeteer = require('/tmp/node_modules/puppeteer-core');

(async () => {
    const browser = await puppeteer.launch({
        executablePath: '/usr/bin/chromium',
        args: ['--no-sandbox', '--disable-setuid-sandbox']
    });
    const page = await browser.newPage();
    page.setViewport({ width: 1280, height: 800 });

    await page.goto('http://127.0.0.1:8101/#/login', { waitUntil: 'domcontentloaded' });
    await new Promise(r => setTimeout(r, 2000));

    // Sign in
    const usernameInput = await page.$('input[name="username"], input[type="text"]');
    await usernameInput.click({ clickCount: 3 });
    await usernameInput.type('demo');

    const passwordInput = await page.$('input[name="password"], input[type="password"]');
    await passwordInput.click({ clickCount: 3 });
    await passwordInput.type('demo');

    await page.click('button[type="submit"]');
    await new Promise(r => setTimeout(r, 2000));

    // Navigate to Orders
    await page.goto('http://127.0.0.1:8101/#/orders', { waitUntil: 'domcontentloaded' });
    await new Promise(r => setTimeout(r, 3000));

    console.log('Orders page URL:', page.url());

    // Inspect filter tabs/buttons on orders page
    const filters = await page.evaluate(() => {
        return Array.from(document.querySelectorAll('button, [role="tab"], input, select')).map(el => ({
            tag: el.tagName,
            text: el.innerText.trim(),
            role: el.getAttribute('role'),
            name: el.getAttribute('name'),
            type: el.getAttribute('type')
        }));
    });
    console.log('Orders filters / buttons:', JSON.stringify(filters.slice(0, 30), null, 2));

    await browser.close();
})();
