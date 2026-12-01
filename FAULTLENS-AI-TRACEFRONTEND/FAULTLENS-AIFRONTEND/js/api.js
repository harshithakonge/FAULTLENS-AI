const API_BASE = "http://127.0.0.1:5000";
const Api = {
  async get(path) {
    const response = await fetch(`${API_BASE}${path}`, {headers:{"Accept":"application/json"}});
    if (!response.ok) throw new Error(`${path} returned ${response.status}`);
    return response.json();
  },
  async loadAll() {
    const paths = ["/api/summary","/api/predictions","/api/fingerprints","/api/root-cause","/api/tfp-rr","/api/propagation"];
    const results = await Promise.allSettled(paths.map(p=>this.get(p)));
    const data={}; paths.forEach((p,i)=>{if(results[i].status==="fulfilled") data[p]=results[i].value;});
    return {data, failed:paths.filter((p,i)=>results[i].status==="rejected")};
  }
};