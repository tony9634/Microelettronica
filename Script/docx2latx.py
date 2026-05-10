import os
import re
import sys
import subprocess
from PIL import Image
import glob

def convert_emf_to_pdf(media_dir):
    emf_files = glob.glob(os.path.join(media_dir, "**", "*.emf"), recursive=True)
    for emf_path in emf_files:
        pdf_path = os.path.splitext(emf_path)[0] + ".pdf"
        try:
            subprocess.run([
                "inkscape", emf_path,
                "--export-type=pdf",
                "--export-filename", pdf_path
            ], check=True)
            print(f"✅ EMF convertito: {pdf_path}")
        except Exception as e:
            print(f"❌ Errore nella conversione EMF: {emf_path}\n{e}")

    gif_files = glob.glob(os.path.join(media_dir, "**", "*.gif"), recursive=True)
    for gif_path in gif_files:
        pdf_path = os.path.splitext(gif_path)[0] + ".pdf"
        try:
            with Image.open(gif_path) as im:
                im.convert("RGB").save(pdf_path, "PDF", resolution=300.0)
            print(f"✅ GIF convertita: {pdf_path}")
        except Exception as e:
            print(f"❌ Errore nella conversione GIF: {gif_path}\n{e}")

def convert_docx_to_tex(docx_path, tex_path, media_dir):
    print("▶️ Converto DOCX in LaTeX con Pandoc + estrazione immagini...")
    try:
        subprocess.run([
            "pandoc",
            docx_path,
            "-o", tex_path,
            "--standalone",
            "--wrap=none",
            f"--extract-media={media_dir}"
        ], check=True)
        print(f"✅ LaTeX generato: {tex_path}")
        print(f"🖼️  Immagini estratte in: {media_dir}/")
    except subprocess.CalledProcessError as e:
        print("❌ Errore durante la conversione con Pandoc:", e)
        sys.exit(1)

def convert_images_to_pdf(media_dir):
    print("🔄 Converto immagini raster in PDF con sfondo bianco...")
    image_map = {}
    for root, _, files in os.walk(media_dir):
        for file in files:
            ext = os.path.splitext(file)[1].lower()
            if ext in ['.png', '.jpg', '.jpeg']:
                full_path = os.path.join(root, file)
                new_path = os.path.splitext(full_path)[0] + ".pdf"
                try:
                    with Image.open(full_path) as im:
                        if im.mode in ("RGBA", "LA") or (im.mode == "P" and 'transparency' in im.info):
                            background = Image.new("RGB", im.size, (255, 255, 255))
                            background.paste(im, mask=im.convert("RGBA").split()[-1])
                            background.save(new_path, "PDF")
                        else:
                            im.convert("RGB").save(new_path, "PDF")
                    image_map[file] = os.path.basename(new_path)
                except Exception as e:
                    print(f"⚠️ Errore nella conversione di {file}: {e}")
    print(f"✅ {len(image_map)} immagini convertite.")
    return image_map

def update_includegraphics_line(line, image_map):
    match = re.search(r'(\\includegraphics(?:\[[^\]]*\])?\{)([^}]+)(\})', line)
    if match:
        before = match.group(1)
        path = match.group(2)
        after = match.group(3)

        dirname, filename = os.path.split(path)
        if filename in image_map:
            new_filename = image_map[filename]
            new_path = os.path.join(dirname, new_filename).replace("\\", "/")
            return before + new_path + after
    return line

def postprocess_latex(tex_path, media_dir):
    print("🛠️  Post-processing del file .tex...")

    image_map = convert_images_to_pdf(media_dir)

    with open(tex_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    new_lines = []
    inside_figure = False
    temp_block = []

    for line in lines:
        line = update_includegraphics_line(line, image_map)
        stripped = line.strip()

        if stripped.startswith(r'\begin{figure'):
            if inside_figure:
                temp_block.append(r'\end{figure}\n')
                new_lines.extend(temp_block)
                temp_block = []
            inside_figure = True
            temp_block = [line]
            continue

        elif stripped.startswith(r'\end{figure'):
            inside_figure = False
            temp_block.append(line)
            new_lines.extend(temp_block)
            temp_block = []
            continue

        if inside_figure:
            temp_block.append(line)
        else:
            new_lines.append(line.replace('~', ' '))

    if inside_figure:
        temp_block.append(r'\end{figure}\n')
        new_lines.extend(temp_block)

    with open(tex_path, 'w', encoding='utf-8') as f:
        f.writelines(new_lines)

    print("✅ Post-processing completato.")

def main():
    if len(sys.argv) < 2:
        print("Uso: python docx2latx.py <path_al_file.docx>")
        sys.exit(1)

    docx_path = sys.argv[1]

    if not os.path.isfile(docx_path):
        print(f"❌ Errore: file non trovato:\n{docx_path}")
        sys.exit(1)

    base_dir = os.path.dirname(os.path.abspath(docx_path))
    base_name = os.path.splitext(os.path.basename(docx_path))[0]

    tex_path = os.path.join(base_dir, base_name + ".tex")
    media_dir = os.path.join(base_dir, base_name + "_media")

    convert_docx_to_tex(docx_path, tex_path, media_dir)
    convert_emf_to_pdf(media_dir)
    postprocess_latex(tex_path, media_dir)

    print("\n🎉 Conversione completata con successo!")
    print("📄 File LaTeX:", tex_path)
    print("🖼️ Cartella media:", media_dir)

if __name__ == '__main__':
    main()