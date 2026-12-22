// 실제 react-dom을 Node에서 돌리려고 만든 아주 작은 DOM이에요. 브라우저나 jsdom을 깔지 않아도
// 버튼 누르기, 입력창 글자 바꾸기, 화면 글자 읽기까지는 이걸로 충분해요. react-tape.mjs만 써요.
// 배치, 스타일 계산, 선택 영역은 없어요. 그게 필요한 확인은 브라우저에서 해요.

class Node {
  constructor(doc, type, name) {
    this.ownerDocument = doc;
    this.nodeType = type;
    this.nodeName = name;
    this.parentNode = null;
    this.childNodes = [];
    this.listeners = [];
  }
  get firstChild() { return this.childNodes[0] ?? null; }
  get lastChild() { return this.childNodes.at(-1) ?? null; }
  get nextSibling() { const s = this.parentNode?.childNodes; return s ? (s[s.indexOf(this) + 1] ?? null) : null; }
  get previousSibling() { const s = this.parentNode?.childNodes; return s ? (s[s.indexOf(this) - 1] ?? null) : null; }
  get parentElement() { return this.parentNode?.nodeType === 1 ? this.parentNode : null; }
  get isConnected() { let n = this; while (n.parentNode) n = n.parentNode; return n.nodeType === 9; }
  appendChild(child) { return this.insertBefore(child, null); }
  insertBefore(child, before) {
    child.parentNode?.removeChild(child);
    const at = before ? this.childNodes.indexOf(before) : this.childNodes.length;
    this.childNodes.splice(at, 0, child);
    child.parentNode = this;
    return child;
  }
  removeChild(child) {
    this.childNodes.splice(this.childNodes.indexOf(child), 1);
    child.parentNode = null;
    return child;
  }
  contains(other) { for (let n = other; n; n = n.parentNode) if (n === this) return true; return false; }
  get textContent() { return this.childNodes.map((c) => c.textContent).join(""); }
  set textContent(v) {
    for (const c of [...this.childNodes]) this.removeChild(c);
    if (v !== "" && v != null) this.appendChild(this.ownerDocument.createTextNode(String(v)));
  }
  addEventListener(type, fn, opt) { this.listeners.push({ type, fn, capture: opt === true || !!opt?.capture }); }
  removeEventListener(type, fn) { this.listeners = this.listeners.filter((l) => l.type !== type || l.fn !== fn); }
  dispatchEvent(event) {
    const path = [];
    for (let n = this; n; n = n.parentNode) path.push(n);
    event.target = this;
    const call = (n, capture) => {
      event.currentTarget = n;
      for (const l of [...n.listeners]) if (l.type === event.type && l.capture === capture && !event.stopped) l.fn.call(n, event);
    };
    for (const n of [...path].reverse()) call(n, true);
    for (const n of event.bubbles ? path : [this]) call(n, false);
    return !event.defaultPrevented;
  }
}

class Text extends Node {
  constructor(doc, value) { super(doc, 3, "#text"); this.nodeValue = value; }
  get data() { return this.nodeValue; }
  set data(v) { this.nodeValue = v; }
  get textContent() { return this.nodeValue; }
  set textContent(v) { this.nodeValue = v; }
}

class Element extends Node {
  constructor(doc, tag, ns) {
    super(doc, 1, tag.toUpperCase());
    this.localName = tag;
    this.tagName = this.nodeName;
    this.namespaceURI = ns;
    this.attributes = {};
    this.style = { setProperty(k, v) { this[k] = v; } };
  }
  setAttribute(k, v) { this.attributes[k] = String(v); }
  removeAttribute(k) { delete this.attributes[k]; }
  getAttribute(k) { return this.attributes[k] ?? null; }
  hasAttribute(k) { return Object.hasOwn(this.attributes, k); }
  focus() { this.ownerDocument.activeElement = this; }
  blur() {}
}
class HTMLElement extends Element {}
class HTMLIFrameElement extends HTMLElement {}
// React는 입력창의 value를 프로토타입의 setter로 지켜봐요. 그래서 실제 브라우저처럼 getter와 setter로 둬요.
class HTMLInputElement extends HTMLElement {
  #value = "";
  #checked = false;
  type = "text"; // React는 type을 보고 글자를 치는 칸인지 정해요.
  get value() { return this.#value; }
  set value(v) { this.#value = String(v); }
  get checked() { return this.#checked; }
  set checked(v) { this.#checked = !!v; }
}

class Document extends Node {
  oninput = null; // React가 input 이벤트를 쓸 수 있는지 이 이름으로 확인해요.
  constructor() {
    super(null, 9, "#document");
    this.title = "";
    this.documentElement = this.appendChild(this.createElement("html"));
    this.body = this.documentElement.appendChild(this.createElement("body"));
    this.activeElement = this.body;
  }
  createElement(tag) { return this.createElementNS("http://www.w3.org/1999/xhtml", tag); }
  createElementNS(ns, tag) { return new (tag === "input" ? HTMLInputElement : HTMLElement)(this, tag, ns); }
  createTextNode(v) { return new Text(this, String(v)); }
}

/** 전역에 document와 window를 두어요. react-dom을 불러오기 전에 한 번만 불러요. */
export function installDom() {
  const document = new Document();
  const window = globalThis;
  document.defaultView = window;
  for (const n of [document.documentElement, document.body]) n.ownerDocument = document;
  Object.assign(globalThis, { window, document, HTMLElement, HTMLIFrameElement, HTMLInputElement, Node, Element });
  globalThis.addEventListener ??= () => {};
  globalThis.removeEventListener ??= () => {};
  return document;
}

const fire = (el, type) => el.dispatchEvent({ type, bubbles: true, cancelable: true, timeStamp: 0, button: 0, buttons: 0, preventDefault() { this.defaultPrevented = true; }, stopPropagation() { this.stopped = true; } });

/** 실제로 누르듯이 click 이벤트를 보내요. */
export const click = (el) => fire(el, "click");

/** 입력창 글자를 통째로 바꾸고 input 이벤트를 보내요. 붙여 넣기와 같아요. */
export function type(el, value) {
  Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value").set.call(el, value);
  fire(el, "input");
}

/** 조건에 맞는 요소를 문서 순서로 모아요. */
export function all(root, test) {
  const out = [];
  const walk = (n) => { if (n.nodeType === 1 && test(n)) out.push(n); n.childNodes.forEach(walk); };
  walk(root);
  return out;
}
