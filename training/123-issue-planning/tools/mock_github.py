"""Small stand-in for github.com so gh and git run for real without touching GitHub.

Grown from 11-gh-cli/tools/mock_github.py for this deck: three users (kim, lee, park, picked by the token),
the default labels, assignees, issues with checklists, PRs into main or dev, issue close with a comment,
and closing keywords. A PR merged into the default branch (main) closes the issues its description names
with close/closes/closed/fix/fixes/fixed/resolve/resolves/resolved #N, and so do the same words in the
merged commit messages. A PR into any other branch closes nothing. That rule is written here from
docs.github.com (Linking a pull request to an issue); the mock only follows it.
Serves https on 127.0.0.1:443 for github.com and api.github.com (tools/demo.sh points them here
inside its own network namespace, so nothing else on the machine sees it).
Usage: python3 mock_github.py REPO_DIR CERT_DIR
"""
import datetime, gzip, http.server, json, os, re, ssl, subprocess, sys, tempfile

ROOT = os.path.realpath(sys.argv[1])   # bare repos: ROOT/kim/cafe-app.git
CERTS = sys.argv[2]
OWNER = "kim"
REPO = "cafe-app"
DEFAULT = "main"
USERS = ("kim", "lee", "park")
LABELS = [("accessibility", "Indicates a barrier affecting people with disabilities", "1d76db"),
          ("bug", "Something isn't working", "d73a4a"),
          ("documentation", "Improvements or additions to documentation", "0075ca"),
          ("duplicate", "This issue or pull request already exists", "cfd3d7"),
          ("enhancement", "New feature or request", "a2eeef"),
          ("good first issue", "Good for newcomers", "7057ff"),
          ("help wanted", "Extra attention is needed", "008672"),
          ("invalid", "This doesn't seem right", "e4e669"),
          ("question", "Further information is requested", "d876e3"),
          ("wontfix", "This will not be worked on", "ffffff")]
KEYWORD = re.compile(r"\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?):?\s+#(\d+)", re.I)
ITEMS = []   # issues and PRs share one number line, like GitHub


def log(*a):
    sys.stderr.write(" ".join(str(x) for x in a) + "\n")
    sys.stderr.flush()


