import os
import re
import sys
from typing import Optional, Dict, Set

# ================= CONFIG =================
project_dir = os.path.abspath(".")
main_tex = "main.tex"
script_dir = os.path.dirname(os.path.abspath(__file__)) 

output_tree = os.path.join(script_dir, "dipendenze_spazio.txt")
output_log = os.path.join(script_dir, "dipendenze_errori.log")

IMAGE_EXTS = [".pdf", ".png", ".jpg", ".jpeg", ".eps", ".svg"]
TEX_EXT = ".tex"
BIB_EXT = ".bib"

# ================= PATTERN =================
PATTERNS = {
    r'\\input\{([^}]+)\}': 'input',
    r'\\include\{([^}]+)\}': 'include',
    r'\\includegraphics(?:\*?)(?:\[.*?\])?\{([^}]+)\}': 'includegraphics',
    r'\\bibliography\{([^}]+)\}': 'bibliography',
    r'\\addbibresource(?:\[.*?\])?\{([^}]+)\}': 'addbibresource',
}

GRAPHICSPATH_RE = re.compile(r'\\graphicspath\{\s*(\{[^}]+\}\s*)+\}', re.DOTALL)
GRAPHICSPATH_DIR_RE = re.compile(r'\{([^}]+)\}')

# Regex per catturare \foreach \variabile in { lista, di, file }
FOREACH_RE = re.compile(r'\\foreach\s+(\\[a-zA-Z]+)\s+in\s*\{([^}]+)\}', re.DOTALL)

# ================= UTILITY =================
def format_size(size_bytes: int) -> str:
    if size_bytes < 1024: return f"{size_bytes} B"
    elif size_bytes < 1024**2: return f"{size_bytes / 1024:.2f} KB"
    else: return f"{size_bytes / (1024**2):.2f} MB"

def get_file_size(path: str) -> int:
    try:
        return os.path.getsize(path) if os.path.isfile(path) else 0
    except:
        return 0

def ensure_ext(path: str, ext: str) -> str:
    return path if os.path.splitext(path)[1] else path + ext

# ================= RESOLUTION =================
def resolve_tex_file(candidate: str, base_dir: str) -> Optional[str]:
    candidate = ensure_ext(candidate.replace("\\", os.sep), TEX_EXT)
    for root in [project_dir, base_dir]:
        p = os.path.normpath(os.path.join(root, candidate))
        if os.path.isfile(p): return p
    return None

def resolve_graphic(candidate: str, base_dir: str, gdirs: list[str]) -> Optional[str]:
    candidate = candidate.replace("\\", os.sep)
    root, ext = os.path.splitext(candidate)
    names = [candidate] if ext else [root + e for e in IMAGE_EXTS]
    for search_dir in [project_dir, base_dir] + gdirs:
        for name in names:
            p = os.path.normpath(os.path.join(search_dir, name))
            if os.path.isfile(p): return p
    return None

