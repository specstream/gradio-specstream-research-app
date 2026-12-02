"""SpecStream Research for Gradio: live web search, any page as clean Markdown, and public data lists.

    pip install -r requirements.txt
    python app.py
"""

import os

import gradio as gr
import pandas as pd

import specstream_client as ss

DEFAULT_KEY = os.environ.get("SPECSTREAM_API_KEY", "")


def web_search(query: str, results: int, fast: bool, key: str):
    """Search the live web: a direct answer when the pages give one, and ranked results with title, URL, snippet and date."""
    if not (query or "").strip():
        raise gr.Error("Type a question or keywords.")
    try:
        data = ss.search(query.strip(), (key or DEFAULT_KEY).strip(), int(results), bool(fast))
    except ss.SpecStreamError as error:
        raise gr.Error(str(error))
    answer = data.get("answer") or {}
    summary = f"**{answer['value']}**\n\nRead from {answer.get('page') or ''}" if answer.get("value") else "No direct answer; the results are below."
    rows = [[ss.text(s.get("title")), ss.text(s.get("url")), ss.text(s.get("snippet")), ss.text(s.get("published"))[:10]]
            for s in data.get("sources") or []]
    return summary, pd.DataFrame(rows, columns=["Title", "URL", "Snippet", "Published"])


def read_page(url: str, key: str):
    """Read a web page, PDF or Office file and return its main text as Markdown."""
    url = (url or "").strip()
    if not url.startswith(("http://", "https://")):
        raise gr.Error("Give a full URL starting with http:// or https://.")
    try:
        pages = ss.extract([url], (key or DEFAULT_KEY).strip())
    except ss.SpecStreamError as error:
        raise gr.Error(str(error))
    page = pages[0] if pages else {}
    if page.get("status") != "ok":
        return f"Could not read the page: {page.get('reason') or page.get('status') or 'no text'}"
    head = f"# {page['title']}\n\n" if page.get("title") else ""
    when = f"_Published {page['published']}_\n\n" if page.get("published") else ""
    return head + when + (page.get("text") or "")


def find_lists(words: str):
    """Find public data lists by words, with live row counts and the price of each whole list. No key needed."""
    try:
        found = ss.find_lists((words or "").strip() or "public data")
    except ss.SpecStreamError as error:
        raise gr.Error(str(error))
    rows = [[ss.text(l.get("page")), ss.text(l.get("title")), l.get("rows") or 0, l.get("price_usd") or 0] for l in found]
    return pd.DataFrame(rows, columns=["Page", "Title", "Rows", "Price (USD)"])


def read_list(page: str):
    """Read the 10 newest rows of a public data list, each with its source URL. No key needed."""
    page = (page or "").strip()
    if not page:
        raise gr.Error("Pick a list page, for example /data/bank-failures.")
    if not page.startswith("/data/"):
        page = "/data/" + page.strip("/")
    try:
        info, rows = ss.sample(page)
    except ss.SpecStreamError as error:
        raise gr.Error(str(error))
    title = f"**{info.get('title') or page}**: {info.get('total_rows') or 0:,} rows. Whole list: https://specstream.ai{page}"
    return title, pd.DataFrame(rows, columns=info.get("columns") or None, dtype="string")


def pick_list(table: pd.DataFrame, event: gr.SelectData):
    return table.iloc[event.index[0]]["Page"] if event is not None else ""


with gr.Blocks(title="SpecStream Research") as demo:
    gr.Markdown("# SpecStream Research\nLive web search, any page as Markdown, and public data lists. "
                "[Get a key](https://specstream.ai/workspace): $2 of free credit, no card.")
    # Left empty on purpose: a default value is sent to every visitor's browser. When the server has
    # SPECSTREAM_API_KEY set, the handlers use it for an empty field.
    key = gr.Textbox(label="SpecStream API key", type="password", value="",
                     placeholder="Your key from Agents & API at specstream.ai/workspace" + (" (optional here: this app has one)" if DEFAULT_KEY else " (data lists need none)"))
    with gr.Tab("Web search"):
        query = gr.Textbox(label="Question or keywords", value="Who won the 2026 Nobel Prize in Physics?")
        with gr.Row():
            results = gr.Slider(1, 20, value=10, step=1, label="Results")
            fast = gr.Checkbox(value=True, label="Fast tier ($1 per 1,000; off: $5 per 1,000)")
        go = gr.Button("Search the live web", variant="primary")
        answer = gr.Markdown()
        sources = gr.Dataframe(headers=["Title", "URL", "Snippet", "Published"], wrap=True)
        go.click(web_search, [query, results, fast, key], [answer, sources], api_name="web_search")
        query.submit(web_search, [query, results, fast, key], [answer, sources])
    with gr.Tab("Read a page"):
        url = gr.Textbox(label="Page, PDF or Office file URL", value="https://www.fdic.gov/bank-failures")
        read = gr.Button("Read as Markdown", variant="primary")
        text = gr.Markdown()
        read.click(read_page, [url, key], text, api_name="read_page")
    with gr.Tab("Data lists"):
        words = gr.Textbox(label="Find a list", value="bank failures")
        find = gr.Button("Find lists")
        lists = gr.Dataframe(headers=["Page", "Title", "Rows", "Price (USD)"], interactive=False)
        page = gr.Textbox(label="List page (click a row above, or type one)", value="/data/bank-failures")
        open_list = gr.Button("Read the newest rows", variant="primary")
        list_title = gr.Markdown()
        list_rows = gr.Dataframe(wrap=True)
        find.click(find_lists, words, lists, api_name="find_lists")
        lists.select(pick_list, lists, page)
        open_list.click(read_list, page, [list_title, list_rows], api_name="read_list")

if __name__ == "__main__":
    demo.launch()