def now():
    return (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(seconds=20)).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------- keep only the fields a query asks for (gh's GraphQL client refuses extra fields) ----------
TOK = re.compile(r'\.\.\.|[{}():,!=\[\]@]|\$?[A-Za-z_][A-Za-z0-9_]*|-?\d+(?:\.\d+)?')


def tokens(text):
    """Split a GraphQL query. Strings are read by hand so a long or unclosed string stays linear."""
    out, i, n = [], 0, len(text)
    while i < n:
        if text[i] == '"':
            j = i + 1
            while j < n and text[j] != '"':
                j += 2 if text[j] == "\\" else 1
            j = min(j + 1, n)
            out.append(text[i:j])
            i = j
            continue
        m = TOK.match(text, i)
        if m:
            out.append(m.group())
            i = m.end()
        else:
            i += 1
    return out


def parse_query(text):
    toks = tokens(text)
    pos = [0]

    def peek():
        return toks[pos[0]] if pos[0] < len(toks) else None

    def take():
        pos[0] += 1
        return toks[pos[0] - 1]

    def skip_parens():
        depth = 0
        while True:
            t = take()
            depth += t == "("
            depth -= t == ")"
            if depth == 0:
                return

    def selset():
        take()   # {
        out = []
        while peek() != "}":
            t = take()
            if t == ",":
                continue
            if t == "...":
                if peek() == "on":
                    take(); take()
                    while peek() == "@":
                        take(); take()
                        if peek() == "(":
                            skip_parens()
                    out.append(("inline", selset()))
                else:
                    out.append(("spread", take()))
                continue
            alias, name = t, t
            if peek() == ":":
                take()
                name = take()
            if peek() == "(":
                skip_parens()
            while peek() == "@":
                take(); take()
                if peek() == "(":
                    skip_parens()
            sub = selset() if peek() == "{" else None
            out.append(("field", alias, name, sub))
        take()   # }
        return out

    frags, op = {}, None
    while peek() is not None:
        t = take()
        if t == "fragment":
            name = take(); take(); take()   # name on Type
            frags[name] = selset()
        elif t == "{":
            pos[0] -= 1
            op = selset()
        elif t in ("query", "mutation"):
            while peek() not in ("{", "("):
                take()
            if peek() == "(":
                skip_parens()
            op = selset()
    return op, frags


def project(data, sel, frags):
    if sel is None or data is None:
        return data
    if isinstance(data, list):
        return [project(x, sel, frags) for x in data]
    if not isinstance(data, dict):
        return data
    out = {}
    for item in sel:
        if item[0] == "field":
            _, alias, name, sub = item
            if name == "__typename" and name not in data:
                continue
            key = alias if alias in data else name
            if key in data:
                out[alias] = project(data[key], sub, frags)
        else:
            inner = frags.get(item[1], []) if item[0] == "spread" else item[1]
            for k, v in project(data, inner, frags).items():
                if isinstance(v, dict) and isinstance(out.get(k), dict):
                    out[k].update(v)
                else:
                    out[k] = v
    return out


def bare():
    return os.path.join(ROOT, OWNER, REPO + ".git")


def user_obj(login):
    return {"__typename": "User", "id": "U_" + login, "login": login, "name": login, "databaseId": USERS.index(login) + 1}


def label_obj(name):
    for i, (n, d, c) in enumerate(LABELS):
        if n == name:
            return {"id": f"LA_{i}", "name": n, "description": d, "color": c}
    return None


def conn(nodes):
    return {"nodes": nodes, "totalCount": len(nodes), "pageInfo": {"hasNextPage": False, "endCursor": None}}


def repo_obj():
    return {"id": "R_" + REPO, "name": REPO, "owner": {"login": OWNER, "id": "U_kim"}, "nameWithOwner": f"{OWNER}/{REPO}",
            "description": "", "url": f"https://github.com/{OWNER}/{REPO}", "isPrivate": False, "visibility": "PUBLIC",
            "viewerPermission": "WRITE", "defaultBranchRef": {"name": DEFAULT}, "parent": None, "isFork": False,
            "isArchived": False, "hasIssuesEnabled": True, "hasWikiEnabled": True, "pushedAt": now(), "updatedAt": now(), "createdAt": now(),
            "mergeCommitAllowed": True, "rebaseMergeAllowed": True, "squashMergeAllowed": True, "isInOrganization": False,
            "viewerCanAdminister": False, "isEmpty": False, "sshUrl": f"git@github.com:{OWNER}/{REPO}.git"}


def find(n, kind=None):
    for it in ITEMS:
        if it["number"] == n and (kind is None or it["kind"] == kind):
            return it
    return None


def by_id(i):
    for it in ITEMS:
        if it["id"] == i:
            return it
    return None


def issue_view(it):
    o = {"__typename": "Issue", "id": it["id"], "number": it["number"], "title": it["title"], "body": it["body"],
         "state": it["state"], "stateReason": it.get("stateReason"), "url": f"https://github.com/{OWNER}/{REPO}/issues/{it['number']}",
         "author": user_obj(it["author"]), "createdAt": it["createdAt"], "updatedAt": it["updatedAt"], "closedAt": it.get("closedAt"),
         "closed": it["state"] == "CLOSED", "isPinned": False, "locked": False,
         "assignees": conn([user_obj(u) for u in it["assignees"]]),
         "labels": conn([label_obj(l) for l in it["labels"]]),
         "milestone": ({"number": 1, "title": it["milestone"], "description": "", "dueOn": None} if it.get("milestone") else None),
         "projectCards": conn([]), "projectItems": conn([]), "reactionGroups": [],
         "comments": conn([{"id": "C_%d" % k, "author": user_obj(c[0]), "authorAssociation": "COLLABORATOR", "body": c[1], "createdAt": c[2],
                            "includesCreatedEdit": False, "isMinimized": False, "minimizedReason": "", "reactionGroups": [], "url": ""}
                           for k, c in enumerate(it["comments"])]),
         "parent": None, "subIssuesSummary": {"total": 0, "completed": 0, "percentCompleted": 0}, "issueType": None}
    return o


def diff_stat(base, head):
    """additions, deletions, files, commits of head against base, read from the bare repo with git"""
    g = ["git", "--git-dir", bare()]
    num = subprocess.run(g + ["diff", "--numstat", f"refs/heads/{base}...refs/heads/{head}"], capture_output=True, text=True).stdout.split("\n")
    rows = [r.split("\t") for r in num if r.strip()]
    commits = subprocess.run(g + ["rev-list", "--count", f"refs/heads/{base}..refs/heads/{head}"], capture_output=True, text=True).stdout.strip()
    return (sum(int(r[0]) for r in rows), sum(int(r[1]) for r in rows), len(rows), int(commits or 0))


def head_oid(br):
    r = subprocess.run(["git", "--git-dir", bare(), "rev-parse", "--verify", "-q", "refs/heads/" + br], capture_output=True, text=True)
    return r.stdout.strip()


def pr_view(it):
    o = issue_view(it)
    o.update({"__typename": "PullRequest", "url": f"https://github.com/{OWNER}/{REPO}/pull/{it['number']}",
              "baseRefName": it["base"], "headRefName": it["head"], "headRefOid": head_oid(it["head"]) or "0" * 40,
              "isDraft": False, "maintainerCanModify": True, "mergeable": "MERGEABLE", "mergeStateStatus": "CLEAN",
              "additions": it["stat"][0], "deletions": it["stat"][1], "changedFiles": it["stat"][2], "autoMergeRequest": None, "isCrossRepository": False,
              "headRepositoryOwner": {"id": "U_kim", "login": OWNER, "name": OWNER},
              "headRepository": {"id": "R_" + REPO, "name": REPO, "nameWithOwner": f"{OWNER}/{REPO}"},
              "commits": {"totalCount": it["stat"][3], "nodes": [{"commit": {"oid": head_oid(it["head"]) or "0" * 40}}]},
              "reviewRequests": conn([]), "reviews": conn([]), "latestReviews": conn([]), "reviewDecision": "",
              "statusCheckRollup": {"nodes": [{"commit": {"statusCheckRollup": None}}]},
              "closingIssuesReferences": conn([issue_view(find(int(n))) for n in KEYWORD.findall(it["body"]) if find(int(n), "issue")]),
              "mergedAt": it.get("mergedAt"), "mergedBy": user_obj(it["mergedBy"]) if it.get("mergedBy") else None})
    return o


def close_issue(n, by, reason="COMPLETED"):
    it = find(n, "issue")
    if it and it["state"] == "OPEN":
        it.update(state="CLOSED", stateReason=reason, closedAt=now(), updatedAt=now(), closedBy=by)


def do_merge(it, who, method="MERGE"):
    env = dict(os.environ, GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME=who, GIT_AUTHOR_EMAIL=f"{who}@example.com", GIT_COMMITTER_NAME="GitHub",
               GIT_COMMITTER_EMAIL="noreply@github.com", GIT_AUTHOR_DATE="2026-12-01T10:00:00+09:00", GIT_COMMITTER_DATE="2026-12-01T10:00:00+09:00")
    with tempfile.TemporaryDirectory() as d:
        w = os.path.join(d, "w")
        subprocess.run(["git", "clone", "-q", "-b", it["base"], "--", bare(), w], env=env, check=True)
        before = subprocess.run(["git", "rev-parse", "HEAD"], cwd=w, capture_output=True, text=True).stdout.strip()
        msg = f"Merge pull request #{it['number']} from {it['author']}/{it['head']}"
        if method == "SQUASH":
            r = subprocess.run(["git", "merge", "-q", "--squash", "origin/" + it["head"]], cwd=w, env=env, capture_output=True, text=True)
            if not r.returncode:
                r = subprocess.run(["git", "commit", "-q", "-m", f"{it['title']} (#{it['number']})"], cwd=w, env=env, capture_output=True, text=True)
        else:
            r = subprocess.run(["git", "merge", "-q", "--no-ff", "-m", msg, "-m", it["title"], "origin/" + it["head"]], cwd=w, env=env, capture_output=True, text=True)
        if r.returncode:
            print("MERGE FAIL", r.stdout, r.stderr, file=sys.stderr)
            raise RuntimeError("merge failed")
        logs = subprocess.run(["git", "log", "--format=%B", f"{before}..HEAD"], cwd=w, capture_output=True, text=True).stdout
        subprocess.run(["git", "push", "-q", "origin", it["base"]], cwd=w, env=env, check=True)
    it.update(state="MERGED", mergedAt=now(), mergedBy=who, updatedAt=now())
    if it["base"] == DEFAULT:   # keywords count only on the default branch
        for n in KEYWORD.findall(it["body"]) + KEYWORD.findall(logs):
            close_issue(int(n), who)


class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"

    def log_message(self, *a):
        pass

    def who(self):
        m = re.search(r"gho_(\w+)", self.headers.get("Authorization", ""))
        return m[1] if m and m[1] in USERS else "kim"

    def send_json(self, code, obj):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("X-Oauth-Scopes", "gist, read:org, repo, workflow")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(n) if n else b""

    def git(self, b):
        path, _, qs = self.path.partition("?")
        m = re.fullmatch(r"/kim/cafe-app(?:\.git)?/(info/refs|git-upload-pack|git-receive-pack)", path)
        if not m:
            return self.send_json(404, {"message": "Not Found"})
        if self.headers.get("Content-Encoding") == "gzip":
            b = gzip.decompress(b)
        env = dict(os.environ, GIT_PROJECT_ROOT=ROOT, GIT_HTTP_EXPORT_ALL="1", PATH_INFO=f"/kim/cafe-app.git/{m[1]}", QUERY_STRING=qs,
                   REQUEST_METHOD=self.command, CONTENT_TYPE=self.headers.get("Content-Type", ""),
                   REMOTE_USER=self.who(), REMOTE_ADDR="127.0.0.1", CONTENT_LENGTH=str(len(b)))
        out = subprocess.run(["git", "-c", "http.receivepack=true", "http-backend"], input=b, env=env, capture_output=True).stdout
        head, _, rest = out.partition(b"\r\n\r\n")
        status, hdrs = 200, []
        for line in head.decode().split("\r\n"):
            k, _, v = line.partition(": ")
            if k.lower() == "status":
                status = int(v.split()[0])
            elif k:
                hdrs.append((k, v))
        self.send_response(status)
        for k, v in hdrs:
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(rest)))
        self.end_headers()
        self.wfile.write(rest)

    def handle_any(self):
        b = self.body()
        path = self.path
        if "/info/refs" in path or "git-upload-pack" in path or "git-receive-pack" in path:
            return self.git(b)
        if path.split("?")[0] in ("/user", "/api/v3/user"):
            u = self.who()
            return self.send_json(200, {"login": u, "id": USERS.index(u) + 1, "name": u})
        if path.startswith("/graphql"):
            q = json.loads(b or b"{}")
            text, var = q.get("query", ""), q.get("variables", {}) or {}
            with open(os.path.join(CERTS, "gql.log"), "a") as f:
                f.write(self.who() + ": " + " ".join(text.split()) + "\n" + json.dumps(var, ensure_ascii=False) + "\n\n")
            try:
                res = self.gql(text, var)
                if res.get("data") is not None:
                    op, frags = parse_query(text)
                    res["data"] = project(res["data"], op, frags)
            except Exception as ex:   # show the failing query in mock.log instead of hanging gh
                log("GQL ERROR", repr(ex), " ".join(text.split())[:300])
                res = {"errors": [{"message": "mock: " + repr(ex)}]}
            return self.send_json(200, res)
        if re.match(r"^/repos/kim/cafe-app/?(\?.*)?$", path):
            return self.send_json(200, {"name": REPO, "full_name": f"{OWNER}/{REPO}", "owner": {"login": OWNER},
                                        "html_url": f"https://github.com/{OWNER}/{REPO}", "default_branch": DEFAULT, "private": False})
        log("REST 404", self.command, path, b[:200])
        return self.send_json(404, {"message": "Not Found"})

    # ---------- GraphQL: only what the deck's gh commands ask for ----------
    def gql(self, text, var):
        who = self.who()
        if "__type(" in text:   # gh asks which fields the server knows
            names = re.findall(r'\b(\w{1,128}): __type\(name: "(\w{1,128})"\)', text)
            return {"data": {a: {"fields": [{"name": f} for f in KNOWN.get(t, [])], "enumValues": [{"name": v} for v in ENUMS.get(t, [])]}
                             for a, t in names}}
        if "createIssue(" in text:
            inp = var["input"]
            n = len(ITEMS) + 1
            it = {"kind": "issue", "id": f"I_{n}", "number": n, "title": inp["title"], "body": inp.get("body", ""), "state": "OPEN",
                  "author": who, "createdAt": now(), "updatedAt": now(), "comments": [],
                  "assignees": [i[2:] for i in inp.get("assigneeIds") or []],
                  "labels": [LABELS[int(i[3:])][0] for i in inp.get("labelIds") or []],
                  "milestone": "1차 발표" if inp.get("milestoneId") else None}
            ITEMS.append(it)
            return {"data": {"createIssue": {"issue": {"id": it["id"], "url": issue_view(it)["url"]}}}}
        if "createPullRequest(" in text:
            inp = var["input"]
            n = len(ITEMS) + 1
            it = {"kind": "pr", "id": f"PR_{n}", "number": n, "title": inp["title"], "body": inp.get("body", ""), "state": "OPEN",
                  "author": who, "createdAt": now(), "updatedAt": now(), "comments": [], "assignees": [], "labels": [],
                  "base": inp["baseRefName"], "head": inp["headRefName"], "stat": diff_stat(inp["baseRefName"], inp["headRefName"])}
            ITEMS.append(it)
            return {"data": {"createPullRequest": {"pullRequest": {"id": it["id"], "url": pr_view(it)["url"]}}}}
        if "replaceActorsForAssignable(" in text:   # gh 2.89 sets assignees with a second call after createIssue
            inp = var["input"]
            by_id(inp["assignableId"])["assignees"] = list(inp.get("actorLogins") or [])
            return {"data": {"replaceActorsForAssignable": {"__typename": "ReplaceActorsForAssignablePayload"}}}
        if "search(" in text and "issueCount" in text:   # gh issue list --label uses the search API
            q = var.get("query", "")
            st = {"open": "OPEN", "closed": "CLOSED"}.get((re.search(r"state:(\w+)", q) or [None, "all"])[1])
            labels = re.findall(r'label:"?([^" ]+)"?', q)
            a = (re.search(r"assignee:(\S+)", q) or [None, None])[1]
            a = who if a == "@me" else a
            nodes = [i for i in ITEMS if i["kind"] == "issue" and (st is None or i["state"] == st)
                     and all(l in i["labels"] for l in labels) and (a is None or a in i["assignees"])]
            nodes = [issue_view(i) for i in nodes[::-1]]
            return {"data": {"repository": {"hasIssuesEnabled": True},
                             "search": {"issueCount": len(nodes), "nodes": nodes, "pageInfo": {"hasNextPage": False, "endCursor": None}}}}
        if "mergePullRequest(" in text:
            do_merge(by_id(var["input"]["pullRequestId"]), who, var["input"].get("mergeMethod", "MERGE"))
            return {"data": {"mergePullRequest": {"clientMutationId": None}}}
        if "addPullRequestReview(" in text:   # gh pr review: accepted, not stored
            return {"data": {"addPullRequestReview": {"clientMutationId": None}}}
        if "closeIssue(" in text:
            inp = var["input"]
            it = by_id(inp["issueId"])
            close_issue(it["number"], who, inp.get("stateReason") or "COMPLETED")
            return {"data": {"closeIssue": {"issue": {"id": it["id"]}}}}
        if "addComment(" in text:
            inp = var["input"]
            it = by_id(inp["subjectId"])
            it["comments"].append((who, inp["body"], now()))
            return {"data": {"addComment": {"commentEdge": {"node": {"url": f"https://github.com/{OWNER}/{REPO}/issues/{it['number']}#issuecomment-1"}}}}}
        if "issueOrPullRequest(number" in text or "issue(number" in text:
            n = var.get("number") or var.get("issue_number")
            it = find(n)
            if not it:
                return {"data": {"repository": {"issue": None, "issueOrPullRequest": None}},
                        "errors": [{"type": "NOT_FOUND", "message": f"Could not resolve to an issue or pull request with the number of {n}."}]}
            v = issue_view(it) if it["kind"] == "issue" else pr_view(it)
            return {"data": {"repository": {"hasIssuesEnabled": True, "issue": v, "issueOrPullRequest": v}}}
        if "pullRequest(number" in text:
            it = find(var.get("pr_number") or var.get("number"), "pr")
            return {"data": {"repository": {"pullRequest": pr_view(it) if it else None}}}
        if "issues(" in text and "repository(" in text:
            st = var.get("states") or ["OPEN"]
            fb = var.get("filterBy") or {}
            nodes = [i for i in ITEMS if i["kind"] == "issue" and i["state"] in st]
            a = var.get("assignee") or fb.get("assignee")
            if a:
                a = who if a == "@me" else a
                nodes = [i for i in nodes if a in i["assignees"]]
            if fb.get("labels"):
                nodes = [i for i in nodes if all(l in i["labels"] for l in fb["labels"])]
            return {"data": {"repository": {"hasIssuesEnabled": True, "issues": conn([issue_view(i) for i in nodes[::-1]])}}}
        if "pullRequests(" in text and "repository(" in text:
            st = var.get("state") or var.get("states") or ["OPEN"]
            st = [st] if isinstance(st, str) else st
            nodes = [i for i in ITEMS if i["kind"] == "pr" and i["state"] in st]
            if var.get("headRefName"):
                nodes = [i for i in nodes if i["head"] == var["headRefName"]]
            return {"data": {"repository": {"pullRequests": conn([pr_view(i) for i in nodes[::-1]]), "defaultBranchRef": {"name": DEFAULT}}}}
        if "labels(" in text:
            return {"data": {"repository": {"labels": conn([label_obj(n) for n, _, _ in LABELS])}}}
        if "milestones(" in text:
            return {"data": {"repository": {"milestones": conn([{"id": "MI_1", "number": 1, "title": "1차 발표", "description": "", "dueOn": None}])}}}
        if "suggestedActors" in text or "assignableUsers" in text:
            us = [user_obj(u) for u in USERS]
            return {"data": {"repository": {"suggestedActors": conn(us), "assignableUsers": conn(us)}}}
        if "repository(" in text:
            return {"data": {"repository": repo_obj(), "viewer": user_obj(who)}}
        if "viewer" in text:
            return {"data": {"viewer": user_obj(who)}}
        log("GQL unhandled", " ".join(text.split())[:300])
        return {"data": {}}

    do_GET = do_POST = do_DELETE = do_PATCH = do_PUT = handle_any


KNOWN = {"PullRequest": ["id", "number", "title", "state", "body", "author", "isDraft", "mergeable", "mergeStateStatus", "headRefOid",
                         "projectItems", "autoMergeRequest", "reviewDecision", "closingIssuesReferences"],
         "StatusCheckRollupContextConnection": ["checkRunCount", "checkRunCountsByState", "statusContextCount", "statusContextCountsByState"],
         "WorkflowRun": ["event", "workflow"]}
ENUMS = {"SearchType": ["DISCUSSION", "ISSUE", "ISSUE_ADVANCED", "REPOSITORY", "USER"]}

if __name__ == "__main__":
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 443), H)
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    ctx.load_cert_chain(os.path.join(CERTS, "chain.crt"), os.path.join(CERTS, "srv.key"))
    srv.socket = ctx.wrap_socket(srv.socket, server_side=True)
    srv.serve_forever()
