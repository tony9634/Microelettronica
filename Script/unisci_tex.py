import os 
import re 
import argparse 
import shutil 
import subprocess 
from PIL import Image 

try: 
    import fitz  # PyMuPDF
except ImportError: 
    print("⚠️  Nota: PyMuPDF (fitz) non installato. Verrà usato Ghostscript per PDF/EPS.") 
    fitz = None 

# --- CONFIGURAZIONE REGEX --- 

TEX_COMMAND_PATTERN = re.compile( 
    r'^\s*(?<!%)(\\(input|include)\s*\{(.*?)\}|\\(input|include)\s+(.*?)\s*$)', 
    re.MULTILINE 
) 

IMG_COMMAND_PATTERN = re.compile( 
    r'\\(includegraphics|includesvg)\s*(\[.*?\])?\s*\{(.*?)\}',
    re.IGNORECASE 
) 

# Riconosce sia {tikzpicture} che {circuitikz}
TIKZ_PATTERN = re.compile( 
    r'\\begin\{(tikzpicture|circuitikz)\}.*?\\end\{(tikzpicture|circuitikz)\}', 
    re.DOTALL | re.IGNORECASE 
) 

# Riconosce \resizebox o \scalebox che avvolgono un \input di un file TikZ
RESIZEBOX_INPUT_PATTERN = re.compile(
    r'(\\(resizebox|scalebox)\s*\{.*?\}\s*\{.*?\}\s*\{\s*\%?\s*)' 
    r'(\\(input|include)\s*\{(.*?)\}\s*\%?\s*)' 
    r'(\s*\}?)', 
    re.DOTALL | re.IGNORECASE
)

# Riconosce TikZ inline (già presente nel testo) con eventuale wrapper
TIKZ_WRAPPER_PATTERN = re.compile(
    r'(\\(?:resizebox|scalebox)\s*\{.*?\}\s*\{.*?\}\s*\{\s*\%?\s*)?' 
    r'(\\begin\{(?:tikzpicture|circuitikz)\}.*?\\end\{(?:tikzpicture|circuitikz)\})'                      
    r'(\s*\}?)?',                             
    re.DOTALL | re.IGNORECASE
)

TIKZ_TEMPLATE = r""" 
\documentclass[border=0mm]{standalone}

% --- Lingua e Codifica ---
\usepackage[italian]{babel}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}

% --- Font (Uniformi al documento principale) ---
\usepackage{lmodern}
\usepackage{newcent} % New Century Schoolbook
\linespread{1.08}

% --- Microtipografia (disattivata come nel file originale) ---
\usepackage[protrusion=false,expansion=false]{microtype}

% --- Matematica e Simboli ---
\usepackage{amsmath,amssymb,mathtools,esint}
\usepackage{siunitx}

% --- Colori ---
\usepackage{xcolor}
\definecolor{darkgreen}{rgb}{0,0.5,0}

% --- TikZ e CircuiTikZ ---
\usepackage{tikz}
\usepackage{tikz-3dplot}
\usepackage{circuitikz}

% --- Librerie TikZ caricate nel main ---
\usetikzlibrary{backgrounds, angles, quotes, calc, positioning, shapes.geometric, patterns}
\usetikzlibrary{decorations.pathmorphing, decorations.markings}

% --- Impostazioni 3D ---
\tdplotsetmaincoords{70}{120}

% --- PGFPlots e Grafici ---
\usepackage{pgfplots}
\usepackage{pgf-spectra}
\pgfplotsset{
  compat=newest,
  /pgf/number format/1000 sep={},
  legend image code/.code={
    \draw[mark repeat=2,mark phase=2]
    plot coordinates {(0cm,0cm) (0.22cm,0cm) (0.44cm,0cm)};
  }
}

% --- Comandi Personalizzati ---
\newcommand{\gbar}{\mathrlap{\raisebox{0.5ex}{\rule{0.5em}{0.1pt}}}\gamma}
\newcommand{\bra}[1]{\left\langle #1 \right|}
\newcommand{\ket}[1]{\left| #1 \right\rangle}
\newcommand{\braket}[2]{\left\langle #1 \middle| #2 \right\rangle}
%Da qui in poi inizia il documento.
\begin{document} 
% TIKZ_CODE_HERE % 
\end{document} 
""" 

