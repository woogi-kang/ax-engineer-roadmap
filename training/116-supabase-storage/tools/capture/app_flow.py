"""Progressive-enhancement POSTs against the local next-cafe, no browser."""
import html, json, re, sys, requests
B = "http://localhost:3000"
s = requests.Session()
s.trust_env = False  # local only, no proxy
s.headers["Origin"] = B

def forms(page):
    """Return list of (button_index, fields) for each server-action button/form."""
    return re.findall(r'<input type="hidden" name="(\$ACTION[^"]*)" value="([^"]*)"/>', page)

def action_fields(page, ref):
    out = {}
    for k, v in re.findall(r'<input type="hidden" name="(\$ACTION_%s:[^"]*)" value="([^"]*)"/>' % ref, page):
        out[k] = html.unescape(v)
    return out

def login(email):
    page = s.get(B + "/login").text
    refs = re.findall(r'name="\$ACTION_REF_(\d+)"', page)
    keys = re.findall(r'name="\$ACTION_KEY" value="([^"]*)"', page)
    data = {"$ACTION_REF_%s" % refs[0]: "", "$ACTION_KEY": keys[0], "email": email, "password": "password123"}
    data.update(action_fields(page, refs[0]))
    r = s.post(B + "/login", files={k: (None, v) for k, v in data.items()}, allow_redirects=False)
    return r.status_code, r.headers.get("location"), sorted(c.name for c in s.cookies)

def post_form(path, extra, file_field=None, file_path=None, form_index=0, mime="image/png"):
    page = s.get(B + path).text
    # forms rendered by useActionState: hidden $ACTION_ID / $ACTION_REF inside <form action="">
    blocks = re.findall(r'<form[^>]*>(.*?)</form>', page, re.S)
    blk = blocks[form_index]
    data = {k: html.unescape(v) for k, v in re.findall(r'<input type="hidden" name="([^"]*)"(?: value="([^"]*)")?/>', blk)}
    data.update(extra)
    files = {k: (None, v) for k, v in data.items()}
    if file_field:
        files[file_field] = (file_path.split("/")[-1], open(file_path, "rb"), mime)
    r = s.post(B + path, files=files, allow_redirects=False)
    return r.status_code, r.headers.get("location"), r.text

if __name__ == "__main__":
    print(login(sys.argv[1] if len(sys.argv) > 1 else "a@example.com"))
