import os
import cv2
import time
import numpy as np
from src.scanner import BookScanner
import dotenv

# Configurações de Diretório
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_DIR = os.path.join(BASE_DIR, "input")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
DOT_ENV_PATH = os.path.join(BASE_DIR, ".env")
GEMINI_KEY = dotenv.get_key(DOT_ENV_PATH, "GEMINI_KEY")

def imwrite_safe(filename, img):
    """
    Salva imagens garantindo compatibilidade com caminhos UTF-8 (acentos).
    """
    try:
        ext = os.path.splitext(filename)[1]
        is_success, buffer = cv2.imencode(ext, img)
        if is_success:
            with open(filename, "wb") as f:
                buffer.tofile(f)
            return True
        return False
    except Exception as e:
        print(f"Erro de IO ao salvar {filename}: {e}")
        return False

def main():
    # ... (código de diretórios igual) ...

    os.makedirs(INPUT_DIR, exist_ok=True)
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    valid_exts = ('.jpg', '.jpeg', '.png', '.bmp')
    files = [f for f in os.listdir(INPUT_DIR) if f.lower().endswith(valid_exts)]
    files.sort()

    if not files:
        print(f"⚠️  Nenhuma imagem encontrada em '{INPUT_DIR}'.")
        return

    print(f"📚 Processando {len(files)} arquivos...")
    print("-" * 40)
    
    scanner = BookScanner(api_key=GEMINI_KEY)
    start_global = time.time()

    for idx, filename in enumerate(files):
        in_path = os.path.join(INPUT_DIR, filename)
        print(f"[{idx+1}/{len(files)}] {filename}...", end=" ")
        
        try:
            # O scanner agora retorna uma lista de tamanho variável (1 ou 2)
            pages = scanner.process_image(in_path)
            
            base_name = os.path.splitext(filename)[0]

            # CASO 1: Apenas uma página detectada
            if len(pages) == 1:
                out_name = f"{base_name}_scan.png"
                full_path = os.path.join(OUTPUT_DIR, out_name)
                
                if imwrite_safe(full_path, pages[0]):
                    print(f"✅ Salvo (Página Única)")
                else:
                    print(f"❌ Erro ao salvar")

            # CASO 2: Duas páginas detectadas (Livro Aberto)
            elif len(pages) == 2:
                # Salvar Esquerda
                path_l = os.path.join(OUTPUT_DIR, f"{base_name}_01_L.png")
                ok_l = imwrite_safe(path_l, pages[0])
                
                # Salvar Direita
                path_r = os.path.join(OUTPUT_DIR, f"{base_name}_02_R.png")
                ok_r = imwrite_safe(path_r, pages[1])

                if ok_l and ok_r:
                    print(f"✅ Salvo (Lado E + D)")
                else:
                    print(f"⚠️ Salvo parcialmente")
            
            else:
                print(f"❓ Retorno inesperado ({len(pages)} páginas)")

        except Exception as e:
            print(f"\n❌ Erro crítico: {e}")
            # Importante para debug futuro
            import traceback
            traceback.print_exc()

    duration = time.time() - start_global
    print("-" * 40)
    print(f"🏁 Concluído em {duration:.2f} segundos.")

if __name__ == "__main__":
    main()