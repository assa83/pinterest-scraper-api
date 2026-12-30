// Pinterest pins for a keyword or a URL (board, section, profile, pin, search).
// Usage: node example.mjs "boho bedroom"   |   node example.mjs https://www.pinterest.com/homesgardensofficial/kitchen-ideas/
import { ApifyClient } from 'apify-client';

const token = process.env.APIFY_TOKEN;
if (!token) {
    console.error('Set APIFY_TOKEN first: https://console.apify.com/settings/integrations');
    process.exit(1);
}

const arg = process.argv[2] ?? 'boho bedroom';
const input = arg.startsWith('http') ? { startUrls: [arg] } : { searchQueries: [arg] };
const client = new ApifyClient({ token });
const run = await client.actor('lagenuina_agency/pinterest-scraper').call({ ...input, maxPins: 30 });
const { items } = await client.dataset(run.defaultDatasetId).listItems();
for (const it of items) {
    if (it.error) console.log(`# ${it.input}: ${it.error} - ${it.message}`);
    else if (it.type !== 'pin') console.log(`[${it.type}] ${it.name}  ${it.followers ?? '-'} followers  ${it.url}`);
    else console.log(`${it.saves ?? it.reactions ?? 0} saves/reactions  ${it.title ?? '(no title)'}  ${it.domain ?? ''}  ${it.link ?? ''}`);
}
