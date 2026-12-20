import subprocess, sys
subprocess.run([sys.executable, 'scripts/extract_chunks.py',
                'data/pedoman-tugas-akhir.pdf', 'data/chunks.json'], check=True)
subprocess.run([sys.executable, 'scripts/build_index.py'], check=True)
print('reindex selesai')