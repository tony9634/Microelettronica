import os
from lcapy import Circuit, s, t

a = Circuit('txline1.sch')

# output path
base = os.path.dirname(os.path.abspath(__file__))  # cartella di script.py
outdir = os.path.join(base, '..', '..', 'Image', '5_MecStatistica')
os.makedirs(outdir, exist_ok=True)

outfile = os.path.join(outdir, '5_CoaxialCircuit.tex')

print("Working dir:", os.getcwd())
print("Absolute save path:", os.path.abspath(outfile))

# genera il file LaTeX
a.draw(outfile)

# --- rimozione preambolo e begin/end document ---
with open(outfile, 'r', encoding='utf-8') as f:
    lines = f.readlines()

clean_lines = []
inside_document = False

for line in lines:
    if r'\begin{document}' in line:
        inside_document = True
        continue
    if r'\end{document}' in line:
        inside_document = False
        continue
    if inside_document:
        clean_lines.append(line)

with open(outfile, 'w', encoding='utf-8') as f:
    f.writelines(clean_lines)

print("Preambolo e begin/end document rimossi.")
