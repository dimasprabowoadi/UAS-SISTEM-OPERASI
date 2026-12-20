from retriever import Retriever

SYN = {'tanpa skripsi': 'disetarakan dengan tugas akhir artikel jurnal lomba kompetisi'}

for name, syn in [('tanpa sinonim', None), ('dengan sinonim', SYN)]:
    print('==', name)
    r = Retriever('data/index.pkl', synonyms=syn)
    for c in r.search('Bagaimana cara lulus tanpa skripsi?'):
        print(c['page'], round(c['score'], 3), c['text'][:100])