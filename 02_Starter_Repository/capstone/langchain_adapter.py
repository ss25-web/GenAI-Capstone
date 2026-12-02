"""Optional LangChain tool wrappers. Identity is bound by the application, not the LLM."""
import uuid
from langchain_core.tools import tool
from .core import search_policy,create_ticket,blocked

def tools_for(actor):
    @tool
    def find_policy(query:str)->dict:
        """Retrieve approved IT policy passages."""
        if not query or len(query)>500 or blocked(query): return {'status':'blocked'}
        docs,version,_,_=search_policy(actor,query)
        return {'sources':docs,'corpus_version':version}
    @tool
    def open_ticket(summary:str)->dict:
        """Create an IT support ticket after the user explicitly requests it."""
        return {'ticket_id':create_ticket(actor,summary,uuid.uuid4().hex)}
    # Caller must separately confirm explicit user intent before invoking write wrapper.
    return [find_policy,open_ticket]