# --- LOGICA DI CONVERSIONE --- 

def converti_con_ghostscript(source_path, target_path):
    try:
        cmd = [
            'gs', '-dSAFER', '-dBATCH', '-dNOPAUSE', '-dEPSCrop',
            '-r600', '-sDEVICE=png16m', f'-sOutputFile={target_path}', source_path
        ]
        subprocess.run(cmd, capture_output=True, check=True)
        return True
    except:
        return False

def converti_e_salva_immagine(source_path, target_base_dir, relative_path_img): 
    relative_path_png = os.path.splitext(relative_path_img)[0] + ".png" 
    target_path = os.path.join(target_base_dir, relative_path_png) 
    os.makedirs(os.path.dirname(target_path), exist_ok=True) 
     
    if os.path.exists(target_path): 
        return relative_path_png 
        
    if not os.path.exists(source_path): 
        print(f"      ❌ Errore: File sorgente non trovato -> {source_path}")
        return relative_path_img  
 
    source_ext = os.path.splitext(source_path)[1].lower()
    
    # --- NUOVO: Gestione SVG ---
    if source_ext == '.svg':
        # Prova Inkscape
        try:
            subprocess.run(['inkscape', '--export-type=png', f'--export-filename={target_path}', source_path], 
                           capture_output=True, check=True)
            print(f"      ✅ [Inkscape] Convertito: {os.path.basename(source_path)} -> PNG")
            return relative_path_png
        except:
            # Fallback su ImageMagick
            try:
                subprocess.run(['magick', source_path, target_path], capture_output=True, check=True)
                print(f"      ✅ [Magick] Convertito: {os.path.basename(source_path)} -> PNG")
                return relative_path_png
            except:
                print(f"      ⚠️  Errore: Inkscape/Magick non trovati per SVG.")
    
    # Gestione specifica EPS e PDF
    if source_ext in ('.eps', '.pdf'):
        # 1. Prova Ghostscript
        if converti_con_ghostscript(source_path, target_path):
            print(f"      ✅ [GS] Convertito: {os.path.basename(source_path)} -> PNG")
            return relative_path_png
            
        # 2. Prova PyMuPDF
        if fitz:
            try: 
                doc = fitz.open(os.path.abspath(source_path)) 
                pix = doc.load_page(0).get_pixmap(matrix=fitz.Matrix(6,6), alpha=False)
                pix.save(target_path) 
                doc.close()
                print(f"      ✅ [PyMuPDF] Convertito: {os.path.basename(source_path)} -> PNG")
                return relative_path_png 
            except Exception as e:
                print(f"      ⚠️  [PyMuPDF] Fallito su {os.path.basename(source_path)}: {e}")

    # Gestione Immagini Standard via PIL
    if source_ext not in ('.eps', '.pdf'):
        try: 
            img = Image.open(source_path) 
            img.convert('RGB').save(target_path, 'PNG') 
            print(f"      ✅ [PIL] Convertito: {os.path.basename(source_path)} -> PNG")
            return relative_path_png 
        except Exception as e: 
            print(f"      ⚠️  [PIL] Errore su {os.path.basename(source_path)}: {e}")

    # Fallback Finale: Copia file originale
    print(f"      🚩 Fallback: Copia originale {os.path.basename(source_path)}")
    target_orig = os.path.join(target_base_dir, relative_path_img)
    os.makedirs(os.path.dirname(target_orig), exist_ok=True)
    shutil.copy2(source_path, target_orig)
    return relative_path_img  

