import json, urllib.request, urllib.error, os, time, subprocess, sys

def call(method,path,payload=None):
    T=open(os.path.expanduser('~/demo/.board-token')).read().strip(); B=os.environ['BITCADENCE_URL'].rstrip('/')
    req=urllib.request.Request(B+path,data=json.dumps(payload).encode() if payload is not None else None,headers={'Authorization':'Bearer '+T,'Content-Type':'application/json'},method=method)
    try:
        with urllib.request.urlopen(req,timeout=20) as r: return r.status,json.load(r)
    except urllib.error.HTTPError as e:
        try: return e.code,json.load(e)
        except: return e.code,{}

