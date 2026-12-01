"""Verify every image in index.html exists with exact-case name and returns HTTP 200."""
import re, sys, threading, http.server, socketserver, urllib.request, pathlib, functools
root = pathlib.Path(__file__).parent.parent
html = (root/"index.html").read_text()
refs = sorted(set(re.findall(r'images/[A-Za-z0-9_.\-]+\.(?:webp|jpg|jpeg|png)', html)))
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(root))
H.log_message = lambda *a: None
srv = socketserver.TCPServer(("127.0.0.1",0), H); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
bad = 0
for r in refs:
    exact = r.split("/")[1] in {p.name for p in (root/"images").iterdir()}
    try: code = urllib.request.urlopen(f"http://127.0.0.1:{port}/{r}").status
    except Exception as e: code = getattr(e,"code",str(e))
    ok = code==200 and exact; bad += not ok
    print(("OK  " if ok else "FAIL"), code, r, "" if exact else "(case/name mismatch)")
print(f"\n{len(refs)} referenced, {bad} failing"); sys.exit(1 if bad else 0)
