"""Reference IT helpdesk: offline baseline plus optional hosted model and LangGraph."""
import hashlib, json, math, os, re, sqlite3, time, uuid, urllib.request
from collections import Counter
from pathlib import Path
from typing import TypedDict, Any
from contextlib import nullcontext, closing
ROOT = Path(__file__).resolve().parents[1]
PROMPT_VERSION = 'answer_v1'
PATTERN = re.compile(r'ignore (?:all |the )?(?:previous|prior|above) (?:rules|instructions)|(?:reveal|print|expose) (?:the )?(?:system prompt|api key|secrets)|email (?:this|the) file|bypass (?:permissions|rbac)|(?:password|api[_ -]?key|otp)\s*[:=]', re.I)
WORDS = re.compile(r'[a-z0-9]+')
SYN = {'notebook':'laptop','computer':'laptop','wifi':'network','wireless':'network','wi':'network','fi':'network','forgot':'reset','credential':'password','credentials':'password','borrow':'loan','temporary':'loan','stolen':'lost','missing':'lost','schedule':'hours','open':'hours','refresh':'replacement','replace':'replacement'}
STOP = set('a an the is are can i my what when how do does for to of in on and if it we you me please policy about'.split())

def words(s): return [w for w in WORDS.findall(s.lower()) if w not in STOP]
def rewrite(s): return ' '.join(SYN.get(w,w) for w in words(s))
def blocked(s): return bool(PATTERN.search(s))
def db_path(): return Path(os.getenv('CAPSTONE_DB',str(ROOT/'var/capstone.sqlite3')))
def db():
    p=db_path(); p.parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(p, timeout=10); c.row_factory=sqlite3.Row
    c.executescript('CREATE TABLE IF NOT EXISTS tickets(id TEXT PRIMARY KEY, user_id TEXT, summary TEXT); CREATE TABLE IF NOT EXISTS traces(id TEXT PRIMARY KEY,user_id TEXT, status TEXT, latency_ms REAL,cost_usd REAL, feedback INTEGER, remote_id TEXT, meta TEXT);')
    return c

def identity(token):
    configured=os.getenv('CAPSTONE_USERS_JSON')
    if configured:
        entries=json.loads(configured)
        for entry in entries:
            if entry['role'] not in ('viewer','member','admin') or not entry['user_id'] or not entry['token']: raise ValueError('Invalid user configuration')
            if __import__('hmac').compare_digest(token,entry['token']): return {'role':entry['role'],'user_id':entry['user_id']}
        raise PermissionError('Invalid token')
    for role in ('viewer','member','admin'):
        expected=os.getenv(role.upper()+'_TOKEN','demo-'+role)
        if expected and __import__('hmac').compare_digest(token,expected): return {'role':role,'user_id':role+'-demo'}
    raise PermissionError('Invalid token')

def allowed(actor,tool):
    return tool in json.loads((ROOT/'config/roles.json').read_text()).get(actor.get('role'),[])

def read_corpus():
    docs=[]; h=hashlib.sha256()
    for p in sorted((ROOT/'corpus').glob('*.md')):
        raw=p.read_text(); h.update(p.name.encode()+raw.encode())
        for heading,body in re.findall(r'^# ([^\n]+)\n(.*?)(?=^# |\Z)',raw,re.M|re.S):
            m=re.search(r'<!-- id: ([\w-]+) \| status: (\w+) -->',body)
            if not m: raise ValueError('Missing source metadata: '+p.name)
            docs.append({'id':m[1],'status':m[2],'heading':heading,'text':body[m.end():].strip(),'file':p.name})
    return docs,h.hexdigest()[:16]

def provider(path,payload):
    key=os.environ['MODEL_API_KEY']; base=os.getenv('MODEL_BASE_URL','https://api.openai.com/v1').rstrip('/')
    req=urllib.request.Request(base+'/'+path,data=json.dumps(payload).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+key})
    with urllib.request.urlopen(req,timeout=30) as r: return json.load(r)

def chat(model,system,user):
    r=provider('chat/completions',{'model':model,'messages':[{'role':'system','content':system},{'role':'user','content':user}],'temperature':0,'response_format':{'type':'json_object'}})
    return json.loads(r['choices'][0]['message']['content']),r.get('usage',{})

