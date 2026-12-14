// README promotional screenshots of the configuration page ("Visit"), run in
// a real headless Chromium against a mocked panel API. The page's live preview
// is fed the emulator's own preview data (onx_preview.h), so it matches the
// device renders.
//
//   node dev/emulator/promo-web.cjs <emulator out dir> <model 28|35> <output dir>
//   (run by dev/emulator/promo.sh after rendering dev/emulator/scenarios/showcase.json)
//
// Writes web-editor.png (pages + page editor + preview), web-idle.png (Idle
// screen tab) and web-settings.png (Device settings tab).
const fs = require('node:fs');
const path = require('node:path');
const {chromium} = require('playwright');

const [out = 'dev/emulator/out', model = '35', dest = 'dev/emulator/out/promo'] = process.argv.slice(2);
const read = file => fs.readFileSync(file, 'utf8');
const between = (file, open, close) => read(file).split(open)[1].split(close)[0];
const web = 'firmware/my_components/onx_config_web/';
const html = between(web + 'config_page.h', 'R"ONXHTML(', ')ONXHTML"');
const font = (file, weight) =>
  `@font-face{font-family:MiSans;font-weight:${weight};src:url(data:font/ttf;base64,${fs.readFileSync(file).toString('base64')})}`;
const fonts = font('firmware/fonts/MiSans-Medium.ttf', 500) + font('firmware/fonts/MiSans-Bold.ttf', 700);

// Every preview file of this model: the first main page gives the page list
// and entities; each entity's preview slot answers the page's preview calls.
const dir = path.join(out, 'preview');
const shots = fs.readdirSync(dir).filter(f => f.startsWith(model + '-') && f.endsWith('.json')).sort()
  .map(f => JSON.parse(read(path.join(dir, f))));
const first = shots.find(s => s.screen === 'main') || shots[0];
const views = new Map();
for (const s of shots) for (const v of s.data.slots || []) if (!views.has(v.entity)) views.set(v.entity, v);
const pretty = id => id.split('.')[1].replace(/_/g, ' ').replace(/^./, c => c.toUpperCase());
const slots = Array.from({length: 40}, () => ({entity: '', name: '', action: ''}));
first.entities.forEach((e, i) => { slots[i] = {entity: e.entity_id, name: e.name || pretty(e.entity_id), action: ''}; });
const area = id => /kitchen/.test(id) ? 'Kitchen' : /bedroom/.test(id) ? 'Bedroom' : /office/.test(id) ? 'Office' :
  /front|porch|hall|door/.test(id) ? 'Hallway' : 'Living room';
const catalogue = first.entities.map(e => ({entity: e.entity_id, name: e.name || pretty(e.entity_id), area: area(e.entity_id)}));
const pages = first.pages;

const settings = {
  brightness: '80', standby: '120', sensitivity: '2', sleep_enabled: '1', sleep_start: '23:00', sleep_end: '07:00',
  sleep_timeout: '300', idle_view: 'clock', clock_layout: '15', clock_temperature: 'sensor.living_temperature',
  clock_humidity: 'sensor.living_humidity', media_color: '#62B0FF', background_color: '#101418', hour_format: '24',
  date_format: 'dd-mm', weather: 'weather.home',
};

