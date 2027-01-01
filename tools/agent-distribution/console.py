from pathlib import Path
p=Path('/etc/nginx/conf.d/farman-console.conf')
s=p.read_text()
if 'location = /agent-distribution/install-linux.sh' in s: quit()
assert s.count('  proxy_pass https://127.0.0.1:8443;')==1
block=""" location = /agent-distribution/install-linux.sh {
  alias /var/www/farman-agent/install-linux.sh;
  default_type text/plain;
  add_header Cache-Control no-store;
  add_header X-Content-Type-Options nosniff always;
  limit_except GET { deny all; }
 }
 location = /agent-distribution/rmmzit-agent-linux-arm64 {
  alias /usr/share/rmmzit/downloads/rmmzit-agent-linux-arm64;
  default_type application/octet-stream;
  add_header X-Content-Type-Options nosniff always;
  limit_except GET { deny all; }
 }
 location / {
  proxy_set_header Accept-Encoding "";
  sub_filter '<pre id="linux-cmd">' '<pre id="linux-cmd">( set -eu; f=&#36;(mktemp); trap &#39;rm -f &quot;&#36;f&quot;&#39; EXIT; test &quot;&#36;(curl -q -fsS --proto &#39;=https&#39; -o &quot;&#36;f&quot; -w &#39;%{http_code}&#39; https://farman.mmkhosravi.ir/agent-distribution/install-linux.sh)&quot; = 200; sudo bash &quot;&#36;f&quot; )</pre><pre hidden style="display:none">';
  sub_filter 'href="/downloads/rmmzit-agent-linux-' 'href="/agent-distribution/rmmzit-agent-linux-';
  sub_filter_once off;
  proxy_pass https://127.0.0.1:8443;"""
old=' location / {\\n  proxy_pass https://127.0.0.1:8443;'.replace('\\n',chr(10))
assert old in s
p.write_text(s.replace(old,block))