def processa_tikz_block(tikz_code, output_dir, index, parent_file_path, base_source_dir): 
    if not tikz_code: return None
    
    rel_parent = os.path.relpath(os.path.dirname(parent_file_path), base_source_dir) 
    rel_parent = rel_parent if rel_parent != '.' else '' 
    diagram_name = f"{os.path.splitext(os.path.basename(parent_file_path))[0]}_tikz_{index}" 
     
    temp_dir = os.path.join(output_dir, "temp_tikz") 
    os.makedirs(temp_dir, exist_ok=True) 
    temp_tex = os.path.join(temp_dir, f"temp_{diagram_name}.tex") 
    temp_pdf = os.path.join(temp_dir, f"temp_{diagram_name}.pdf") 
     
    print(f"      🎨 Rendering TikZ/CircuitikZ #{index}...") 

    with open(temp_tex, 'w', encoding='utf-8') as f: 
        f.write(TIKZ_TEMPLATE.replace('% TIKZ_CODE_HERE %', str(tikz_code))) 
    
    try: 
        subprocess.run(['pdflatex', '-interaction=nonstopmode', '-output-directory', temp_dir, temp_tex], 
                       capture_output=True, check=True, timeout=60) 
        new_png = converti_e_salva_immagine(temp_pdf, output_dir, os.path.join(rel_parent, f"{diagram_name}.pdf"))
        return new_png
    except Exception as e: 
        print(f"      ❌ Errore compilazione TikZ: {e}") 
        return None 

# --- LOGICA DI UNIFICAZIONE --- 