(async () => {
  fs.mkdirSync(dest, {recursive: true});
  const browser = await chromium.launch({headless: true, args: ['--no-sandbox']});
  const context = await browser.newContext({viewport: {width: 1280, height: 900}, deviceScaleFactor: Number(process.env.PROMO_DPR || 2), colorScheme: 'dark'});
  const page = await context.newPage();
  const tickets = new Map();
  let ticket = 0;
  await context.route(url => !/^http:\/\/panel\.test\//.test(url.href) && !/^https:\/\/api\.iconify\.design\//.test(url.href),
    route => route.abort());
  const mdi = name => [process.env.MDI_SVG_DIR || '', 'firmware/assets/entity_icons', 'firmware/assets/panel']
    .filter(Boolean).map(d => path.join(d, name + '.svg')).find(f => fs.existsSync(f));
  await context.route(/^https:\/\/api\.iconify\.design\//, route => {
    const url = new URL(route.request().url());
    const file = mdi(url.pathname.split('/').pop().replace(/\.svg$/, '')), color = url.searchParams.get('color') || '#ffffff';
    const body = (file ? read(file) : '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><circle cx="12" cy="12" r="6"/></svg>')
      .replace(/fill="[^"]*"/g, '').replace('<svg ', `<svg fill="${color}" `);
    return route.fulfill({contentType: 'image/svg+xml', body});
  });
  await page.route('http://panel.test/**', async route => {
    const request = route.request(), url = new URL(request.url());
    if (url.pathname === '/' || url.pathname === '/panel') return route.fulfill({contentType: 'text/html', body: html});
    if (url.pathname === '/panel/panel.js') return route.fulfill({contentType: 'text/javascript', body: between(web + 'panel_web.h', 'R"ONXPANEL(', ')ONXPANEL"')});
    if (url.pathname === '/panel/app.js') return route.fulfill({contentType: 'text/javascript', body: between(web + 'config_app.h', 'R"ONXJS(', ')ONXJS"')});
    if (url.pathname === '/panel/ha.js') {
      const mock = `OnxHA.Client=class{constructor(){this.items=${JSON.stringify(catalogue)};this.ready=true}` +
        `read(){return {base:'http://homeassistant.local:8123'}}async finishLogin(){}async load(){return this.items}` +
        `disconnect(){}async history(){return []}};`;
      return route.fulfill({contentType: 'text/javascript', body: between(web + 'ha_browser.h', 'R"ONXJS(', ')ONXJS"') + '\n' + mock});
    }
    if (url.pathname === '/panel/fixtse-logo.png') return route.fulfill({contentType: 'image/png', body: fs.readFileSync('firmware/assets/branding/fixtse-logo.png')});
    if (url.pathname === '/panel/result') {
      const body = tickets.get(Number(url.searchParams.get('ticket'))) || {};
      return route.fulfill({json: body});
    }
    if (url.pathname === '/panel/api') {
      const v = new URLSearchParams(request.postData() || ''), op = v.get('op');
      let result = {ok: true};
      if (op === 'state') result = {count: catalogue.length, slots, weather: 'weather.home', ha_url: 'http://homeassistant.local:8123', ha_connected: true, max_slots: 40};
      else if (op === 'settings_state') result = settings;
      else if (op === 'panel_pages') result = {pages};
      else if (op === 'panel_screen') result = {width: first.width, height: first.height};
      else if (op === 'preview') {
        const entity = v.get('entity');
        result = {...first.data, slots: entity ? [views.get(entity)].filter(Boolean) : [...views.values()]};
      } else if (op === 'presets') result = {presets: [{name: 'Evening', controls: 12, bytes: 900}, {name: 'Weekend', controls: 9, bytes: 800}], active: 'Evening', capacity: 8, remaining: 6};
      else if (op === 'immich_state') result = {url: '', idle: '0'};
      else if (op === 'panel_state') result = {status: 'off'};
      else if (op === 'icon_status') result = {};
      tickets.set(++ticket, result);
      return route.fulfill({json: {ticket}});
    }
    return route.fulfill({status: 204, body: ''});
  });

  await page.goto('http://panel.test/');
  await page.addStyleTag({content: fonts + '#status{display:none!important}'});
  await page.waitForFunction(() => document.querySelector('#page-grid') && !document.querySelector('#page-grid').hidden, null, {timeout: 20000}).catch(() => {});
  await page.waitForTimeout(2500);
  await page.evaluate(() => document.fonts.ready);
  const snap = async name => {
    await page.waitForTimeout(800);
    await page.screenshot({path: path.join(dest, name)});
    console.log('wrote', path.join(dest, name));
  };
  await snap('web-editor.png');
  for (const [tab, name] of [['photos', 'web-idle.png'], ['settings', 'web-settings.png']]) {
    await page.click(`button[data-page="${tab}"]`);
    await page.evaluate(() => window.scrollTo(0, 0));
    await snap(name);
  }
  await browser.close();
})().catch(error => { console.error(error); process.exit(1); });
