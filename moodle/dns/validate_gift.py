import re, sys, html.parser, collections
P = [("\\:", "&&058;"), ("\\#", "&&035;"), ("\\=", "&&061;"), ("\\{", "&&123;"), ("\\}", "&&125;"), ("\\~", "&&126;"), ("\\n", "&&010")]
def pre(s):
    s = s.replace("\\\\", "&&092;")
    for a, b in P: s = s.replace(a, b)
    return s.replace("&&092;", "\\")
def post(s):
    for a, b in P: s = s.replace(b, a[1] if a[1] != "n" else "\n")
    return s
class V(html.parser.HTMLParser):
    VOID = {"br"}
    def __init__(s): super().__init__(); s.st = []; s.err = []
    def handle_starttag(s, t, a):
        if t not in s.VOID: s.st.append(t)
    def handle_endtag(s, t):
        if not s.st or s.st[-1] != t: s.err.append(f"close {t} vs {s.st[-1:]}")
        else: s.st.pop()
def chk_html(name, txt):
    v = V(); v.feed(txt); v.close()
    if v.err or v.st: print("HTML", name, v.err, v.st)
blocks = [b for b in open(sys.argv[1], encoding="utf-8").read().split("\n\n") if b.strip()]
types = collections.Counter(); n = 0
for b in blocks:
    lines = [l for l in b.split("\n") if not l.strip().startswith("//")]
    t = pre("\n".join(lines).strip())
    if not t: continue
    if t.startswith("$CATEGORY:"): continue
    assert t.startswith("::"), t[:80]
    t = t[2:]; k = t.index("::"); name = post(t[:k]); t = t[k+2:].strip()
    a, z = t.find("{"), t.find("}")
    assert a > 0 and z > a and t.endswith("}"), name
    assert t.count("{") == 1 and t.count("}") == 1, name
    qtext, ans = t[:a], t[a+1:z].strip()
    assert qtext.startswith("[html]"), name
    chk_html(name, post(qtext[6:]))
    gi = ans.rfind("####"); assert gi >= 0, "no GF " + name
    gf = ans[gi+4:]; ans = ans[:gi].strip()
    assert gf.strip(), "empty GF " + name
    chk_html(name + " GF", post(gf))
    n += 1
    if ans == "": types["essay"] += 1; continue
    if "~" in ans:
        types["mc"] += 1
        parts = [p.strip() for p in ans.replace("=", "~=").split("~") if p.strip()]
        corr = [p for p in parts if p.startswith("=")]
        assert len(parts) == 4 and len(corr) == 1, (name, len(parts), len(corr))
        for p in parts:
            assert p.count("#") == 1, ("fb", name, p[:60])
            at, fb = p.split("#"); assert fb.strip(), name
            chk_html(name, post(at.lstrip("="))); chk_html(name, post(fb))
    elif "=" in ans and "->" in ans:
        types["match"] += 1
        parts = [p.strip() for p in ans.split("=") if p.strip()]
        assert all("->" in p for p in parts) and len(parts) >= 3, name
    else:
        tf = ans.split("#")[0].strip(); assert tf in ("TRUE", "FALSE"), name
        types["tf"] += 1
print("questions", n, dict(types))
