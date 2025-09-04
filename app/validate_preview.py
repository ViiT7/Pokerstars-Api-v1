#!/usr/bin/env python3
"""
Script para validar as imagens de preview com o usuário.
"""

import os
import cv2
import numpy as np

def show_preview_images():
    """Mostra as imagens de preview para validação."""
    print("=" * 60)
    print("🖼️  VALIDAÇÃO DAS IMAGENS DE PREVIEW")
    print("=" * 60)
    print()
    print("📋 INSTRUÇÕES:")
    print("   - Abra as imagens em roi_preview/ para verificar")
    print("   - Me diga quais cartas estão em cada imagem")
    print("   - Vou comparar com os resultados do OCR")
    print()
    
    preview_dir = "roi_preview"
    if not os.path.exists(preview_dir):
        print("❌ Diretório roi_preview não encontrado!")
        print("   Execute o calibrador e pressione 'V' para gerar previews")
        return
    
    # Lista as imagens disponíveis
    print("🟢 CARTAS DA MESA:")
    print("-" * 30)
    for i in range(1, 6):
        img_path = f"{preview_dir}/board_card_{i}.png"
        if os.path.exists(img_path):
            img = cv2.imread(img_path)
            if img is not None:
                h, w = img.shape[:2]
                print(f"   📁 board_card_{i}.png ({w}x{h} pixels)")
            else:
                print(f"   ❌ board_card_{i}.png (erro ao carregar)")
        else:
            print(f"   ❌ board_card_{i}.png (não encontrado)")
    
    print()
    print("🔵 CARTAS DO JOGADOR:")
    print("-" * 30)
    for i in range(1, 3):
        img_path = f"{preview_dir}/player_card_{i}.png"
        if os.path.exists(img_path):
            img = cv2.imread(img_path)
            if img is not None:
                h, w = img.shape[:2]
                print(f"   📁 player_card_{i}.png ({w}x{h} pixels)")
            else:
                print(f"   ❌ player_card_{i}.png (erro ao carregar)")
        else:
            print(f"   ❌ player_card_{i}.png (não encontrado)")
    
    print()
    print("🟠 OUTRAS ZONAS:")
    print("-" * 30)
    
    # Pote
    pot_path = f"{preview_dir}/pot.png"
    if os.path.exists(pot_path):
        img = cv2.imread(pot_path)
        if img is not None:
            h, w = img.shape[:2]
            print(f"   📁 pot.png ({w}x{h} pixels)")
        else:
            print(f"   ❌ pot.png (erro ao carregar)")
    else:
        print(f"   ❌ pot.png (não encontrado)")
    
    # Stack do hero
    hero_path = f"{preview_dir}/hero_stack.png"
    if os.path.exists(hero_path):
        img = cv2.imread(hero_path)
        if img is not None:
            h, w = img.shape[:2]
            print(f"   📁 hero_stack.png ({w}x{h} pixels)")
        else:
            print(f"   ❌ hero_stack.png (erro ao carregar)")
    else:
        print(f"   ❌ hero_stack.png (não encontrado)")
    
    print()
    print("💡 COMO VALIDAR:")
    print("   1. Abra a pasta roi_preview/ no explorador de arquivos")
    print("   2. Visualize cada imagem")
    print("   3. Me diga quais cartas estão em cada imagem")
    print("   4. Vou comparar com os resultados do OCR")
    print()
    
    # Mostra resultados atuais do OCR
    print("🔤 RESULTADOS ATUAIS DO OCR:")
    print("-" * 30)
    print("   Cartas da mesa: [('4', 'T'), ('X', 'H'), ('4', 'P'), ('7', 'H'), ('A', 'H')]")
    print("   Cartas do jogador: [('A', 'H'), ('X', 'H')]")
    print("   Pote: 71.323")
    print("   Hero stack: ?")
    print()
    print("❓ PERGUNTA:")
    print("   Quais cartas você vê em cada imagem de preview?")
    print("   (Exemplo: board_card_1 = 4♠, board_card_2 = 5♥, etc.)")

def create_validation_summary():
    """Cria um resumo para validação."""
    print("\n" + "=" * 60)
    print("📝 RESUMO PARA VALIDAÇÃO")
    print("=" * 60)
    print()
    
    print("🟢 CARTAS DA MESA:")
    print("   board_card_1.png = ?")
    print("   board_card_2.png = ?")
    print("   board_card_3.png = ?")
    print("   board_card_4.png = ?")
    print("   board_card_5.png = ?")
    print()
    
    print("🔵 CARTAS DO JOGADOR:")
    print("   player_card_1.png = ?")
    print("   player_card_2.png = ?")
    print()
    
    print("🟠 OUTRAS ZONAS:")
    print("   pot.png = ?")
    print("   hero_stack.png = ?")
    print()
    
    print("📋 FORMATO DA RESPOSTA:")
    print("   Me diga no formato:")
    print("   board_card_1 = 4♠")
    print("   board_card_2 = 5♥")
    print("   player_card_1 = A♣")
    print("   etc...")

if __name__ == "__main__":
    show_preview_images()
    create_validation_summary()
