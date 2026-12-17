"""Small stand-in for github.com so gh and git run for real without touching GitHub.
Copied from 11-gh-cli/tools/mock_github.py and extended for reviews: three users (kim, lee, park, picked by
token), review requests, reviews (APPROVE, REQUEST_CHANGES, COMMENT), draft PRs, ready for review, and a
"protected" mode where main needs one approving review before a merge (mergeStateStatus BLOCKED).
Serves https on 127.0.0.1:443 for github.com and api.github.com inside the namespace tools/demo.sh makes.
Only the repository kim/team-intro exists. Control request (from demo.py only): POST /_demo/protect.
Usage: python3 mock_github.py REPO_DIR CERT_DIR"""
import base64, gzip, http.server, json, os, re, ssl, subprocess, sys, tempfile

ROOT = os.path.realpath(sys.argv[1])   # bare repo: ROOT/kim/team-intro.git
CERTS = sys.argv[2]
REPO = os.path.join(ROOT, "kim", "team-intro.git")
def stamp(ago=0):
    """Real time minus a few seconds: gh prints times relative to its own clock ("less than a minute ago")."""
    import time
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - ago))


NOW = stamp(3600)
SCOPES = "gist, read:org, repo, workflow"
USERS = {"gho_kim": "kim", "gho_lee": "lee", "gho_park": "park"}
STATE = {"protected": False}
PRS, CNT = [], {"n": int(os.environ.get("DEMO_PR_START", "0"))}   # issue #1 and PR #2 came before (11)
FIELDS = {"PullRequest": ["id", "number", "title", "state", "body", "author", "isDraft", "mergeable", "mergeStateStatus", "headRefOid",
                          "projectItems", "autoMergeRequest", "reviewDecision", "latestReviews", "reviewRequests"],
          "StatusCheckRollupContextConnection": ["checkRunCount", "checkRunCountsByState", "statusContextCount", "statusContextCountsByState"],
          "WorkflowRun": ["event", "workflow"]}


def log(*a):
    sys.stderr.write(" ".join(str(x) for x in a) + "\n")
    sys.stderr.flush()


def user(login):
    return {"__typename": "User", "login": login, "id": "U_" + login, "name": login, "databaseId": {"kim": 1, "lee": 2, "park": 3}[login]}


def repo_obj(me):
    return {"id": "R_team-intro", "name": "team-intro", "owner": {"login": "kim", "id": "U_kim"}, "nameWithOwner": "kim/team-intro",
            "description": "", "url": "https://github.com/kim/team-intro", "isPrivate": False, "visibility": "PUBLIC",
            "viewerPermission": "ADMIN" if me == "kim" else "WRITE", "defaultBranchRef": {"name": "main"}, "parent": None, "isFork": False,
            "isArchived": False, "hasIssuesEnabled": True, "hasWikiEnabled": True, "pushedAt": NOW, "updatedAt": NOW, "createdAt": NOW,
            "stargazerCount": 0, "forkCount": 0, "watchers": {"totalCount": 0}, "issues": {"totalCount": 0}, "pullRequests": {"totalCount": 0},
            "sshUrl": "git@github.com:kim/team-intro.git", "mergeCommitAllowed": True, "rebaseMergeAllowed": True, "squashMergeAllowed": True,
            "isInOrganization": False, "isTemplate": False, "isEmpty": False, "viewerCanAdminister": me == "kim", "homepageUrl": "",
            "primaryLanguage": None, "repositoryTopics": {"nodes": []}, "licenseInfo": None}


def valid_branch(br):
    return (isinstance(br, str) and bool(br) and "\x00" not in br
            and subprocess.run(["git", "check-ref-format", "refs/heads/" + br]).returncode == 0)


def oid(br):
    if not valid_branch(br):
        return ""
    r = subprocess.run(["git", "--git-dir", REPO, "rev-parse", "--verify", "-q", "refs/heads/" + br], capture_output=True, text=True)
    return r.stdout.strip()


def numstat(pr):
    """Lines added and removed on the PR's branch since it left main, as GitHub's +N -M."""
    r = subprocess.run(["git", "--git-dir", REPO, "diff", "--numstat", f"refs/heads/main...refs/heads/{pr['headRefName']}"],
                       capture_output=True, text=True)
    a = d = 0
    for line in r.stdout.splitlines():
        x, y, _ = line.split("\t", 2)
        a, d = a + int(x), d + int(y)
    return a, d


