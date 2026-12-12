# Structural check of every n8n.json and make.json: parses, node types and versions are the ones n8n/Make ship,
# every connection names an existing node, no secrets or tokens inside. Run: python shared/validate.py
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N8N_TYPES = {"n8n-nodes-base.scheduleTrigger": {1.2}, "n8n-nodes-base.httpRequest": {4.2}, "n8n-nodes-base.filter": {2.2}, "n8n-nodes-base.slack": {2.3}, "n8n-nodes-base.googleSheets": {4.5}, "n8n-nodes-base.webhook": {2}, "n8n-nodes-base.switch": {3.2}, "n8n-nodes-base.respondToWebhook": {1.1}, "n8n-nodes-base.aggregate": {1}, "n8n-nodes-base.stickyNote": {1}, "n8n-nodes-base.removeDuplicates": {2}}
MAKE_MODULES = {"http:ActionSendData", "builtin:BasicFeeder", "slack:CreateMessage", "google-sheets:addRow", "gateway:CustomWebHook", "gateway:WebhookRespond"}
SECRET = re.compile(r"apify_api_[A-Za-z0-9]{10,}|xox[baprs]-[A-Za-z0-9-]{10,}|ya29\.[A-Za-z0-9_-]{20,}")
bad = 0
for d in sorted(os.listdir(ROOT)):
    p = os.path.join(ROOT, d)
    if not os.path.isdir(p) or d == "shared": continue
    for fn in ("n8n.json", "make.json", "config.json", "actor-input.json"):
        fp = os.path.join(p, fn)
        try: txt = open(fp, encoding="utf-8").read(); doc = json.loads(txt)
        except Exception as e: print("FAIL", d, fn, e); bad += 1; continue
        if SECRET.search(txt): print("FAIL", d, fn, "looks like a secret inside"); bad += 1
        if fn == "n8n.json":
            names = {n["name"] for n in doc["nodes"]}
            for n in doc["nodes"]:
                if n["type"] not in N8N_TYPES or n["typeVersion"] not in N8N_TYPES[n["type"]]: print("FAIL", d, "node", n["name"], n["type"], n["typeVersion"]); bad += 1
            for src, outs in doc["connections"].items():
                if src not in names: print("FAIL", d, "connection from unknown", src); bad += 1
                for branch in outs["main"]:
                    for t in branch:
                        if t["node"] not in names: print("FAIL", d, "connection to unknown", t["node"]); bad += 1
            trig = [n for n in doc["nodes"] if n["type"] in ("n8n-nodes-base.scheduleTrigger", "n8n-nodes-base.webhook")]
            if len(trig) != 1: print("FAIL", d, "needs exactly one trigger"); bad += 1
            print("ok ", d, fn, len(doc["nodes"]), "nodes,", sum(len(b) for o in doc["connections"].values() for b in o["main"]), "links")
        if fn == "make.json":
            ids = {m["id"] for m in doc["flow"]}
            for m in doc["flow"]:
                if m["module"] not in MAKE_MODULES: print("FAIL", d, "module", m["module"]); bad += 1
                for ref in re.findall(r"\{\{(\d+)\.", json.dumps(m)):
                    if int(ref) not in ids: print("FAIL", d, "reference to missing module", ref); bad += 1
            print("ok ", d, fn, len(doc["flow"]), "modules")
print("ALL OK" if not bad else f"{bad} problems"); sys.exit(1 if bad else 0)
