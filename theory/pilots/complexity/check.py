import fire
from fire import *
def test(name):
 b=dict(model='accounts/fireworks/models/'+name,messages=[dict(role='user',content='Each letter has a value. The equations are shuffled.\nA = W + Q\nC = 4\nE = C + N\nQ = 5\nG = 10\nW = 16\nN = 6\nD = A + G\nY = 21\nWhat is the value of D? Answer with only the number.')],temperature=0,response_format=dict(type='grammar',grammar='root ::= [0-9] [0-9]?'),reasoning_effort='none',max_tokens=6)
 req=urllib.request.Request('https://api.fireworks.ai/inference/v1/chat/completions',data=json.dumps(b).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+os.environ['FIREWORKS_API_KEY']})
 try:
  z=json.load(urllib.request.urlopen(req,timeout=25));c=z['choices'][0]
  print(name,z['model'],c['message']['content'],c['finish_reason'],z['usage'],bool(c['message'].get('reasoning_content')))
 except urllib.error.HTTPError as e:print(name,e.code,e.read()[:240])
 except Exception as e: print(str(e))
with cf.ThreadPoolExecutor(6) as p:list(p.map(test,['deepseek-v4p1-flash-1214','inkling-2-mini','qwen4-max','kimi-k3','qwen3p8-2p4t-a95b','minimax-m4']))
