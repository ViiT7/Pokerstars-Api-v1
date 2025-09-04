#!/usr/bin/env python3
"""
Script auxiliar para calibração de ROI.
Facilita o uso do calibrador interativo.
"""

import os
import glob
from datetime import datetime

def list_available_images():
    """Lista imagens disponíveis para calibração."""
    print("=== IMAGENS DISPONÍVEIS PARA CALIBRAÇÃO ===")
    
    # Procura em diferentes diretórios
    search_dirs = [
        "captures_hd",
        "captures_debug", 
        "."
    ]
    
    images = []
    for search_dir in search_dirs:
        if os.path.exists(search_dir):
            pattern = os.path.join(search_dir, "*.png")
            found = glob.glob(pattern)
            images.extend(found)
    
    if not images:
        print("Nenhuma imagem PNG encontrada!")
        print("Execute primeiro: python debug_capture.py --select 1")
        return []
    
    # Remove duplicatas e ordena por data de modificação
    images = list(set(images))
    images.sort(key=lambda x: os.path.getmtime(x), reverse=True)
    
    print(f"Encontradas {len(images)} imagens:")
    for i, img_path in enumerate(images):
        size = os.path.getsize(img_path)
        mod_time = datetime.fromtimestamp(os.path.getmtime(img_path))
        print(f"  [{i}] {img_path} ({size//1024}KB, {mod_time.strftime('%H:%M:%S')})")
    
    return images

def main():
    print("=== CALIBRADOR DE ROI INTERATIVO ===")
    print()
    
    # Lista imagens disponíveis
    images = list_available_images()
    
    if not images:
        return
    
    print()
    print("Escolha uma imagem para calibração:")
    print("  - Digite o número da imagem (0, 1, 2, ...)")
    print("  - Digite 'latest' para usar a mais recente")
    print("  - Digite 'q' para sair")
    
    while True:
        choice = input("\nSua escolha: ").strip().lower()
        
        if choice == 'q':
            print("Saindo...")
            return
        
        if choice == 'latest':
            selected_image = images[0]
            break
        
        try:
            index = int(choice)
            if 0 <= index < len(images):
                selected_image = images[index]
                break
            else:
                print(f"Índice inválido. Use 0-{len(images)-1}")
        except ValueError:
            print("Entrada inválida. Use um número, 'latest' ou 'q'")
    
    print(f"\nImagem selecionada: {selected_image}")
    print()
    
    # Executa o calibrador
    import subprocess
    import sys
    
    try:
        subprocess.run([sys.executable, "roi_calibrator.py", "--image", selected_image], check=True)
    except subprocess.CalledProcessError as e:
        print(f"Erro ao executar calibrador: {e}")
    except KeyboardInterrupt:
        print("\nCalibração interrompida pelo usuário")

if __name__ == "__main__":
    main()
