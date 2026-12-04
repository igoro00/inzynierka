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

    // Navigate to Bertha Lueilwitz edit page: #/customers/727
    await page.goto('http://127.0.0.1:8101/#/customers/727', { waitUntil: 'domcontentloaded' });
    await new Promise(r => setTimeout(r, 3000));

    console.log('Customer 727 URL:', page.url());

    // Check DOM contents
    const info = await page.evaluate(() => {
        const selects = Array.from(document.querySelectorAll('[role="combobox"], select, [aria-haspopup="listbox"], .MuiSelect-select')).map(el => ({
            tag: el.tagName,
            role: el.getAttribute('role'),
            text: el.innerText.trim(),
            ariaLabel: el.getAttribute('aria-label'),
            id: el.id,
            className: el.className
        }));

        const chips = Array.from(document.querySelectorAll('.MuiChip-root')).map(c => c.innerText.trim());

        return {
            title: document.title,
            bodySnippet: document.body.innerText,
            selects,
            chips
        };
    });

    console.log('Chips:', info.chips);
    console.log('Selects / comboboxes:', JSON.stringify(info.selects, null, 2));
    console.log('Body snippet:\n', info.bodySnippet.slice(0, 1500));

    await page.screenshot({ path: '/tmp/customer_727.png' });
    await browser.close();
})();