# ================= CORE =================
class DependencyScanner:
    def __init__(self):
        self.memo_sizes = {} 

    def scan_node(self, file_path: str, gdirs: list[str], seen_globally: Set[str]):
        """Ritorna (lista_dipendenze, dimensione_totale_ramo)"""
        if not os.path.isfile(file_path):
            return [], 0

        self_size = get_file_size(file_path)
        node_deps = []
        total_branch_size = self_size
        
        if not file_path.endswith(TEX_EXT):
            return [], self_size

        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
        except:
            return [], self_size

        # --- NOVITÀ: Estrazione variabili \foreach ---
        foreach_vars = {}
        for match in FOREACH_RE.finditer(content):
            var_name = match.group(1) # es: \immagine
            # Rimuove i commenti LaTeX (es: %) dalla lista per non corrompere i nomi
            raw_list = re.sub(r'%.*?$', '', match.group(2), flags=re.MULTILINE)
            items_list = [x.strip() for x in raw_list.split(',')]
            foreach_vars[var_name] = [x for x in items_list if x]
        # ---------------------------------------------

        base_dir = os.path.dirname(file_path)
        current_gdirs = gdirs + [os.path.normpath(os.path.join(base_dir, d.strip().replace("\\", os.sep))) 
                                 for m in GRAPHICSPATH_RE.finditer(content) 
                                 for d in GRAPHICSPATH_DIR_RE.findall(m.group(0))]

        for pattern, cmd in PATTERNS.items():
            for match in re.findall(pattern, content):
                items = [m.strip() for m in match.split(",")] if cmd == "bibliography" else [match.strip()]
                for part in items:
                    
                    # --- NOVITÀ: Espansione delle variabili \foreach ---
                    parts_to_resolve = [part]
                    if cmd == "includegraphics":
                        for var_name, values in foreach_vars.items():
                            expanded_parts = []
                            for p in parts_to_resolve:
                                if var_name in p:
                                    # Se trova la variabile (es. \immagine), crea un path per ogni file nella lista
                                    for val in values:
                                        expanded_parts.append(p.replace(var_name, val))
                                else:
                                    expanded_parts.append(p)
                            parts_to_resolve = expanded_parts
                    # ---------------------------------------------------

                    for p in parts_to_resolve:
                        dep_path = None
                        if cmd in ("input", "include"):
                            dep_path = resolve_tex_file(p, base_dir)
                        elif cmd in ("bibliography", "addbibresource"):
                            bib_path = os.path.normpath(os.path.join(project_dir, ensure_ext(p, BIB_EXT)))
                            if os.path.isfile(bib_path): dep_path = bib_path
                        elif cmd == "includegraphics":
                            dep_path = resolve_graphic(p, base_dir, current_gdirs)

                        if dep_path:
                            # Controlliamo se è un file nuovo per le statistiche totali
                            is_new = dep_path not in seen_globally
                            
                            if is_new:
                                seen_globally.add(dep_path)
                            
                            # Scansione ricorsiva
                            sub_deps, sub_size = self.scan_node(dep_path, current_gdirs, seen_globally)
                            
                            # Bugfix: aggiungiamo al totale del ramo SOLO se il file non era già stato contato altrove
                            if is_new:
                                total_branch_size += sub_size
                                
                            node_deps.append({
                                'path': dep_path,
                                'cmd': cmd,
                                'size': sub_size,
                                'sub_deps': sub_deps
                            })
        
        return node_deps, total_branch_size

def format_tree(node_deps, prefix="", project_root=""):
    lines = []
    for i, dep in enumerate(node_deps):
        is_last = (i == len(node_deps) - 1)
        connector = "└── " if is_last else "├── "
        
        rel_path = os.path.relpath(dep['path'], project_root)
        size_str = format_size(dep['size'])
        
        lines.append(f"{prefix}{connector}{rel_path} [{dep['cmd']}] ({size_str})")
        
        if dep['sub_deps']:
            new_prefix = prefix + ("    " if is_last else "│   ")
            lines.extend(format_tree(dep['sub_deps'], new_prefix, project_root))
    return lines

# ================= MAIN =================
if __name__ == "__main__":
    print("--- Analisi Occupazione Spazio LaTeX ---")
    
    main_path = os.path.normpath(os.path.join(project_dir, main_tex))
    if not os.path.isfile(main_path):
        print(f"Errore: {main_tex} non trovato.")
        sys.exit(1)

    scanner = DependencyScanner()
    seen = {main_path} 
    
    deps, total_size = scanner.scan_node(main_path, [], seen)

    output_lines = [
        f"{main_tex} (Totale progetto: {format_size(total_size)})",
        "|"
    ]
    output_lines.extend(format_tree(deps, "", project_dir))

    with open(output_tree, "w", encoding="utf-8") as f:
        f.write("\n".join(output_lines))

    print(f"Scansione completata.")
    print(f"File generato: {os.path.relpath(output_tree, project_dir)}")
    print(f"Dimensione totale stimata: {format_size(total_size)}")