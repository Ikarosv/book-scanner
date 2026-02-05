import os
import pytesseract
from pypdf import PdfWriter, PdfReader
from PIL import Image
import io

# --- CONFIGURAÇÃO ---
# Se o Tesseract não estiver no PATH, descomente e ajuste a linha abaixo:
# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

OUTPUT_DIR = "output"
PDF_NAME = "Livro_Digitalizado_OCR.pdf"
LANG = "por"  # 'por' para Português, 'eng' para Inglês

def generate_searchable_pdf():
    print(f"📚 Gerando PDF Pesquisável (OCR) a partir de '{OUTPUT_DIR}'...")

    images = [f for f in os.listdir(OUTPUT_DIR) if f.lower().endswith('.png')]
    images.sort() # Garante a ordem correta das páginas

    if not images:
        print("❌ Nenhuma imagem encontrada.")
        return

    # O "Merger" que vai juntar as páginas
    pdf_writer = PdfWriter()

    print(f"   Processando {len(images)} páginas (isso pode demorar um pouco)...")

    for idx, img_file in enumerate(images):
        img_path = os.path.join(OUTPUT_DIR, img_file)
        print(f"   [{idx+1}/{len(images)}] Lendo e aplicando OCR em: {img_file}...")

        try:
            # 1. Carrega a imagem
            image = Image.open(img_path)

            # 2. Gera um PDF de página única com a camada de texto (bytes)
            # 'image_to_pdf_or_hocr' retorna os bytes do PDF cru
            pdf_bytes = pytesseract.image_to_pdf_or_hocr(image, extension='pdf', lang=LANG)

            # 3. Lê esse PDF da memória para poder juntar
            pdf_page = PdfReader(io.BytesIO(pdf_bytes))
            
            # 4. Adiciona a página ao arquivo final
            pdf_writer.add_page(pdf_page.pages[0])

        except Exception as e:
            print(f"   ⚠️ Erro ao processar {img_file}: {e}")

    # 5. Salva o arquivo final
    print(f"💾 Salvando arquivo final: {PDF_NAME}...")
    with open(PDF_NAME, "wb") as f:
        pdf_writer.write(f)
    
    print("✅ PDF Gerado com Sucesso! Tente selecionar o texto agora.")

if __name__ == "__main__":
    generate_searchable_pdf()