import React, {useEffect, useState} from 'react';

export default function App(){
  const [jobs, setJobs] = useState([]);
  async function fetchJobs(){
    const resp = await fetch('/admin/jobs', {credentials:'include'});
    if(resp.status===401){
      const user = prompt('Admin user');
      const pass = prompt('Admin pass');
      const headers = new Headers();
      headers.set('Authorization','Basic '+btoa(user+':'+pass));
      const r2 = await fetch('/admin/jobs',{headers});
      const data = await r2.json();
      setJobs(data);
      return;
    }
    const data = await resp.json();
    setJobs(data);
  }
  useEffect(()=>{ fetchJobs(); },[]);
  return (<div style={{padding:20}}><h1>Admin Jobs</h1><button onClick={fetchJobs}>Refresh</button>
    <ul>{jobs.map(j=> <li key={j.id}>#{j.id} {j.status} ({j.progress}%)</li>)}</ul>
  </div>)
}
