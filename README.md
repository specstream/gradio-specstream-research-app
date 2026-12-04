# SpecStream Research for Gradio: live web search, clean page extraction and public data lists

A clean Gradio starter app on [SpecStream](https://specstream.ai/search-api?src=gh-gradio), the live web data engine. Search the live web, read any page, PDF or Office file as Markdown, and browse public data lists, in one Blocks app you can run locally or on Hugging Face Spaces.

| Tab | What it does | Key | Price |
|---|---|---|---|
| **Web search** | a direct answer when the pages give one, then ranked results with URL, snippet and date | yes | $1 per 1,000 fast searches |
| **Read a page** | the main text of a page, PDF or Office file as Markdown | yes | $0.80 per 1,000 pages |
| **Data lists** | find a public list by words, click it, read its 10 newest rows with source URLs | no | free |

## Run

```bash
git clone https://github.com/specstream/gradio-specstream-research-app
cd gradio-specstream-research-app
pip install -r requirements.txt
python app.py                      # http://127.0.0.1:7860
```

Paste your key in the key field, or set `SPECSTREAM_API_KEY` in the environment (on Hugging Face Spaces, as a Space secret). A key from the environment stays on the server: the field starts empty and an empty field uses it, so visitors to a public Space never receive it. Get a key under Agents & API at [specstream.ai/workspace](https://specstream.ai/workspace); a new account gets $2 of credit with no card, which is 2,000 fast searches. The Data lists tab needs none.

## Call it as an API

Every button is a named endpoint, so scripts and agents can call the running app:

```python
from gradio_client import Client

client = Client("http://127.0.0.1:7860")
client.predict("bank failures texas", api_name="/find_lists")                 # no key
client.predict("/data/bank-failures/state/texas", api_name="/read_list")     # no key
client.predict("EU AI Act obligations", 10, True, "your_key", api_name="/web_search")
client.predict("https://www.fdic.gov/bank-failures", "your_key", api_name="/read_page")
```

`specstream_client.py` holds the calls on the Python standard library and turns every API error into one plain message: a missing key, used up credit, too many calls, or a page that could not be read.

## Tested

`python -m unittest discover tests` (Gradio 6.33, Python 3.12) runs every handler against a local stub of the API's reply shapes with null titles, a dated result, empty cells and a page the site refused, plus the no key error; launches the app with a canary key and checks it appears nowhere in the page or its config; then launches the app and calls `/find_lists` and `/read_list` live with `gradio_client`, with no key (Texas bank failures, 911 rows on Dec 2, 2026).

## Why SpecStream

First on WideSearch and 99 on SimpleQA Verified ([benchmarks](https://specstream.ai/benchmarks)), with a 937 ms median on the fast tier over 6,548 live calls in the 7 days to December 1, 2026. The same key answers 70 drop-in APIs on 78 routes, so code written for Google Custom Search, Bing, Tavily, Exa or Firecrawl changes only its base address ([every drop-in API](https://specstream.ai/migrate)).

| | Price |
|---|---|
| Free credit on sign-up | $2, which is 2,000 fast searches, no card |
| Fast search | $1 per 1,000 |
| Default search tier | $5 per 1,000 |
| Extract API, page text as Markdown | $0.80 per 1,000 pages |
| [Monthly Pro Pass](https://specstream.ai/v1/billing/credit-plans/checkout?plan=starter) | $49 a month: 5,000 ready list rows a month and $49 of API credit |

* Search API: [specstream.ai/search-api](https://specstream.ai/search-api)
* Extract API: [specstream.ai/extract-api](https://specstream.ai/extract-api)
* Public data lists: [specstream.ai/data](https://specstream.ai/data)
* Prices: [specstream.ai/pricing](https://specstream.ai/pricing)

## Related data and plans

* Side by side: [SerpApi alternative](https://specstream.ai/alternatives/serpapi), [Exa alternative](https://specstream.ai/alternatives/exa), [Tavily alternative](https://specstream.ai/alternatives/tavily), [Firecrawl alternative](https://specstream.ai/alternatives/firecrawl)
* Open samples with DOIs: [SpecStream tools](https://zenodo.org/records/23904369) and [Open Web Authority 100K](https://zenodo.org/records/24798026)
* API reference, quickstarts and the MCP server: [specstream.ai/docs](https://specstream.ai/docs)
* Every request ready to run in Postman: [SpecStream API collection](https://www.postman.com/specstream-9463290/specstream/collection/b1o0cmn/specstream-api)
* Ready datasets searched in plain words: [dataset finder](https://specstream.ai/tools/dataset-finder)
* Current offers: [specstream.ai/deals](https://specstream.ai/deals)
* Monthly plans: Starter $49, Growth $199 and Scale $499, each fee paid back as API credit; Enterprise from $2,500 a month. Every new account starts with $2 of credit, no card: [specstream.ai/pricing](https://specstream.ai/pricing)

## License

MIT
