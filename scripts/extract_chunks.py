import json, re, sys
from pypdf import PdfReader

pdf_path, out_path = sys.argv[1], sys.argv[2]
CHUNK_WORDS, OVERLAP = 100, 20
chunks = []

for page_no, page in enumerate(PdfReader(pdf_path).pages, start=1):
    text = re.sub(r'\s+', ' ', page.extract_text() or '').strip()
    if not text:
        print('halaman', page_no, 'kosong (mungkin hasil scan)')
        continue
    words = text.split()
    for start in range(0, len(words), CHUNK_WORDS - OVERLAP):
        chunks.append({'id': len(chunks), 'page': page_no,
                       'text': ' '.join(words[start:start + CHUNK_WORDS])})
        if start + CHUNK_WORDS >= len(words):
            break

json.dump(chunks, open(out_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(chunks), 'potongan')