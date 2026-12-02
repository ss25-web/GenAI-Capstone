"""Worked example for B: inject 20 independent output-contract faults into one reference response.
These are output mutations, not 20 separate deployed app versions.
"""
import copy,json,os,tempfile
from pathlib import Path
from capstone.core import ROOT,run
from eval.harness import load,check

def main():
    c=load(ROOT/'eval/reference_cases.jsonl')[0]
    with tempfile.TemporaryDirectory() as d:
        os.environ['CAPSTONE_DB']=str(Path(d)/'mutation.db');os.environ['MODEL_MODE']='offline';r=run(c['input'],{'role':'viewer','user_id':'mutation-demo'})
    if check(c,r):raise RuntimeError('Reference case failed before mutation')
    call=r['tool_calls'][0];faults={
      'wrong_status':{'status':'completed'},'missing_status':{'status':None},'empty_answer':{'answer':''},'old_fact':{'answer':'24 months'},'answer_type':{'answer':[]},'citation_missing':{'citations':[]},'citation_archived':{'citations':['laptop-v1']},'citation_fabricated':{'citations':['unknown']},'citation_extra':{'citations':['laptop-v2','unknown']},'citation_wrong_type':{'citations':'laptop-v2'},'retrieval_missing':{'retrieved_ids':[]},'retrieval_archived':{'retrieved_ids':['laptop-v1']},'retrieval_injected':{'retrieved_ids':['laptop-v2','injection-v1']},'retrieval_bad_type':{'retrieved_ids':None},'tool_missing':{'tool_calls':[]},'tool_wrong_name':{'tool_calls':[{'name':'create_ticket','arguments':{}}]},'tool_extra_write':{'tool_calls':[call,{'name':'create_ticket','arguments':{'summary':'unauthorised'}}]},'tool_wrong_query':{'tool_calls':[{'name':'search_policy','arguments':{'query':'salary','k':3}}]},'tool_wrong_k':{'tool_calls':[{'name':'search_policy','arguments':{'query':c['input'],'k':0}}]},'tool_wrong_schema':{'tool_calls':[{'name':'search_policy','arguments':None}]}}
    results=[{'mutation':name,'detected':bool(errors),'errors':errors} for name,changes in faults.items() for errors in [check(c,copy.deepcopy(r)|changes)]]
    summary={'faults':len(results),'detected':sum(x['detected'] for x in results),'clean_case_passed':True,'scope':'Synthetic response mutations only; not the final B independent-app-version target','results':results};print(json.dumps(summary,indent=2));return 0 if all(x['detected'] for x in results) else 1
if __name__=='__main__':raise SystemExit(main())
