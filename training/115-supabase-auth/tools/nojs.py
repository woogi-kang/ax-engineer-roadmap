"""브라우저 없이 폼을 보내 보는 도우미예요.

Next.js 서버 액션 폼은 자바스크립트가 없어도 동작해요(점진적 향상).
이 스크립트는 페이지 HTML에서 버튼과 숨은 칸을 찾아 브라우저처럼 POST로 보내고,
쿠키를 이어 받아 다음 요청에 실어요. 캡처한 응답은 강의 슬라이드의 실제 출력으로 써요.

사용 예:
    s = Session("http://localhost:3000")
    s.submit("/login", "가입하기", email="a@example.com", password="secret123")
    s.get("/orders")
"""

import http.cookiejar
import re
import urllib.error
import urllib.parse
import urllib.request
import uuid
from html.parser import HTMLParser


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class _Form(HTMLParser):
    """label 글자가 들어 있는 버튼과 그 버튼에 딸린 숨은 칸을 모아요."""

    def __init__(self, label):
        super().__init__()
        self.label = label
        self.in_form = False
        self.form_hidden = []
        self.buttons = []  # (attrs, text, hidden_after)
        self.cur = None
        self.found = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "form":
            self.in_form = True
            self.form_hidden = []
            self.buttons = []
        elif tag == "button" and self.in_form:
            self.cur = [a, "", []]
            self.buttons.append(self.cur)
        elif tag == "input" and self.in_form and a.get("type") == "hidden":
            pair = (a.get("name"), a.get("value", ""))
            if self.buttons:
                self.buttons[-1][2].append(pair)
            else:
                self.form_hidden.append(pair)

    def handle_data(self, data):
        if self.cur is not None:
            self.cur[1] += data

    def handle_endtag(self, tag):
        if tag == "button":
            self.cur = None
        elif tag == "form" and self.in_form:
            self.in_form = False
            for a, text, hidden in self.buttons:
                if self.found is None and self.label in text.strip():
                    self.found = (a, self.form_hidden + hidden)


def _multipart(fields):
    boundary = "----nojs" + uuid.uuid4().hex
    out = []
    for k, v in fields:
        out.append(f"--{boundary}\r\n")
        out.append(f'Content-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n')
    out.append(f"--{boundary}--\r\n")
    return "".join(out).encode(), f"multipart/form-data; boundary={boundary}"


class Session:
    def __init__(self, base):
        self.base = base
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(self.jar), _NoRedirect()
        )

    def _open(self, req):
        try:
            r = self.opener.open(req)
        except urllib.error.HTTPError as e:
            r = e
        body = r.read().decode("utf-8", "replace")
        return r.status, dict(r.headers), body

    def get(self, path):
        return self._open(urllib.request.Request(self.base + path))

    def submit(self, path, label, **values):
        status, _, page = self.get(path)
        p = _Form(label)
        p.feed(page)
        if p.found is None:
            raise RuntimeError(f"{path}에서 '{label}' 버튼을 못 찾았어요")
        attrs, hidden = p.found
        fields = []
        if attrs.get("name"):
            fields.append((attrs["name"], ""))
        fields += hidden
        fields += list(values.items())
        body, ctype = _multipart(fields)
        req = urllib.request.Request(
            self.base + path, data=body, headers={"Content-Type": ctype, "Origin": self.base}
        )
        return self._open(req)

    def cookie_names(self):
        return [c.name for c in self.jar]


def text_of(html):
    """HTML에서 눈에 보이는 글자만 대충 뽑아요(스크립트 제외)."""
    html = re.sub(r"<script.*?</script>", " ", html, flags=re.S)
    html = re.sub(r"<template.*?</template>", " ", html, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", html)
    return re.sub(r"\s+", " ", t).strip()
