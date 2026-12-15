"""Request classification and a small per-workload throughput controller."""
import json
import re
import tempfile
from pathlib import Path

MODES = {"chat": "base", "code": "draft", "edit": "ngram"}


def text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(str(item.get("text", "")) for item in content if isinstance(item, dict))
    return ""


def classify(body):
    messages = body.get("messages") or body.get("input")
    if isinstance(messages, list):
        parts = [text_of(m.get("content")) for m in messages if isinstance(m, dict)
                 and m.get("role") in ("user", "assistant", "tool")]
        users = [text_of(m.get("content")) for m in messages if isinstance(m, dict)
                 and m.get("role") == "user"]
        text = users[-1] if users else ""
        context = "\n".join(parts[-4:])
    else:
        text = text_of(messages or body.get("prompt"))
        context = text
    # Classify intent before the supplied source (which often has unrelated comments).
    intent = text.split(chr(96)*3, 1)[0][:600].lower() + "\n" + text[-250:].lower()
    if re.search(r"^\s*(?:please\s+)?(explain|describe|why|how does|review|summarize|what does)\b", intent):
        return "chat"
    code = re.search(r"\b(code|python|java|javascript|typescript|csharp|rust|sql|html|css|bash|powershell|function|class|dataclass|script|regex|unit tests?|program|cpp|golang|react|api endpoint)\b|c\+\+|c#", intent)
    supplied = len(context) >= 150 and (context.count(chr(96)*3) >= 2 or
        re.search(r"(?m)^\s*(def |class |import |from \w+ import |function |const |public |fn |#include|<\w+>|[{}\[\]])", context)
        or (context.count("\n") >= 5 and re.search(r"[;{}=]", context)))
    change = re.search(r"\b(edit|fix|rename|change[ds]?|replace|refactor|modify|update|patch|correct|rewrite|preserve|unchanged|return the (?:entire|full))\b", intent)
    if supplied and change:
        return "edit"
    if code and re.search(r"\b(write|implement|create|build|generate|give|make|output|complete|finish|add|produce|code|convert)\b", intent):
        return "code"
    return "chat"


class Policy:
    """Independent measurements for each task. Only completed replies train it."""
    def __init__(self, path, draft):
        self.path = path
        self.draft = draft
        self.data = {key: dict(reference=None, speed=None, startup=None, cooldown=0,
                               attempts=0, accepted=0, proposed=0, last=None) for key in MODES}
        if path.is_file():
            self.data = json.loads(path.read_text(encoding="utf8"))

    def choose(self, task, current=None, limit=None):
        s = self.data[task]
        if task == "chat" or (task == "code" and not self.draft):
            return "base"
        if s["cooldown"] or s["attempts"] >= 8:
            return "base"
        if current == "base":
            budget = limit if type(limit) is int and limit > 0 else 256
            if budget < 96:
                return "base"
            ref = s["reference"] or self.data["chat"]["reference"]
            if ref and s["speed"] and s["startup"]:
                savings = budget * (1/ref - 1/s["speed"])
                if savings <= s["startup"]:
                    return "base"
        return MODES[task]

    def observe(self, task, mode, timing, startup):
        n = int(timing.get("predicted_n", 0))
        speed = float(timing.get("predicted_per_second", 0))
        if n < 48 or not 0 < speed < 100000:
            return
        s = self.data[task]
        proposed = int(timing.get("draft_n", 0))
        accepted = int(timing.get("draft_n_accepted", 0))
        s["last"] = dict(mode=mode, tokens=n, tps=round(speed, 3),
                         accepted=accepted, proposed=proposed, startup_s=round(startup, 3))
        if mode == "base":
            s["reference"] = blend(s["reference"], speed)
            s["cooldown"] = max(0, s["cooldown"]-1)
            s["attempts"] = 0
        else:
            if startup:
                s["startup"] = blend(s["startup"], startup)
            s["speed"] = blend(s["speed"], speed)
            s["attempts"] += 1
            s["accepted"] += accepted
            s["proposed"] += proposed
            ref = s["reference"] or self.data["chat"]["reference"]
            weak = proposed >= 12 and accepted/proposed < .60
            if weak or (ref and speed < ref * .97) or (not proposed and n >= 96):
                s["cooldown"] = 3
                s["speed"] = None
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(mode="w", dir=self.path.parent, delete=False) as f:
            json.dump(self.data, f)
        Path(f.name).replace(self.path)


def blend(previous, value):
    return value if previous is None else .65*previous + .35*value

