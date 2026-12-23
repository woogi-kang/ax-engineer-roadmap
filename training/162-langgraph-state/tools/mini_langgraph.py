"""브라우저 실습 칸에서 쓰는 작은 LangGraph 흉내예요. Pyodide에는 langgraph가 없어요.

5강과 6강에 나온 부분만 langgraph 1.3.5와 같은 순서, 같은 오류 문구로 움직여요.
gen_practice.py가 이 파일을 practice.json의 숨은 칸에 넣고, 같은 칸을 진짜 langgraph로도 돌려 견줘요.
"""

import sys
import types

START, END = "__start__", "__end__"


class InvalidUpdateError(Exception):
    pass


class _Stop(Exception):
    pass


class Message:
    KINDS = {"user": "human", "assistant": "ai"}

    def __init__(self, role, content):
        self.type, self.content = self.KINDS.get(role, role), content


class Interrupt:
    def __init__(self, value):
        self.value = value

    def __repr__(self):
        return f"Interrupt(value={self.value!r})"


class Command:
    def __init__(self, resume=None):
        self.resume = resume


class InMemorySaver:
    def __init__(self):
        self.box = {}


class MessagesState(dict):
    __annotations__ = {"messages": list}


_answers = []  # 지금 도는 노드가 받을 resume 값


def interrupt(value):
    """받을 값이 있으면 돌려주고, 없으면 노드를 여기서 멈춰요."""
    if _answers:
        return _answers.pop(0)
    raise _Stop(Interrupt(value))


class StateGraph:
    def __init__(self, schema):
        self.keys = list(schema.__annotations__)
        self.nodes, self.edges, self.routes = {}, {}, {}

    def add_node(self, name, func):
        if name in self.nodes:
            raise ValueError(f"Node `{name}` already present.")
        self.nodes[name] = func

    def add_edge(self, a, b):
        self.edges[a] = b

    def add_conditional_edges(self, a, func, names=None):
        self.routes[a] = (func, names)

    def compile(self, checkpointer=None):
        for a in [*self.edges, *self.routes]:
            if a != START and a not in self.nodes:
                raise ValueError(f"Found edge starting at unknown node '{a}'")
        if START not in self.edges and START not in self.routes:
            raise ValueError("Graph must have an entrypoint: add at least one edge from START to another node")
        for b in self.edges.values():
            if b != END and b not in self.nodes:
                raise ValueError(f"Found edge ending at unknown node `{b}`")
        for a, (func, names) in self.routes.items():
            for b in names or []:
                if b != END and b not in self.nodes:
                    raise ValueError(f"At '{a}' node, '{func.__name__}' branch found unknown target '{b}'")
        return Graph(self, checkpointer)


class Graph:
    def __init__(self, builder, saver):
        self.b, self.saver = builder, saver

    def _merge(self, state, change):
        for key, value in change.items():
            if key not in self.b.keys:
                continue  # 상태에 없는 키는 조용히 버려요
            if key == "messages":
                items = value if isinstance(value, list) else [value]
                items = [Message(m["role"], m["content"]) if isinstance(m, dict) else m for m in items]
                value = state.get("messages", []) + items
            state[key] = value

    def _next(self, name, state):
        if name in self.b.routes:
            func, names = self.b.routes[name]
            to = func(dict(state))
            if names is not None and to not in names:
                raise KeyError(to)
            if to != END and to not in self.b.nodes:
                print(f"Task {name} with path ('__pregel_pull', '{name}') wrote to unknown channel branch:to:{to}, ignoring it.", file=sys.stderr)
                return END
            return to
        return self.b.edges.get(name, END)

    def _thread(self, config):
        if self.saver is None:
            return None
        thread = (config or {}).get("configurable", {}).get("thread_id")
        if thread is None:
            raise ValueError("Checkpointer requires one or more of the following 'configurable' keys: thread_id, checkpoint_ns, checkpoint_id")
        return thread

    def _run(self, given, config):
        thread = self._thread(config)
        saved = self.saver.box.get(thread) if self.saver else None
        state, at, done = dict(saved[0]) if saved else {}, None, []
        if isinstance(given, Command):
            if self.saver is None:
                raise RuntimeError("Cannot use Command(resume=...) without checkpointer")
            if saved:
                at, done = saved[1], saved[2] + [given.resume]
            else:
                done = [given.resume]
        elif given is not None:
            self._merge(state, given)
        elif saved:
            at, done = saved[1], saved[2]
        if at is None:
            at = self._next(START, state)
        yield "values", dict(state)
        while at != END:
            _answers[:] = done
            try:
                change = self.b.nodes[at](dict(state))
            except _Stop as stop:
                self._save(thread, state, at, done)
                yield "stop", stop.args[0]
                return
            finally:
                _answers.clear()
            if change is not None and not isinstance(change, dict):
                raise InvalidUpdateError(f"Expected dict, got {change}")
            done = []
            self._merge(state, change or {})
            known = {k: v for k, v in (change or {}).items() if k in self.b.keys}
            now, at = at, self._next(at, state)
            self._save(thread, state, at, [])
            yield "updates", {now: known or None}
            yield "values", dict(state)

    def _save(self, thread, state, at, done):
        if self.saver is not None:
            self.saver.box[thread] = (dict(state), at, done)

    def invoke(self, given, config=None):
        result = {}
        for kind, value in self._run(given, config):
            if kind == "values":
                result = value
            if kind == "stop":
                result = {**result, "__interrupt__": [value]}
        return result

    def stream(self, given, config=None, stream_mode="updates"):
        for kind, value in self._run(given, config):
            if kind == stream_mode:
                yield value
            if kind == "stop":
                yield {"__interrupt__": (value,)}

    def get_state(self, config):
        state, at, _ = self.saver.box.get(self._thread(config), ({}, END, []))
        return types.SimpleNamespace(values=dict(state), next=() if at == END else (at,))


for _name, _things in {
    "langgraph": {},
    "langgraph.graph": {"START": START, "END": END, "StateGraph": StateGraph, "MessagesState": MessagesState},
    "langgraph.types": {"Command": Command, "interrupt": interrupt, "Interrupt": Interrupt},
    "langgraph.checkpoint": {},
    "langgraph.checkpoint.memory": {"InMemorySaver": InMemorySaver},
}.items():
    _module = types.ModuleType(_name)
    _module.__dict__.update(_things)
    sys.modules[_name] = _module
