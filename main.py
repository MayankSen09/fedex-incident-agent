"""Optional FastAPI wrapper (pip install -r requirements.txt; uvicorn main:app). Core works without it via server.py."""
try:
    from fastapi import FastAPI
    import agent, simulator, tools
    app=FastAPI(title="Incident Intelligence Agent — read-only")
    @app.get("/api/scenarios")
    def scenarios(): return simulator.list_scenarios()
    @app.get("/api/tools")
    def tool_list(): return {"read_only_tools":list(tools.READ_ONLY_TOOLS),"write_tools":[]}
    @app.get("/api/score")
    def score(): return agent.score_all()
    @app.get("/api/diagnose/{scenario}")
    def diagnose(scenario:str): return agent.diagnose(scenario)
except ImportError:
    app=None