def unisci_file_tex(main_file_path, output_dir): 
    os.makedirs(output_dir, exist_ok=True) 
    base_dir = os.path.dirname(os.path.abspath(main_file_path)) 
    output_file_path = os.path.join(output_dir, f"unito_{os.path.basename(main_file_path)}") 
 
    def resolve_path(rel_path, b_dir): 
        exts = ['', '.pdf', '.eps', '.png', '.jpg', '.tex']
        for ext in exts:
            p = os.path.join(b_dir, rel_path + (ext if not rel_path.endswith(ext) else ""))
            if os.path.exists(p): return p, os.path.relpath(p, b_dir)
        return os.path.join(b_dir, rel_path), rel_path
 
    def process_file(file_path, b_dir, processed=None, tikz_c={'count': 0}): 
        if processed is None: processed = set() 
        if file_path in processed: return "" 
        
        print(f"📖 Analisi file: {os.path.basename(file_path)}")
        processed.add(file_path) 
        
        try: 
            with open(file_path, 'r', encoding='utf-8') as f: content = f.read() 
        except: 
            print(f"❌ Impossibile leggere: {file_path}")
            return f"% Errore lettura {file_path}" 
             
        # 1. Immagini standard
        def rep_img(m):
            opts = m.group(2) if m.group(2) else "" # Preserva [width=...]
            img_p = m.group(3).strip()
            abs_p, rel_p = resolve_path(img_p, b_dir)
            new_p = converti_e_salva_immagine(abs_p, output_dir, rel_p)
            # Riscriviamo sempre come includegraphics
            return f"\\includegraphics{opts}{{{new_p}}}"

        content = IMG_COMMAND_PATTERN.sub(rep_img, content)
        
        # 2. TikZ via input dentro resizebox
        def rep_resize_tikz(m):
            inc_p, _ = resolve_path(m.group(5).strip(), b_dir)
            try:
                with open(inc_p, 'r', encoding='utf-8') as f: sub = f.read()
                tk = TIKZ_PATTERN.search(sub)
                if tk:
                    tikz_c['count'] += 1
                    res = processa_tikz_block(tk.group(0), output_dir, tikz_c['count'], file_path, b_dir)
                    return f"\\includegraphics{{{res}}}" if res else m.group(0)
            except: pass
            return m.group(0)

        content = RESIZEBOX_INPUT_PATTERN.sub(rep_resize_tikz, content)
        
        # 3. TikZ Inline
        def rep_inline(m):
            tikz_code = m.group(2)
            if not tikz_code: return m.group(0)
            
            tikz_c['count'] += 1
            res = processa_tikz_block(tikz_code, output_dir, tikz_c['count'], file_path, b_dir)
            return f"\\includegraphics{{{res}}}" if res else m.group(0)

        content = TIKZ_WRAPPER_PATTERN.sub(rep_inline, content)
        
        # 1b. Gestione \foreach per immagini multiple con bilanciamento parentesi
        idx = 0
        while True:
            # Cerca l'intestazione del ciclo \foreach
            match = re.search(r'\\foreach\s+\\(\w+)\s+in\s+\{(.*?)\}\s*\{', content[idx:], re.DOTALL | re.IGNORECASE)
            if not match:
                break
            
            var_name = match.group(1)
            file_list = match.group(2)
            
            # Indice in cui inizia il contenuto del ciclo (subito dopo la parentesi graffa di apertura)
            start_body = idx + match.end()
            
            # Conta le parentesi per trovare la fine esatta del blocco \foreach
            brace_count = 1
            end_body = start_body
            for i, char in enumerate(content[start_body:]):
                if char == '{':
                    brace_count += 1
                elif char == '}':
                    brace_count -= 1
                    if brace_count == 0:
                        end_body = start_body + i
                        break
                        
            if brace_count > 0:
                print(f"⚠️ Attenzione: parentesi sbilanciate trovate nel \foreach di {var_name}")
                break

            # Estrae il corpo esatto del ciclo senza perdere parentesi
            body = content[start_body:end_body]
            print(f"   🔄 Srotolamento \\foreach per variabile: \\{var_name}")
            
            files = [f.strip() for f in file_list.replace('%', '').replace('\n', '').split(',') if f.strip()]
            local_new_content = ""
            
            for f in files:
                # Sostituisce la variabile (es. \i) con il nome del file. 
                # (?!\w) previene la sostituzione parziale di variabili con nomi simili
                body_f = re.sub(r'\\' + var_name + r'(?!\w)', f.replace('\\', '/'), body)
                
                # Applica la regex nativa delle immagini solo sul corpo srotolato, 
                # sfruttando le funzioni di conversione esistenti
                def rep_img_local(m):
                    opts = m.group(2) if m.group(2) else ""
                    img_p = m.group(3).strip()
                    abs_p, rel_p = resolve_path(img_p, b_dir)
                    new_p = converti_e_salva_immagine(abs_p, output_dir, rel_p)
                    return f"\\includegraphics{opts}{{{new_p}}}"
                
                body_f = IMG_COMMAND_PATTERN.sub(rep_img_local, body_f)
                local_new_content += body_f + "\n"
            
            # Rimpiazza il blocco \foreach originale con il contenuto srotolato
            content = content[:idx + match.start()] + local_new_content + content[end_body + 1:]
            
            # Aggiorna l'indice per continuare la ricerca nel resto del documento
            idx = idx + match.start() + len(local_new_content)
        
        # 4. Ricorsione \input
        def rep_input(m):
            f_inc = (m.group(3) or m.group(5)).strip()
            if not f_inc.endswith('.tex'): f_inc += '.tex'
            p_inc, _ = resolve_path(f_inc, b_dir)
            return f"\n% --- INIZIO {f_inc} ---\n{process_file(p_inc, b_dir, processed, tikz_c)}\n% --- FINE {f_inc} ---"

        return TEX_COMMAND_PATTERN.sub(rep_input, content) 
 
    print(f"\n🚀 Avvio elaborazione: {main_file_path}")
    final = process_file(os.path.abspath(main_file_path), base_dir) 
    
    with open(output_file_path, 'w', encoding='utf-8') as f: f.write(final) 
    
    print(f"\n✨ PROCESSO COMPLETATO")
    print(f"📂 Master unificato: {output_file_path}")
    print(f"📁 Asset salvati in: {output_dir}\n")
 
if __name__ == "__main__": 
    parser = argparse.ArgumentParser() 
    parser.add_argument("main_file") 
    parser.add_argument("--output_dir", default="output_tex_unito") 
    args = parser.parse_args() 
    unisci_file_tex(args.main_file, args.output_dir)