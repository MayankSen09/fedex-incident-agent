"""Append-only SHA-256 chained evidence ledger (tamper-evident, replayable)."""
import hashlib, json
class Ledger:
    def __init__(self): self.entries=[]; self.prev="GENESIS"
    def append(self,event,payload):
        body={"seq":len(self.entries),"event":event,"payload":payload,"prev":self.prev}
        h=hashlib.sha256(json.dumps(body,sort_keys=True).encode()).hexdigest()
        body["hash"]=h; self.entries.append(body); self.prev=h; return h
    def verify(self):
        prev="GENESIS"
        for e in self.entries:
            body={k:e[k] for k in ("seq","event","payload","prev")}
            if e["prev"]!=prev: return False
            if hashlib.sha256(json.dumps(body,sort_keys=True).encode()).hexdigest()!=e["hash"]: return False
            prev=e["hash"]
        return True
