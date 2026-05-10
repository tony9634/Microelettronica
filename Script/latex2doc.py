import pypandoc
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor

def risoluzione_definitiva():
    input_tex = 'unito_main.tex'
    output_docx = 'Tesi_Risolta.docx'
    
    extra_args = ['--lua-filter=word_support.lua', '--top-level-division=chapter', '--standalone']
    pypandoc.convert_file(input_tex, 'docx', outputfile=output_docx, extra_args=extra_args)
    
    doc = Document(output_docx)
    
    for para in doc.paragraphs:
        style_name = para.style.name

        # 1. GESTIONE TITOLI (Heading 1, 2, 3...)
        if style_name.startswith('Heading'):
            para.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for run in para.runs:
                run.font.name = 'Arial'
                run.font.size = Pt(12)
                run.font.bold = True
                run.font.color.rgb = RGBColor(0, 0, 0)
            continue

        # 2. GESTIONE CORPO DEL TESTO (Stile Normale)
        is_image = any('drawing' in run._element.xml for run in para.runs)
        if not is_image and style_name != 'Caption':
            # PULIZIA FONDAMENTALE: Resetta l'allineamento manuale ereditato
            para.paragraph_format.alignment = None 
            
            # Assegna lo stile Normale e FORZA il Giustificato
            para.style = doc.styles['Normal']
            para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            
            # Imposta font e dimensione a livello di RUN per sovrascrivere Pandoc
            for run in para.runs:
                run.font.name = 'Arial'
                run.font.size = Pt(12)
                # Lasciamo intatti run.bold e run.italic (niente regressioni)

    # 3. Centramento elementi grafici
    for table in doc.tables:
        table.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.save(output_docx)
    print("Documento pulito e giustificato correttamente.")

if __name__ == "__main__":
    risoluzione_definitiva()