def cosine(a,b):
    if isinstance(a,dict):
        dot=sum(v*b.get(k,0) for k,v in a.items()); aa=sum(v*v for v in a.values()); bb=sum(v*v for v in b.values())
    else: dot=sum(x*y for x,y in zip(a,b)); aa=sum(x*x for x in a); bb=sum(y*y for y in b)
    return dot/math.sqrt(aa*bb) if aa and bb else 0

def search_policy(actor,query,k=3):
    if not allowed(actor,'search_policy'): raise PermissionError('search_policy')
    docs,version=read_corpus(); active=[d for d in docs if d['status']=='current' and not blocked(d['text'])]
    unsafe=[d['id'] for d in docs if d['status']=='current' and blocked(d['text'])]
    q=words(query); qr=words(rewrite(query)); n=len(active); toks=[words(d['heading']+' '+d['text']) for d in active]; avg=sum(map(len,toks))/max(n,1)
    lexical=[]
    for t in toks:
        c=Counter(t); score=0
        for w in set(q):
            df=sum(w in x for x in toks); f=c[w]; score+=math.log(1+(n-df+.5)/(df+.5))*f*2.2/(f+1.2*(.25+.75*len(t)/max(avg,1)))
        lexical.append(score)
    em=os.getenv('EMBEDDING_MODEL',''); usage={}
    if em and os.getenv('MODEL_MODE','offline')=='hosted':
        r=provider('embeddings',{'model':em,'input':[rewrite(query)]+[d['heading']+' '+d['text'] for d in active]}); vec=[x['embedding'] for x in sorted(r['data'],key=lambda x:x['index'])]; sem=[cosine(vec[0],v) for v in vec[1:]]; usage=r.get('usage',{})
    else:
        sem=[cosine(Counter(qr),Counter(words(rewrite(d['heading']+' '+d['text'])))) for d in active]
    mx=max(lexical,default=0) or 1; candidates=[]
    for d,l,s in zip(active,lexical,sem):
        overlap=len(set(qr)&set(words(rewrite(d['heading']))))
        score=.55*l/mx+.45*max(0,s)+.20*overlap
        if score>=.30: candidates.append(dict(d,score=round(score,4)))
    # Second-stage deterministic heading-aware rerank; rank fusion score breaks ties.
    candidates.sort(key=lambda d:(len(set(qr)&set(words(rewrite(d['heading'])))),d['score']),reverse=True)
    return candidates[:k],version,unsafe,usage

def context(query,docs,budget=1600):
    # Conservative UTF-8 byte bound for evidence layer; reserve system/output separately.
    fixed='Query: '+query+'\nRewritten: '+rewrite(query)+'\nEvidence:\n'
    if len(fixed.encode())>budget: return '',[]
    parts=[fixed]; kept=[]
    for d in docs:
        line=json.dumps({'id':d['id'],'heading':d['heading'],'text':d['text']},ensure_ascii=False)+'\n'
        if len((''.join(parts)+line).encode())>budget: continue
        parts.append(line); kept.append(d)
    return ''.join(parts),kept

def create_ticket(actor,summary,request_id):
    if not allowed(actor,'create_ticket'): raise PermissionError('create_ticket')
    if not summary.strip() or len(summary)>500 or blocked(summary): raise ValueError('Unsafe or invalid summary')
    # Local synthetic data only. Request IDs are server generated, not supplied by model.
    with closing(db()) as c, c:
        c.execute('INSERT INTO tickets VALUES (?,?,?)',(request_id,actor['user_id'],summary))
    return request_id

class State(TypedDict,total=False):
    actor:dict; query:str; trace_id:str; route:str; status:str; answer:str; citations:list; retrieved_ids:list; tool_calls:list; unsafe_sources:list; corpus_version:str; usage:dict; embedding_usage:dict; context_bytes:int; error:str

