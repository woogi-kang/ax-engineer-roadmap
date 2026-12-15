"""post.py NAME PRICE [OUT]: send the /admin menu form the way a browser without JS does.
It opens /admin, copies every hidden field of the form (104: $ACTION_ID_..., 105: $ACTION_REF_1, $ACTION_1:0, $ACTION_1:1, $ACTION_KEY),
adds name and price, posts it with curl and prints the form of the answer page.
PORT=3000 by default. FROM=saved.html takes the hidden fields from a saved answer instead (to see prevState carry over).
Usage (in ~/next-cafe with npm run dev on): python3 -I ../path/tools/post.py "" -500"""
import html, os, re, subprocess, sys

P = "http://localhost:" + os.environ.get("PORT", "3000")
src = os.environ.get("FROM")
page = open(src).read() if src else subprocess.run(["curl", "-s", P + "/admin"], capture_output=True, text=True).stdout
form = re.search(r"<form.*?</form>", page, re.S).group(0)
args = ["curl", "-s", "-H", "Origin: " + P, P + "/admin"]
for m in re.finditer(r'<input type="hidden" name="([^"]*)"(?: value="([^"]*)")?/>', form):
    args += ["--form-string", html.unescape(m.group(1)) + "=" + html.unescape(m.group(2) or "")]
args += ["--form-string", "name=" + sys.argv[1], "--form-string", "price=" + sys.argv[2]]
out = subprocess.run(args, capture_output=True, text=True).stdout
if len(sys.argv) > 3:
    open(sys.argv[3], "w").write(out)
f = re.search(r"<form.*?</form>", out, re.S)
print(re.sub(r"><", ">\n<", f.group(0)) if f else out[:500])