def ncommits(pr):
    r = subprocess.run(["git", "--git-dir", REPO, "rev-list", "--count", f"refs/heads/main..refs/heads/{pr['headRefName']}"],
                       capture_output=True, text=True)
    return int(r.stdout.strip() or 0)


def decision(pr):
    """The latest APPROVE or REQUEST_CHANGES of each reviewer decides, like GitHub. COMMENT reviews do not count."""
    latest = {}
    for r in pr["_reviews"]:
        if r["state"] in ("APPROVED", "CHANGES_REQUESTED"):
            latest[r["author"]["login"]] = r["state"]
    if "CHANGES_REQUESTED" in latest.values():
        return "CHANGES_REQUESTED"
    if "APPROVED" in latest.values():
        return "APPROVED"
    return "REVIEW_REQUIRED" if STATE["protected"] else None


def pr_view(pr):
    """The PR as GraphQL returns it, computed now (the head moves when someone pushes)."""
    p = {k: v for k, v in pr.items() if not k.startswith("_")}
    merged = pr["state"] == "MERGED"
    head = pr["headRefOid"] if merged else oid(pr["headRefName"])
    n = pr["_ncommits"] if merged else ncommits(pr)
    p["headRefOid"] = head
    if not merged:
        p["additions"], p["deletions"] = numstat(pr)
    p["commits"] = {"totalCount": n, "nodes": [{"commit": {"oid": head}}]}
    dec = decision(pr)
    p["reviewDecision"] = dec
    p["mergeStateStatus"] = "DRAFT" if pr["isDraft"] else ("BLOCKED" if STATE["protected"] and dec != "APPROVED" else "CLEAN")
    p["mergeable"] = "MERGEABLE"
    revs = [dict(r) for r in pr["_reviews"]]
    p["reviews"] = {"nodes": revs, "pageInfo": {"hasNextPage": False, "endCursor": None}, "totalCount": len(revs)}
    latest = {}
    for r in revs:
        latest[r["author"]["login"]] = r
    p["latestReviews"] = {"nodes": list(latest.values()), "pageInfo": {"hasNextPage": False, "endCursor": None}, "totalCount": len(latest)}
    p["reviewRequests"] = {"nodes": [{"requestedReviewer": user(u)} for u in pr["_requested"]], "totalCount": len(pr["_requested"])}
    return p


def find_pr(key, val):
    for p in PRS:
        if p[key] == val:
            return p
    return None


def do_merge(p):
    env = dict(os.environ, GIT_AUTHOR_NAME="kim", GIT_AUTHOR_EMAIL="kim@example.com", GIT_COMMITTER_NAME="GitHub", GIT_COMMITTER_EMAIL="noreply@github.com")
    branch = p["headRefName"]
    if not valid_branch(branch):
        raise ValueError("bad branch")
    p["headRefOid"], p["_ncommits"] = oid(branch), ncommits(p)
    p["additions"], p["deletions"] = numstat(p)
    with tempfile.TemporaryDirectory() as d:
        w = os.path.join(d, "w")
        subprocess.run(["git", "clone", "-q", "--", REPO, w], env=env, check=True)
        msg = f"Merge pull request #{p['number']} from kim/{branch}"
        subprocess.run(["git", "merge", "-q", "--no-ff", "-m", msg, "-m", p["title"], "refs/remotes/origin/" + branch], cwd=w, env=env, check=True)
        subprocess.run(["git", "push", "-q", "origin", "main"], cwd=w, env=env, check=True)
    p["state"] = "MERGED"


