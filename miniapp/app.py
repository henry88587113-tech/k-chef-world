"""K-Chef Kitchen — tiny proxy backend for the Pickle mini-app.

The mini-app page is cut off from the network, so every live call
(stats counters, world reviews, the daily board) goes through here.
The only thing this backend talks to is the public read/write endpoint
of the K-Chef Kitchen Firestore project (free Spark plan, public key,
security rules in the GitHub repo under deploy/firestore.rules).
It keeps nothing.
"""

import json
import urllib.parse
import urllib.request
import urllib.error

from flask import Flask, jsonify, request

app = Flask(__name__)

PROJECT = "k-chef-world-live"
API_KEY = "AIzaSyBI9jWVoigz3prrZFmzXRN0CjTsy9Qn7ow"
BASE = ("https://firestore.googleapis.com/v1/projects/%s/databases/(default)/documents"
        % PROJECT)

DAY = r"""(function(){
  var d = new Date(Date.now() + 9*3600*1000);
  var p = function(n){ return (n<10?'0':'')+n; };
  return d.getUTCFullYear()+'-'+p(d.getUTCMonth()+1)+'-'+p(d.getUTCDate());
})()"""


def _today():
    # Seoul date, computed the same way the page does
    import datetime
    now = datetime.datetime.utcnow() + datetime.timedelta(hours=9)
    return now.strftime("%Y-%m-%d")


def fs(method, path, body=None, timeout=8):
    url = BASE + path + "?key=" + urllib.parse.quote(API_KEY)
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read().decode("utf-8") or "null"
            return 200, json.loads(raw)
    except urllib.error.HTTPError as e:
        try:
            payload = json.loads(e.read().decode("utf-8") or "null")
        except Exception:
            payload = None
        return e.code, payload
    except Exception as e:  # network trouble
        return 599, {"error": str(e)}


def _fields(doc):
    if not doc or "fields" not in doc:
        return None
    out = {}
    for k, v in doc["fields"].items():
        if "integerValue" in v:
            out[k] = int(v["integerValue"])
        elif "doubleValue" in v:
            out[k] = float(v["doubleValue"])
        elif "booleanValue" in v:
            out[k] = v["booleanValue"]
        elif "stringValue" in v:
            out[k] = v["stringValue"]
    return out


def _rows(payload):
    out = []
    for row in (payload or []):
        d = _fields(row.get("document"))
        if d is not None:
            out.append(d)
    return out


@app.get("/api/ping")
def ping():
    return jsonify(ok=True, mode="proxy")


@app.get("/api/doc")
def doc():
    p = request.args.get("p") or ""
    if not p or ".." in p:
        return jsonify(error="bad path"), 400
    code, payload = fs("GET", "/" + p)
    if code == 404:
        return jsonify(doc=None), 200
    if code != 200:
        return jsonify(error="upstream", status=code), 502
    return jsonify(doc=_fields(payload))


@app.post("/api/query")
def query():
    body = {"structuredQuery": request.get_json(force=True)}
    code, payload = fs("POST", ":runQuery", body)
    if code != 200:
        return jsonify(error="upstream", status=code), 502
    return jsonify(rows=_rows(payload))


@app.post("/api/agg")
def agg():
    body = {"structuredAggregationQuery": request.get_json(force=True) or {}}
    code, payload = fs("POST", ":runAggregationQuery", body)
    if code != 200:
        return jsonify(error="upstream", status=code), 502
    try:
        f = payload[0]["result"]["aggregateFields"]
    except Exception:
        return jsonify(agg=None), 200
    cnt = int(f.get("cnt", {}).get("integerValue", "0") or 0)
    avg = f.get("avgR", {})
    avgv = avg.get("doubleValue")
    if avgv is None and "integerValue" in avg:
        avgv = float(avg["integerValue"])
    return jsonify(agg={"n": cnt, "avg": avgv or 0})


@app.post("/api/commit")
def commit():
    body = request.get_json(force=True) or {}
    writes = body.get("writes") or []
    if not isinstance(writes, list) or len(writes) > 6:
        return jsonify(error="bad writes"), 400
    code, payload = fs("POST", ":commit", {"writes": writes})
    if code != 200:
        return jsonify(error="upstream", status=code), 502
    return jsonify(ok=True)


@app.get("/api/geo")
def geo():
    for url, key in (("https://api.country.is/", "country"),
                     ("https://ipwho.is/", "country_code"),
                     ("https://ipapi.co/json/", "country_code")):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "k-chef-kitchen"})
            with urllib.request.urlopen(req, timeout=4) as r:
                d = json.loads(r.read().decode("utf-8"))
            cc = (d.get(key) or "").upper()
            if len(cc) == 2 and cc.isalpha():
                return jsonify(cc=cc)
        except Exception:
            continue
    return jsonify(cc="")


@app.get("/api/load")
def load():
    """Small snapshot so the first paint is already the real thing."""
    day = _today()
    snap = {"totals": {"visits": 0, "cooks": 0}, "today": {"visits": 0, "cooks": 0},
            "geo": [], "clicks": {"a": 0, "b": 0, "c": 0, "d": 0}, "rating": None}
    code, payload = fs("GET", "/totals/main")
    if code == 200:
        snap["totals"] = _fields(payload) or snap["totals"]
    code, payload = fs("GET", "/days/" + day)
    if code == 200:
        snap["today"] = _fields(payload) or snap["today"]
    code, payload = fs("POST", ":runQuery", {"structuredQuery": {
        "from": [{"collectionId": "geo"}],
        "where": {"fieldFilter": {"field": {"fieldPath": "day"}, "op": "EQUAL",
                                  "value": {"stringValue": day}}},
        "limit": 60}})
    if code == 200:
        snap["geo"] = [{"cc": r.get("cc"), "n": r.get("n", 0)} for r in _rows(payload)]
    code, payload = fs("POST", ":runQuery", {"structuredQuery": {
        "from": [{"collectionId": "clicks"}],
        "where": {"fieldFilter": {"field": {"fieldPath": "day"}, "op": "EQUAL",
                                  "value": {"stringValue": day}}},
        "limit": 10}})
    if code == 200:
        clicks = {"a": 0, "b": 0, "c": 0, "d": 0}
        for r in _rows(payload):
            if r.get("b") in clicks:
                clicks[r["b"]] = r.get("n", 0)
        snap["clicks"] = clicks
    code, payload = fs("POST", ":runAggregationQuery", {"structuredAggregationQuery": {
        "structuredQuery": {"from": [{"collectionId": "reviews"}]},
        "aggregations": [{"alias": "cnt", "count": {}},
                         {"alias": "avgR", "avg": {"field": {"fieldPath": "rating"}}}]}})
    if code == 200:
        try:
            f = payload[0]["result"]["aggregateFields"]
            n = int(f.get("cnt", {}).get("integerValue", "0") or 0)
            avg = f.get("avgR", {}).get("doubleValue") or 0
            if n:
                snap["rating"] = {"n": n, "avg": avg}
        except Exception:
            pass
    return jsonify(snapshot=snap)
