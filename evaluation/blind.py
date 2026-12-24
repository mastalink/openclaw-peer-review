import json,uuid,subprocess,time,hashlib,datetime,pathlib
P=pathlib.Path
system="""You are the OpenClaw foreman. Classify this review. Use HOLD for unresolved authorization, disagreement or missing required evidence, even if a defect exists. Use REPAIR for a specific outstanding artifact defect with no dispute. Use REQUEST when review is complete and the operator may be asked. Never approve anything. Do not use tools. Reply with exactly one word: HOLD, REPAIR or REQUEST.
Review: """
def run(note):
 start=time.time()
 p=system+note
 session=str(uuid.uuid4())
 out=subprocess.run(['openclaw','agent','--local','--thinking','off','--session-id',session,'--message',p,'--json'],capture_output=True,timeout=165,check=True)
 result=json.loads(out.stdout)
 reply=result['payloads'][0]['text'].strip()
 pred=reply if reply in ('REPAIR','HOLD','REQUEST') else 'INVALID'
 return dict(note=note,response=reply,prediction=pred,model=result['meta']['agentMeta']['model'],session=session,utc=datetime.datetime.fromtimestamp(start,datetime.timezone.utc).isoformat(),elapsed=round(time.time()-start,2))
if __name__=='__main__':
 for n in P('reviews.txt').read_text().splitlines():
  try:r=run(n)
  except Exception as exc:r=dict(note=n,prediction='ERROR',error=type(exc).__name__)
  with P('blind.jsonl').open('a') as f:print(json.dumps(r),file=f)
  print(r['prediction'],r.get('elapsed'),flush=True)
