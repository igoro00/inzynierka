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

    // Search for customer Bertha Lueilwitz
    await page.goto('http://127.0.0.1:8101/#/customers?filter=%7B%22q%22%3A%22Bertha%20Lueilwitz%22%7D', { waitUntil: 'domcontentloaded' });
    await new Promise(r => setTimeout(r, 3000));

    console.log('Customer search URL:', page.url());

    // Find links or rows
    const customerLinks = await page.evaluate(() => {
        return Array.from(document.querySelectorAll('a')).map(a => ({
            text: a.innerText.trim(),
            href: a.getAttribute('href')
        })).filter(x => x.href && x.href.includes('/customers/'));
    });
    console.log('Customer links:', customerLinks);

    if (customerLinks.length > 0) {
        await page.goto('http://127.0.0.1:8101/' + customerLinks[0].href, { waitUntil: 'domcontentloaded' });
        await new Promise(r => setTimeout(r, 3000));
        console.log('Customer detail URL:', page.url());

        // Inspect segments / form fields
        const formInfo = await page.evaluate(() => {
            const inputs = Array.from(document.querySelectorAll('input, select, [role="combobox"], [role="button"], label')).map(el => ({
                tag: el.tagName,
                role: el.getAttribute('role'),
                name: el.getAttribute('name'),
                id: el.getAttribute('id'),
                text: el.innerText.trim(),
                value: el.value || null
            }));
            return {
                bodySnippet: document.body.innerText.slice(0, 1500),
                inputs: inputs
            };
        });
        console.log('Form body snippet:\n', formInfo.bodySnippet);
    }

    await browser.close();
})();
