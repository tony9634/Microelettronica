import os
import re
import shutil

def merge_latex_project(main_file, output_folder):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    
    # Regex standard
    inc_pattern = re.compile(r'(?<!%)\\(?:input|include)\{([^}]+)\}')
    img_pattern = re.compile(r'(?<!%)\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}')
    svg_pattern = re.compile(r'(?<!%)\\includesvg(?:\[[^\]]*\])?\{([^}]+)\}')
    bib_pattern = re.compile(r'(?<!%)\\(?:addbibresource|bibliography)\{([^}]+)\}')
    
    # NUOVA: Regex per catturare la lista file nei foreach (gestisce anche i ritorni a capo)
    foreach_pattern = re.compile(r'\\foreach\s+\\\w+\s+in\s+\{([^}]+)\}', re.DOTALL)
    # NUOVA: Regex per trovare il percorso base dentro il foreach (cerca \includegraphics{percorso/\variabile})
    foreach_path_pattern = re.compile(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]+)/\\\w+\}')

    base_dir = os.path.dirname(os.path.abspath(main_file))

    def copy_resource(rel_path):
        """Funzione di utility per copiare i file se esistono"""
        src = os.path.join(base_dir, rel_path)
        if not os.path.exists(src):
            for ext in ['.pdf', '.eps', '.png', '.jpg', '.jpeg', '.svg']:
                if os.path.exists(src + ext):
                    src += ext
                    rel_path += ext
                    break
        
        if os.path.exists(src):
            dest = os.path.join(output_folder, rel_path)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            shutil.copy2(src, dest)
            return True
        return False

    def process_file(file_path):
        if not file_path.endswith('.tex') and not os.path.exists(file_path):
            file_path += '.tex'
        if not os.path.exists(file_path):
            return f"\n% FILE NON TROVATO: {file_path}\n"

        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # --- 1. Gestione Foreach (Dinamica) ---
        for fe_match in foreach_pattern.finditer(content):
            file_list_str = fe_match.group(1)
            # Pulizia della lista (rimuove commenti e spazi bianchi)
            file_names = [f.strip() for f in re.sub(r'%.*', '', file_list_str).split(',') if f.strip()]
            
            # Trova il prefisso del percorso nel corpo del foreach
            body_start = fe_match.end()
            body_search = content[body_start : body_start + 500] # Analizza i successivi 500 caratteri
            path_match = foreach_path_pattern.search(body_search)
            
            if path_match:
                prefix = path_match.group(1)
                for fname in file_names:
                    copy_resource(os.path.join(prefix, fname))

        # --- 2. Gestione Immagini/SVG Standard ---
        for match in list(img_pattern.finditer(content)) + list(svg_pattern.finditer(content)):
            img_rel_path = match.group(1).strip()
            if '\\' not in img_rel_path: # Salta se contiene variabili LaTeX come \immagine
                copy_resource(img_rel_path)

        # --- 3. Gestione Bibliografia ---
        for bib_match in bib_pattern.finditer(content):
            bib_file = bib_match.group(1).strip()
            if not bib_file.endswith('.bib'): bib_file += '.bib'
            copy_resource(bib_file)

        # --- 4. Ricorsione (Input/Include) ---
        def replacement(m):
            rel_path = m.group(1).strip()
            full_path = os.path.join(base_dir, rel_path)
            return f"\n% --- Inizio: {rel_path} ---\n" + process_file(full_path) + f"\n% --- Fine: {rel_path} ---\n"

        return inc_pattern.sub(replacement, content)

    print(f"Analisi del progetto: {main_file}...")
    merged_content = process_file(main_file)
    
    output_path = os.path.join(output_folder, "main_merged.tex")
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(merged_content)
    
    print(f"Completato! Progetto pronto in: {output_folder}")

if __name__ == "__main__":
    merge_latex_project("main.tex", "merged_project")