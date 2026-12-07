# Проверяет каждый ответ запуском кода и собирает questions.js
import json, random, subprocess, sys, tempfile
from bank import Q, TOPICS


def norm(s):
    return "\n".join(l.rstrip() for l in s.rstrip().split("\n"))


def run(code, inp=None):
    with tempfile.TemporaryDirectory() as d:
        p = subprocess.run([sys.executable, "-I", "-c", code], input=inp or "", cwd=d,
                           capture_output=True, text=True, timeout=10)
    if p.returncode != 0:
        last = [l for l in p.stderr.strip().split("\n") if l.strip()][-1]
        return None, last.split(":")[0].strip().split(".")[-1]
    return norm(p.stdout), None


bad = []
out = []
for n, q in enumerate(Q, 1):
    opts = q["o"]
    k = q["k"]
    if k == "O":
        res, err = run(q["c"], q.get("inp"))
        want = "Ошибка" if err else (res if res != "" else "Ничего")
        a = [i for i, o in enumerate(opts) if norm(o) == want]
        if len(a) != 1:
            bad.append((n, q["c"][:60], "got", repr(want), err))
            continue
    elif k == "E":
        res, err = run(q["c"])
        a = [i for i, o in enumerate(opts) if o == err]
        if len(a) != 1:
            bad.append((n, q["c"][:60], "err", err))
            continue
    elif k == "B":
        a = []
        for i, o in enumerate(opts):
            res, err = run(q["c"].replace("___", o), q.get("inp"))
            if not err and res == norm(q["target"]):
                a.append(i)
        if len(a) != 1:
            bad.append((n, q["c"][:60], "blank matches", a))
            continue
    else:
        a = q["a"]
    if len(set(opts)) != len(opts):
        bad.append((n, "duplicate options"))
    # перемешиваем варианты детерминированно
    rnd = random.Random(n * 7919)
    idx = list(range(len(opts)))
    rnd.shuffle(idx)
    item = {"t": q["t"], "k": k, "q": q["q"], "c": q["c"], "o": [opts[i] for i in idx],
            "a": sorted(idx.index(i) for i in a)}
    if q.get("e"):
        item["e"] = q["e"]
    if q.get("inp"):
        item["inp"] = q["inp"]
    out.append(item)

if bad:
    for b in bad:
        print("BAD", b)
    sys.exit(1)

with open("questions.js", "w", encoding="utf-8") as f:
    f.write("window.TOPICS=" + json.dumps(TOPICS, ensure_ascii=False) + ";\n")
    f.write("window.QS=[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in out) + "\n];\n")

from collections import Counter
c = Counter(x["t"] for x in out)
print(len(out), "questions;", dict(c))
print("answer positions:", Counter(x["a"][0] for x in out if len(x["a"]) == 1))