class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"

    def log_message(self, *a):
        pass

    def me(self):
        a = self.headers.get("Authorization", "")
        return USERS.get(a.split()[-1] if a else "", "kim")

    def send_json(self, code, obj, hdr=None):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("X-Oauth-Scopes", SCOPES)
        for k, v in (hdr or {}).items():
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(n) if n else b""

    def git(self, b):
        path, _, qs = self.path.partition("?")
        m = re.fullmatch(r"/kim/team-intro(?:\.git)?/(info/refs|git-upload-pack|git-receive-pack)", path)
        if not m:
            return self.send_json(404, {"message": "Not Found"})
        if self.headers.get("Content-Encoding") == "gzip":
            b = gzip.decompress(b)
        env = dict(os.environ, GIT_PROJECT_ROOT=ROOT, GIT_HTTP_EXPORT_ALL="1", PATH_INFO="/kim/team-intro.git/" + m[1], QUERY_STRING=qs,
                   REQUEST_METHOD=self.command, CONTENT_TYPE=self.headers.get("Content-Type", ""),
                   REMOTE_USER=self.me(), REMOTE_ADDR="127.0.0.1", CONTENT_LENGTH=str(len(b)))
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
        host, path = self.headers.get("Host", ""), self.path
        log("REQ", self.command, host, path, self.me(), b[:400])
        if path == "/_demo/protect":
            STATE["protected"] = True
            return self.send_json(200, {"ok": True})
        if "/info/refs" in path or "git-upload-pack" in path or "git-receive-pack" in path:
            return self.git(b)
        if path == "/" and host.startswith("api."):
            return self.send_json(200, {"current_user_url": "https://api.github.com/user"})
        if path.split("?")[0] in ("/user", "/api/v3/user"):
            u = user(self.me())
            return self.send_json(200, {"login": u["login"], "id": u["databaseId"], "name": u["login"]})
        if path.startswith("/graphql"):
            q = json.loads(b or b"{}")
            text, var = q.get("query", ""), q.get("variables", {}) or {}
            with open(os.path.join(CERTS, "gql.log"), "a") as f:
                f.write(self.me() + " " + " ".join(text.split()) + "\n" + json.dumps(var, ensure_ascii=False) + "\n\n")
            return self.send_json(200, self.gql(text, var))
        if re.match(r"^/repos/kim/team-intro$", path) and self.command == "GET":
            return self.send_json(200, {"name": "team-intro", "full_name": "kim/team-intro", "owner": {"login": "kim"},
                                        "html_url": "https://github.com/kim/team-intro", "default_branch": "main", "private": False})
        return self.send_json(404, {"message": "Not Found"})

    def gql(self, text, var):
        me = self.me()
        if "__type(" in text:
            names = re.findall(r'\b(\w{1,128}): __type\(name: "(\w{1,128})"\)', text)
            return {"data": {a: {"fields": [{"name": f} for f in FIELDS.get(t, [])]} for a, t in names}}
        if "createPullRequest" in text:
            inp = var["input"]
            CNT["n"] += 1
            n = CNT["n"]
            pr = {"id": f"PR_{n}", "number": n, "title": inp["title"], "body": inp.get("body", ""), "state": "OPEN",
                  "url": f"https://github.com/kim/team-intro/pull/{n}", "author": user(me), "autoMergeRequest": None,
                  "isDraft": bool(inp.get("draft")), "maintainerCanModify": True, "additions": 1, "deletions": 0,
                  "baseRefName": inp["baseRefName"], "headRefName": inp["headRefName"], "headRefOid": "",
                  "headRepositoryOwner": {"id": "U_kim", "login": "kim", "name": "kim"},
                  "headRepository": {"id": "R_team-intro", "name": "team-intro", "nameWithOwner": "kim/team-intro"},
                  "isCrossRepository": False, "assignees": {"nodes": [], "totalCount": 0}, "labels": {"nodes": [], "totalCount": 0},
                  "milestone": None, "comments": {"nodes": [], "pageInfo": {"hasNextPage": False, "endCursor": None}, "totalCount": 0},
                  "reactionGroups": [], "createdAt": stamp(60), "statusCheckRollup": {"nodes": [{"commit": {"statusCheckRollup": None}}]},
                  "projectCards": {"nodes": [], "totalCount": 0}, "_reviews": [], "_requested": [], "_ncommits": 0}
            PRS.append(pr)
            return {"data": {"createPullRequest": {"pullRequest": {"id": pr["id"], "url": pr["url"]}}}}
        if "requestReviews" in text:
            inp = var.get("input", {})
            pr = find_pr("id", inp.get("pullRequestId"))
            logins = [u[2:] for u in inp.get("userIds", []) or []] + list(inp.get("userLogins", []) or [])
            for u in logins:
                if u in ("kim", "lee", "park") and u not in pr["_requested"]:
                    pr["_requested"].append(u)
            key = "requestReviewsByLogin" if "requestReviewsByLogin" in text else "requestReviews"
            return {"data": {key: {"clientMutationId": None}}}
        if "addPullRequestReview" in text:
            inp = var["input"]
            pr = find_pr("id", inp["pullRequestId"])
            st = {"APPROVE": "APPROVED", "REQUEST_CHANGES": "CHANGES_REQUESTED", "COMMENT": "COMMENTED"}[inp["event"]]
            pr["_reviews"].append({"author": {"login": me}, "authorAssociation": "COLLABORATOR", "state": st, "body": inp.get("body", ""),
                                   "submittedAt": stamp(75), "includesCreatedEdit": False, "reactionGroups": [], "id": f"RV_{len(pr['_reviews']) + 1}",
                                   "commit": {"oid": oid(pr["headRefName"])}})
            if me in pr["_requested"]:
                pr["_requested"].remove(me)
            return {"data": {"addPullRequestReview": {"clientMutationId": None}}}
        if "markPullRequestReadyForReview" in text:
            pr = find_pr("id", var["input"]["pullRequestId"])
            pr["isDraft"] = False
            return {"data": {"markPullRequestReadyForReview": {"pullRequest": {"id": pr["id"]}}}}
        if "query PullRequestStatus" in text:
            def edges(ps):
                return {"totalCount": len(ps), "edges": [{"node": dict(pr_view(p), baseRef={"branchProtectionRule": None})} for p in ps]}
            open_ = [p for p in PRS if p["state"] == "OPEN"]
            return {"data": {"repository": {"defaultBranchRef": {"name": "main"},
                                            "pullRequests": edges([p for p in open_ if p["headRefName"] == var.get("headRefName")])},
                             "viewerCreated": edges([p for p in open_ if p["author"]["login"] == me]),
                             "reviewRequested": edges([p for p in open_ if me in p["_requested"]])}}
        if "query PullRequestForBranch" in text:
            nodes = [pr_view(p) for p in PRS if p["headRefName"] == var.get("headRefName") and p["state"] in var.get("states", ["OPEN"])]
            return {"data": {"repository": {"pullRequests": {"nodes": nodes}, "defaultBranchRef": {"name": "main"}}}}
        if "query PullRequestList" in text:
            st = var.get("state") or ["OPEN"]
            nodes = [pr_view(p) for p in PRS if p["state"] in st][::-1]
            return {"data": {"repository": {"pullRequests": {"totalCount": len(nodes), "nodes": nodes, "pageInfo": {"hasNextPage": False, "endCursor": None}}}}}
        if "projectItems(" in text:
            return {"data": {"repository": {"pullRequest": {"projectItems": {"totalCount": 0, "nodes": [], "pageInfo": {"hasNextPage": False, "endCursor": None}}}}}}
        if "pullRequest(number" in text:
            n = var.get("pr_number")
            pr = find_pr("number", n)
            if pr:
                return {"data": {"repository": {"pullRequest": pr_view(pr)}}}
            return {"data": {"repository": {"pullRequest": None}}, "errors": [{"type": "NOT_FOUND", "message": f"Could not resolve to a PullRequest with the number of {n}."}]}
        if "mergePullRequest" in text:
            pr = find_pr("id", var["input"]["pullRequestId"])
            do_merge(pr)
            return {"data": {"mergePullRequest": {"clientMutationId": None}}}
        m = re.findall(r'(u\d+): user\(login: "(\w+)"\)', text)
        if m:
            return {"data": {a: {"id": "U_" + l} for a, l in m}}
        if "repository(" in text:
            return {"data": {"repository": repo_obj(me), "viewer": {"login": me}}}
        if "viewer" in text:
            return {"data": {"viewer": {"login": me}}}
        return {"data": {}}

    do_GET = do_POST = do_DELETE = do_PATCH = do_PUT = handle_any


if __name__ == "__main__":
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 443), H)
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    ctx.load_cert_chain(os.path.join(CERTS, "chain.crt"), os.path.join(CERTS, "srv.key"))
    srv.socket = ctx.wrap_socket(srv.socket, server_side=True)
    srv.serve_forever()
