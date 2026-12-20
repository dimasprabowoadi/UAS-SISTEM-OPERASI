import hashlib, json, os, time
import httpx, redis
from fastapi import FastAPI, HTTPException
from prometheus_client import Counter, Histogram, make_asgi_app
from pydantic import BaseModel
from retriever import Retriever

MODEL_URL = os.getenv('MODEL_URL', 'http://model-service:11434')
MODEL_NAME = os.getenv('MODEL_NAME', 'qwen2.5:0.5b')
TOP_K = int(os.getenv('TOP_K', '3'))
NUM_CTX = int(os.getenv('NUM_CTX', '1024'))
NUM_PREDICT = int(os.getenv('NUM_PREDICT', '200'))
TEMPERATURE = float(os.getenv('TEMPERATURE', '0.1'))
SYNONYMS = json.loads(os.getenv('SYNONYMS', '{}'))

app = FastAPI()
app.mount('/metrics', make_asgi_app())
cache = redis.Redis(host=os.getenv('REDIS_HOST', 'cache-service'), port=6379, decode_responses=True)
retriever = Retriever('index.pkl', synonyms=SYNONYMS)

REQS = Counter('http_requests_total', 'Total permintaan', ['endpoint', 'status', 'cache'])
LATENCY = Histogram('ask_latency_seconds', 'Waktu memproses /ask',
                    buckets=(1, 2, 4, 6, 8, 12, 16, 24, 32, 60))

class Ask(BaseModel):
    question: str

def make_prompt(q, ctx):
    blok = '\n\n'.join('[Halaman ' + str(c['page']) + '] ' + c['text'] for c in ctx)
    return ('Kamu asisten Pedoman Tugas Akhir UNESA. Jawab singkat dalam bahasa Indonesia '
            'HANYA berdasarkan KONTEKS. Jika tidak ada di konteks, jawab: Tidak ditemukan di pedoman. '
            'Sebutkan nomor halaman.\n\nKONTEKS:\n' + blok + '\n\nPERTANYAAN: ' + q + '\nJAWABAN:')

@app.get('/health')
def health():
    return {'status': 'ok'}

@app.post('/ask')
def ask(body: Ask, nocache: bool = False):
    t0 = time.time()
    key = 'q:' + hashlib.sha256(body.question.strip().lower().encode()).hexdigest()
    try:
        cache.incr('stats:total')
        hit = None if nocache else cache.get(key)
    except redis.RedisError:
        hit = None
    if hit:
        REQS.labels('/ask', '200', 'hit').inc()
        return dict(json.loads(hit), cached=True)
    ctx = retriever.search(body.question, TOP_K)
    payload = {'model': MODEL_NAME, 'prompt': make_prompt(body.question, ctx), 'stream': False,
               'options': {'num_ctx': NUM_CTX, 'num_predict': NUM_PREDICT, 'temperature': TEMPERATURE}}
    try:
        resp = httpx.post(MODEL_URL + '/api/generate', json=payload, timeout=180)
        resp.raise_for_status()
    except httpx.HTTPError:
        REQS.labels('/ask', '502', 'miss').inc()
        raise HTTPException(status_code=502, detail='model-service tidak tersedia')
    result = {'answer': resp.json()['response'].strip(),
              'sources': [{'page': c['page'], 'score': round(c['score'], 3)} for c in ctx]}
    if not nocache:
        try:
            cache.setex(key, 3600, json.dumps(result))
        except redis.RedisError:
            pass
    REQS.labels('/ask', '200', 'miss').inc()
    LATENCY.observe(time.time() - t0)
    return dict(result, cached=False)
