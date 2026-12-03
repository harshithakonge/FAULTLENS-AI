import axios from 'axios';
const client=axios.create({baseURL:import.meta.env.VITE_API_BASE_URL||'',timeout:30000,headers:{'Content-Type':'application/json'}});
export const get=async path=>(await client.get(path)).data;
export const post=async(path,body={})=>(await client.post(path,body)).data;
export const errorMessage=e=>e?.response?.data?.error||e?.message||'Unable to reach the Flask backend.';
export const endpoints={
 predictions:()=>get('/api/predictions'),summary:()=>get('/api/summary'),fingerprints:()=>get('/api/fingerprints'),tfp:()=>get('/api/tfp-rr'),propagation:()=>get('/api/propagation'),rootCause:()=>get('/api/root-cause'),simulationHistory:()=>get('/api/simulation-history'),simulationSummary:()=>get('/api/simulation-summary'),invisible:()=>get('/api/invisible-problem-detector'),navigator:()=>get('/api/debugging-decision-navigator'),ai:q=>post('/api/ai-debug',{question:q}),simulate:(kind,payload)=>post(`/api/simulate/${kind}`,payload),dependency:payload=>post('/api/dependency-graph',payload)
};
