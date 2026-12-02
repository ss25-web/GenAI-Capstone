import csv,sys
from contextlib import closing
from capstone.core import db
with closing(db()) as c:
    rows=c.execute('SELECT id,user_id,status,latency_ms,cost_usd,feedback,remote_id FROM traces ORDER BY rowid').fetchall()
w=csv.writer(sys.stdout);w.writerow(['trace_id','pseudonymous_user_id','status','latency_ms','cost_usd','feedback','remote_trace_id']);w.writerows(rows)
