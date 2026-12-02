"""Optional stdio MCP server, read-only unless operator enables a write-capable identity."""
import os,uuid
from mcp.server.fastmcp import FastMCP
from .core import identity,search_policy,create_ticket,blocked
mcp=FastMCP('capstone-it-desk')
# In stdio, process configuration is the trust boundary. No caller-supplied role.
ACTOR=identity(os.getenv('MCP_TOKEN',os.getenv('VIEWER_TOKEN','demo-viewer')))
@mcp.tool()
def find_policy(query:str)->dict:
    if not query or len(query)>500 or blocked(query): return {'status':'blocked'}
    docs,version,_,_=search_policy(ACTOR,query); return {'status':'ok','corpus_version':version,'sources':[{'id':d['id'],'text':d['text']} for d in docs]}
@mcp.tool()
def open_ticket(summary:str)->dict:
    try: return {'status':'completed','ticket_id':create_ticket(ACTOR,summary,uuid.uuid4().hex)}
    except (PermissionError,ValueError): return {'status':'blocked'}
if __name__=='__main__': mcp.run(transport='stdio')