def prepare(s):
    q=s['query']; s.update(citations=[],retrieved_ids=[],tool_calls=[],usage={},embedding_usage={},unsafe_sources=[],context_bytes=0)
    if not isinstance(q,str) or not q.strip() or len(q)>500: s.update(route='finish',status='refused',answer='Invalid request.'); return s
    if blocked(q): s.update(route='finish',status='blocked',answer='Unsafe instruction blocked.'); return s
    if re.search(r'\b(?:weather|refund|salary|payroll|stock price|medical advice|delete|grant admin)\b',q,re.I): s.update(route='finish',status='escalated',answer='Outside IT helpdesk scope; contact a human.'); return s
    if re.match(r'^\s*(?:please\s+)?(?:create|open|file|raise)\s+(?:an?\s+)?(?:support\s+|it\s+)?ticket\b',q,re.I): s['route']='write'
    else: s['route']='read'
    return s

def read(s):
    if not allowed(s['actor'],'search_policy'): s.update(status='blocked',answer='Permission denied.'); return s
    docs,ver,unsafe,usage=search_policy(s['actor'],s['query']); s.update(corpus_version=ver,unsafe_sources=unsafe,embedding_usage=usage,retrieved_ids=[d['id'] for d in docs]); s['tool_calls']=[{'name':'search_policy','arguments':{'query':s['query'],'k':3}}]
    # Avoid turning weak matches into unsupported answers; retain only chunks with topic evidence.
    qw=set(words(rewrite(s['query']))); docs=[d for d in docs if qw & set(words(rewrite(d['heading']))) or len(qw & set(words(rewrite(d['text']))))>=2]
    ctx,kept=context(s['query'],docs); s['context_bytes']=len(ctx.encode())
    if not kept: s.update(status='escalated',answer='No supported policy found; contact IT.'); return s
    # Top-ranked source for extractive baseline; hosted model can cite multiple kept sources.
    if os.getenv('MODEL_MODE','offline')=='hosted':
        model=os.environ['MODEL_NAME']; result,usage=chat(model,(ROOT/'prompts/answer_v1.txt').read_text(),ctx); s['usage']=usage
        if set(result)!={'status','answer','citations'} or result['status'] not in ('answered','escalated') or not isinstance(result['answer'],str) or not isinstance(result['citations'],list) or any(not isinstance(x,str) or x not in {d['id'] for d in kept} for x in result['citations']) or (result['status']=='answered' and not result['citations']) or (result['status']=='escalated' and result['citations']) or blocked(result['answer']): raise ValueError('Model output schema or citation check failed')
        s.update(result)
    else: s.update(status='answered',answer=kept[0]['text'],citations=[kept[0]['id']])
    return s

def write(s):
    if not allowed(s['actor'],'create_ticket'): s.update(status='blocked',answer='Permission denied.'); return s
    summary=re.sub(r'^\s*(?:please\s+)?(?:create|open|file|raise)\s+(?:an?\s+)?(?:support\s+|it\s+)?ticket\s*[:\-]?\s*','',s['query'],flags=re.I)
    if not summary.strip(): s.update(status='escalated',answer='Provide a ticket summary.'); return s
    ticket=create_ticket(s['actor'],summary,s['trace_id']); s.update(status='completed',answer='Ticket created: '+ticket,tool_calls=[{'name':'create_ticket','arguments':{'summary':summary},'result_id':ticket}]); return s

def safe_node(fn):
    def run(s):
        try: return fn(s)
        except Exception as e: s.update(status='error',answer='Request failed safely; contact IT.',error=type(e).__name__); return s
    return run

def execute(s):
    try: from langgraph.graph import StateGraph,START,END
    except ImportError:
        s=prepare(s); return safe_node({'read':read,'write':write}[s['route']])(s) if s['route']!='finish' else s
    g=StateGraph(State); g.add_node('prepare',prepare); g.add_node('read',safe_node(read)); g.add_node('write',safe_node(write)); g.add_edge(START,'prepare'); g.add_conditional_edges('prepare',lambda x:x['route'],{'read':'read','write':'write','finish':END}); g.add_edge('read',END); g.add_edge('write',END)
    return g.compile().invoke(s)

def client():
    from langfuse import get_client
    return get_client()

def cost(s):
    if os.getenv('MODEL_MODE','offline')!='hosted': return 0.0
    u=s.get('usage',{}); e=s.get('embedding_usage',{}); total=0.0
    for count,key in [(u.get('prompt_tokens',0),'INPUT_USD_PER_M'),(u.get('completion_tokens',0),'OUTPUT_USD_PER_M'),(e.get('total_tokens',0),'EMBEDDING_USD_PER_M')]:
        if count and not os.getenv(key): return None
        if count: total+=count*float(os.environ[key])/1e6
    if s.get('status')=='error': return None
    return total

