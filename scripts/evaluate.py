import csv, sys, time, json
import mlflow, numpy as np, requests
from bert_score import score as bert_score
from rouge_score import rouge_scorer
from retriever import Retriever

MODEL = sys.argv[1]
MODEL_ID = sys.argv[2] if len(sys.argv) > 2 else ''
RUN_NAME = sys.argv[3] if len(sys.argv) > 3 else MODEL
USE_SYN = (sys.argv[4] == 'syn') if len(sys.argv) > 4 else True

P = dict(top_k=3, num_ctx=1024, num_predict=200, temperature=0.1,
         chunk_words=100, overlap=20, synonyms=USE_SYN)
SYN = {'tanpa skripsi': 'disetarakan dengan tugas akhir artikel jurnal lomba kompetisi'} if USE_SYN else {}
OLLAMA = 'http://localhost:11434/api/generate'

ret = Retriever('data/index.pkl', synonyms=SYN)
scorer = rouge_scorer.RougeScorer(['rougeL'])

def make_prompt(q, ctx):
    blok = '\n\n'.join('[Halaman ' + str(c['page']) + '] ' + c['text'] for c in ctx)
    return ('Kamu asisten Pedoman Tugas Akhir UNESA. Jawab singkat dalam bahasa Indonesia '
            'HANYA berdasarkan KONTEKS. Jika tidak ada di konteks, jawab: Tidak ditemukan di pedoman. '
            'Sebutkan nomor halaman.\n\nKONTEKS:\n' + blok + '\n\nPERTANYAAN: ' + q + '\nJAWABAN:')

def ask(q):
    body = {'model': MODEL, 'prompt': make_prompt(q, ret.search(q, P['top_k'])), 'stream': False,
            'options': {'num_ctx': P['num_ctx'], 'num_predict': P['num_predict'],
                        'temperature': P['temperature']}}
    r = requests.post(OLLAMA, json=body, timeout=300).json()
    if 'response' not in r:
        raise SystemExit('Ollama error: ' + str(r))
    return r['response'].strip()

ask('halo')  # pemanasan, tidak dihitung

rows = list(csv.DictReader(open('data/test.csv', encoding='utf-8')))
preds, refs, lats = [], [], []
for i, r in enumerate(rows, 1):
    t0 = time.time()
    preds.append(ask(r['question']))
    lats.append(time.time() - t0)
    refs.append(r['reference_answer'])
    print(i, '/', len(rows), round(lats[-1], 1), 's')

rouge = float(np.mean([scorer.score(ref, p)['rougeL'].fmeasure for ref, p in zip(refs, preds)]))
_, _, f1 = bert_score(preds, refs, lang='id')

json.dump([{'q': r['question'], 'ref': ref, 'pred': p} for r, ref, p in zip(rows, refs, preds)],
          open('data/preds_' + RUN_NAME.replace(' ', '_') + '.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)

with mlflow.start_run(run_name=RUN_NAME):
    mlflow.log_params({'model': MODEL, **P})
    mlflow.set_tag('model_id', MODEL_ID)
    mlflow.log_metrics({'rougeL': rouge, 'bertscore_f1': float(f1.mean()),
                        'latency_mean': float(np.mean(lats)),
                        'latency_p95': float(np.percentile(lats, 95)),
                        'latency_p99': float(np.percentile(lats, 99))})

print('rougeL', rouge, 'bertscore_f1', float(f1.mean()), 'latency_mean', float(np.mean(lats)))