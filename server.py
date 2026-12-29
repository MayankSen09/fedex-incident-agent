"""Stdlib server: dashboard + JSON API. No dependencies. python3 server.py -> :8000"""
import json,os
from http.server import BaseHTTPRequestHandler,HTTPServer
import agent, simulator, tools
class H(BaseHTTPRequestHandler):
    def send_json(self,obj):
        b=json.dumps(obj,indent=2).encode(); self.send_response(200)
        self.send_header("Content-Type","application/json"); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        p=self.path.strip("/")
        if p in ("","index.html"):
            f=os.path.join(os.path.dirname(__file__),"static","index.html")
            b=open(f,"rb").read(); self.send_response(200); self.send_header("Content-Type","text/html"); self.end_headers(); self.wfile.write(b)
        elif p=="api/scenarios": self.send_json(simulator.list_scenarios())
        elif p=="api/tools": self.send_json({"read_only_tools":list(tools.READ_ONLY_TOOLS),"write_tools":[]})
        elif p=="api/score": self.send_json(agent.score_all())
        elif p.startswith("api/diagnose/"): 
            s=p.split("/")[-1]
            self.send_json(agent.diagnose(s) if s in simulator.list_scenarios() else {"error":"unknown scenario"})
        else: self.send_response(404); self.end_headers()
    def log_message(self,*a): pass
if __name__=="__main__":
    print("http://localhost:8000"); HTTPServer(("0.0.0.0",8000),H).serve_forever()
