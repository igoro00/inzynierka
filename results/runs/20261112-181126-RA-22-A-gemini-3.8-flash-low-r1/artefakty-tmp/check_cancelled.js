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
    await new Promise(r => setTimeout(r, 2000));

    // Click "CANCELLED (57)" tab
    const tabs = await page.$$('button[role="tab"]');
    for (const tab of tabs) {
        const text = await (await tab.getProperty('innerText')).jsonValue();
        if (text.includes('CANCELLED')) {
            console.log('Clicking cancelled tab:', text);
            await tab.click();
            break;
        }
    }
    await new Promise(r => setTimeout(r, 2000));

    console.log('Cancelled orders URL:', page.url());

    // Check pagination or per-page settings
    const paginationText = await page.evaluate(() => {
        const el = document.querySelector('.MuiTablePagination-root') || document.querySelector('nav') || document.body;
        return el ? el.innerText : '';
    });
    console.log('Table text / pagination snippet:', paginationText.slice(-500));

    await browser.close();
})();
