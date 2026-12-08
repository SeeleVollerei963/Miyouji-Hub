import io
p = r"tools/tts_server.py"
s = io.open(p, encoding="utf-8").read()
if '"/events"' not in s:
    s = s.replace('''        elif u.path == "/health":''',
                  '''        elif u.path == "/events":
            body = b'{"ok":true,"events":[],"seq":0}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif u.path == "/health":''')
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("events stub added")
