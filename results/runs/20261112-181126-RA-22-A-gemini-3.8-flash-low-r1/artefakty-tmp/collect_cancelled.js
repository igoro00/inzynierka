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

    const customerCounts = {};

    // There are 57 items, 3 pages (or change perPage)
    for (let p = 1; p <= 3; p++) {
        await page.goto(`http://127.0.0.1:8101/#/orders?displayedFilters=%7B%7D&filter=%7B%22status%22%3A%22cancelled%22%7D&order=DESC&page=${p}&perPage=25&sort=date`, { waitUntil: 'domcontentloaded' });
        await new Promise(r => setTimeout(r, 2000));

        const rows = await page.evaluate(() => {
            // Find table rows
            const trs = Array.from(document.querySelectorAll('tbody tr'));
            return trs.map(tr => {
                const cells = Array.from(tr.querySelectorAll('td')).map(td => td.innerText.trim());
                return cells;
            });
        });

        console.log(`Page ${p} row count:`, rows.length);
        for (const row of rows) {
            // Let's see what columns exist
            console.log('Row:', row);
            // Typically: checkbox, reference, date, customer, address, nb items, total, status
            // Let's store full row or find customer name
        }
    }

    await browser.close();
})();
