from sh import *
with sync_playwright() as p:
    port=serve(); b=p.chromium.launch(channel="chrome",headless=True); pg=b.new_page(); pg.goto(f"http://127.0.0.1:{port}/"+__import__("urllib.parse").parse.quote("исходники карт/world/out/view.html")); pg.wait_for_function("window.vready"); r=pg.evaluate("stat()"); print(sum(v[1] for v in r.values()),"ms"); print(sorted(r.items(),key=lambda x:-x[1][0])); b.close()
