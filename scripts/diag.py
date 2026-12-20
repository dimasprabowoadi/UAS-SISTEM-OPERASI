import requests
from retriever import Retriever

SYN = {'tanpa skripsi': 'disetarakan dengan tugas akhir artikel jurnal lomba kompetisi'}
ret = Retriever('data/index.pkl', synonyms=SYN)
q = 'Bagaimana cara lulus tanpa skripsi?'
ctx = ret.search(q, 3)
blok = '\n\n'.join('[Halaman ' + str(c['page']) + '] ' + c['text'] for c in ctx)

prompts = {
 'A tanpa klausa menolak':
   'Jawab pertanyaan berdasarkan KONTEKS berikut, dalam bahasa Indonesia, maksimal 2 kalimat.'
   '\n\nKONTEKS:\n' + blok + '\n\nPERTANYAAN: ' + q + '\nJAWABAN:',
 'B menolak hanya bila benar-benar kosong':
   'Jawab pertanyaan berdasarkan KONTEKS berikut, dalam bahasa Indonesia, maksimal 2 kalimat. '
   'Tulis "Tidak ditemukan di pedoman." HANYA jika tidak ada satu pun kalimat di konteks yang berkaitan dengan pertanyaan.'
   '\n\nKONTEKS:\n' + blok + '\n\nPERTANYAAN: ' + q + '\nJAWABAN:',
 'C pertanyaan di depan':
   'PERTANYAAN: ' + q + '\n\nKONTEKS:\n' + blok +
   '\n\nJawab pertanyaan di atas dari konteks, bahasa Indonesia, maksimal 2 kalimat. '
   'Jika konteks sama sekali tidak berkaitan, tulis: Tidak ditemukan di pedoman.\nJAWABAN:',
}

for name, p in prompts.items():
    r = requests.post('http://localhost:11434/api/generate', json={
        'model': 'qwen2.5:0.5b', 'prompt': p, 'stream': False,
        'options': {'num_ctx': 1024, 'num_predict': 200, 'temperature': 0.1}}).json()
    print('==', name, '| token prompt:', r.get('prompt_eval_count'))
    print(r['response'][:250], '\n')