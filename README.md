# Pinterest API in Python and JavaScript – working example

Get **Pinterest pins, videos, boards and profiles** by keyword or URL: original image, video stream, **outbound link and domain**, saves and reactions, **product name and price**, pinner and board, from Python, JavaScript, n8n or any AI agent (MCP). Scrape a **board**, a board section, a **profile** or a single pin, search boards and profiles by keyword, or schedule it as a **monitor** that returns only the pins you have not seen yet.

Powered by the [Pinterest Scraper: Pins, Boards, Profiles & Monitor](https://apify.com/lagenuina_agency/pinterest-scraper) actor on Apify. No Pinterest account, no login, no browser to run: it reads what Pinterest shows to visitors who are not logged in.

## Example output (real result, shortened)

```json
{
  "type": "pin",
  "pinId": "1044694444836353128",
  "url": "https://www.pinterest.com/pin/1044694444836353128/",
  "title": "Small Dining Room Lighting Ideas That Make a Big Difference",
  "imageUrl": "https://i.pinimg.com/originals/5b/6c/d0/5b6cd0580cc546e2c091be9b25d7106e.webp",
  "link": "https://indochinalight.com/products/bathari-rattan-pendant-light",
  "domain": "indochinalight.com",
  "saves": 1,
  "reactions": 0,
  "isVideo": false,
  "createdAt": "2026-12-23T15:01:36.000Z",
  "isProduct": true,
  "productName": "Bathari Wabi Sabi Black Rattan Pendant Light",
  "productPrice": 820,
  "productCurrency": "USD",
  "pinnerUsername": "indochina_light",
  "boardName": "Dinning Room Lighting Ideas",
  "boardUrl": "https://www.pinterest.com/indochina_light/dinning-room-lighting-ideas/",
  "sourceType": "profile",
  "sourceUrl": "https://www.pinterest.com/indochina_light/",
  "rank": 1
}
```

Board and profile rows (`type: "board"` / `"profile"`) carry name, description, pin count, followers and owner.

## Quickstart (3 steps)

1. Create a free Apify account and copy your API token from [Settings → Integrations](https://console.apify.com/settings/integrations).
2. Put it in an environment variable (never in code): `export APIFY_TOKEN=your_token`
3. Run the example:

```bash
pip install -r python/requirements.txt
python python/example.py "boho bedroom"
python python/example.py "vegan recipes" "meal prep" --max 200
python python/example.py --url https://www.pinterest.com/homesgardensofficial/kitchen-ideas/
python python/example.py "makeup tutorial" --type videos
```

It writes `pinterest.csv`, one row per pin (and one per board or profile): title, description, outbound link and domain, saves, reactions, video stream, product name and price, date, pinner, board, image and source.

JavaScript: `cd js && npm install && node example.mjs "boho bedroom"`

## Examples

**Python** (`pip install "apify-client<2"`)

```python
import os
from apify_client import ApifyClient

client = ApifyClient(os.environ["APIFY_TOKEN"])
run = client.actor("lagenuina_agency/pinterest-scraper").call(run_input={
    "searchQueries": ["boho bedroom"], "maxPins": 50,
})
for item in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(item.get("reactions"), item.get("title"), item.get("domain"), item.get("link"))
```

**JavaScript / Node.js** (`npm install apify-client`)

```js
import { ApifyClient } from 'apify-client';

const client = new ApifyClient({ token: process.env.APIFY_TOKEN });
const run = await client.actor('lagenuina_agency/pinterest-scraper').call({ startUrls: ['https://www.pinterest.com/homesgardensofficial/kitchen-ideas/'], maxPins: 100 });
const { items } = await client.dataset(run.defaultDatasetId).listItems();
console.log(items.map((it) => [it.saves, it.title, it.link]));
```

**cURL / any language** – one HTTP call, results in the response:

```bash
curl -X POST "https://api.apify.com/v2/acts/lagenuina_agency~pinterest-scraper/run-sync-get-dataset-items" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"searchQueries": ["boho bedroom"], "maxPins": 20}'
```

Main inputs: `searchQueries` (keywords), `searchType` (`pins`, `videos`, `boards`, `profiles`), `startUrls` (any Pinterest URL: board, board section, profile, pin, search, pin.it link), `boardUrls`, `profileUrls`, `pinUrls`, `maxPins` (per keyword or URL), `onlyNew` + `monitorStoreName` (monitor). Same field names as automation-lab/pinterest-scraper, so you can switch without changing your code. All fields are documented on the [actor page](https://apify.com/lagenuina_agency/pinterest-scraper) (Input tab).

Good to know: to visitors who are not logged in, Pinterest gives pins found in searches and on boards a private token (`pinToken`) instead of the pin ID, so there `pinId` and `url` are empty; pins from profiles, board sections and pin URLs have the real ID. Search results have `reactions` but not `saves`.

## n8n workflow (daily new pins)

[`n8n/workflow.json`](n8n/workflow.json): every day 08:00 → two keywords and one board, only the pins **not seen before** (`onlyNew`) → one row per new pin (date, source, title, link, domain, saves, reactions, product price, pinner, board, image) → append to Google Sheets. The first run returns all the pins; after that you pay only for new ones.

1. In n8n: **Workflows → Import from File** and pick `n8n/workflow.json`.
2. Create a **Header Auth** credential named `Apify API token` with name `Authorization` and value `Bearer <your token>`, and select it in the *Run Apify actor* node.
3. Edit the JSON body (your keywords and boards), set your Google Sheet ID and activate.

The `run-sync-get-dataset-items` endpoint waits up to 300 s; for bigger runs use `/runs` plus a webhook.

## Use with AI agents (MCP)

Give Claude, ChatGPT, Cursor or any MCP client this actor as a tool, then ask *"which shops get the most pins for 'boho bedroom' on Pinterest?"* or *"what did this brand pin this month? <profile url>"*:

```json
{
  "mcpServers": {
    "pinterest-scraper": {
      "url": "https://mcp.apify.com/?actors=lagenuina_agency/pinterest-scraper"
    }
  }
}
```

Sign in with Apify OAuth when asked, or send `Authorization: Bearer <APIFY_TOKEN>`.

## Pricing

Pay per result (pin, board or profile row), platform usage and proxies included, no start fee:

| Apify plan | Per 1,000 results |
|---|---|
| Free | $0.50 |
| Bronze | $0.40 |
| Silver | $0.35 |
| Gold, Platinum, Diamond | $0.30 |

The Quickstart run (50 pins) costs about $0.025 on the Free plan. Error rows, duplicates and pins skipped by the monitor are free. See [lagenuina_agency/pinterest-scraper](https://apify.com/lagenuina_agency/pinterest-scraper).

## More tools from Quelli di Carne Genuina

- **Ad intelligence:** [Google Ads Transparency](https://github.com/assa83/google-ads-transparency-api) · [Meta Ad Library](https://github.com/assa83/facebook-ad-library-api) · [TikTok Top Ads](https://github.com/assa83/tiktok-top-ads-api) · [LinkedIn Ad Library](https://github.com/assa83/linkedin-ad-library-api)
- **Competitor & SEO research:** [Similarweb traffic](https://github.com/assa83/similarweb-traffic-api) · [Google Trends](https://github.com/assa83/google-trends-api-python) · [Google Play](https://github.com/assa83/google-play-scraper-api)
- **Travel prices:** [Airbnb](https://github.com/assa83/airbnb-prices-api) · [Google Hotels](https://github.com/assa83/google-hotels-prices-api) · [Google Flights](https://github.com/assa83/google-flights-api)
- **Retail prices:** [Woolworths & Coles](https://github.com/assa83/australian-supermarket-prices-api)
- **Content & social data:** [Facebook Pages](https://github.com/assa83/facebook-page-api) · [Facebook Reels](https://github.com/assa83/facebook-reels-api) · [Threads](https://github.com/assa83/threads-scraper-api) · [YouTube transcripts](https://github.com/assa83/youtube-transcript-scraper-api) · [YouTube comments](https://github.com/assa83/youtube-comments-api) · [TikTok transcripts](https://github.com/assa83/tiktok-transcript-api) · [Medium](https://github.com/assa83/medium-scraper-api) · [Likee](https://github.com/assa83/likee-scraper-api)

All actors: [apify.com/lagenuina_agency](https://apify.com/lagenuina_agency) · Tutorials: [assa83.github.io](https://assa83.github.io)

## Disclaimer

Independent, not affiliated with or endorsed by Pinterest. It reads only what Pinterest shows to visitors who are not logged in. Use it in line with the applicable terms and laws, including privacy rules such as GDPR.

## License

[MIT](LICENSE) © Quelli di Carne Genuina