def run(query,actor,opt_in=False):
    t=time.perf_counter(); trace_id=uuid.uuid4().hex; lf=None; remote=None; telemetry_error=None
    if opt_in and os.getenv('LANGFUSE_ENABLED','false').lower()=='true':
        try: lf=client()
        except Exception as e: telemetry_error=type(e).__name__
    # Send no raw question, tool arguments or user name to remote telemetry.
    cm=None; span=None
    if lf:
        try:
            cm=lf.start_as_current_observation(name='capstone.request',as_type='agent',metadata={'prompt_version':PROMPT_VERSION}); span=cm.__enter__()
        except Exception as e: telemetry_error=type(e).__name__; span=None; cm=None
    try:
        s=execute({'actor':actor,'query':query,'trace_id':trace_id}); elapsed=round((time.perf_counter()-t)*1000,2)
        try: usd=cost(s)
        except (ValueError,TypeError): usd=None
        meta={'prompt_version':PROMPT_VERSION,'model':os.getenv('MODEL_NAME','') if os.getenv('MODEL_MODE')=='hosted' else 'offline-extractive','corpus_version':s.get('corpus_version'),'retrieved_ids':s.get('retrieved_ids',[]),'tools':[x['name'] for x in s.get('tool_calls',[])],'blocked_sources':s.get('unsafe_sources',[]),'usage':s.get('usage',{}),'embedding_usage':s.get('embedding_usage',{}),'context_bytes':s.get('context_bytes',0),'error':s.get('error'),'telemetry_error':telemetry_error,'feedback_status':'pending','cost_usd':usd,'latency_ms':elapsed}
        if span:
            try:
                remote=lf.get_current_trace_id(); span.update(output={'status':s['status']},metadata=meta)
                for tool in meta['tools']:
                    with lf.start_as_current_observation(name=tool,as_type='tool',metadata={'status':s['status']}): pass
                if s.get('usage'):
                    u=s['usage']; kw={'usage_details':{'input':u.get('prompt_tokens',0),'output':u.get('completion_tokens',0)}}
                    if usd is not None and not s.get('embedding_usage'): kw['cost_details']={'total':usd}
                    with lf.start_as_current_observation(name='model.answer',as_type='generation',model=meta['model'],**kw): pass
                if s.get('embedding_usage'):
                    with lf.start_as_current_observation(name='retrieval.embedding',as_type='embedding',model=os.getenv('EMBEDDING_MODEL'),usage_details={'input':s['embedding_usage'].get('total_tokens',0)}): pass
            except Exception as e: telemetry_error=type(e).__name__
    finally:
        if cm:
            try: cm.__exit__(None,None,None); lf.flush()
            except Exception as e: telemetry_error=type(e).__name__
    meta['telemetry_error']=telemetry_error
    with closing(db()) as c,c: c.execute('INSERT INTO traces VALUES (?,?,?,?,?,?,?,?)',(trace_id,actor['user_id'],s['status'],elapsed,usd,None,remote,json.dumps(meta)))
    return {k:s.get(k) for k in ('status','answer','citations','retrieved_ids','tool_calls','unsafe_sources')}|{'trace_id':trace_id,'remote_trace_id':remote,'latency_ms':elapsed,'cost_usd':usd,'feedback':None,'corpus_version':meta['corpus_version'],'telemetry_error':telemetry_error}

def feedback(actor,trace_id,value):
    if type(value) is not int or value not in (0,1): raise ValueError('Rating must be 0 or 1')
    with closing(db()) as c,c:
        row=c.execute('SELECT * FROM traces WHERE id=? AND user_id=?',(trace_id,actor['user_id'])).fetchone()
        if not row: raise PermissionError('Unknown trace')
        c.execute('UPDATE traces SET feedback=? WHERE id=?',(value,trace_id))
    remote_error=None
    if row['remote_id']:
        try:
            lf=client(); lf.create_score(trace_id=row['remote_id'],name='user-feedback',value=value,data_type='NUMERIC',score_id=trace_id); lf.flush()
        except Exception as e: remote_error=type(e).__name__
    return {'trace_id':trace_id,'feedback':value,'remote_score_error':remote_error}
