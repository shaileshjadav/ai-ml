from fastapi import FastAPI, Query
from client.rq_client import q
from queues.worker import process_query
app = FastAPI()


@app.get("/")
def root():
    return {"hello":"world"}

@app.post('/chat')
def chat(query = Query(..., description = "User query")):
    print(q)
    print(process_query)
    job = q.enqueue(process_query, query)
    return { "status":"queued", "job_id":job.id }

@app.get('/job-status')
def chat(job_id = Query(..., description = "Job Id")):
    job = q.fetch_job(job_id=job_id)
    result = job.return_value()
    return {"result":result}
