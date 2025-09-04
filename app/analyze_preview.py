#!/usr/bin/env python3
"""
Script para analisar as imagens de preview das zonas ROI.
"""

import cv2
import numpy as np
import os
from PIL import Image

def analyze_preview_images():
    """Analisa as imagens de preview para verificar se as zonas estão corretas."""
    print("=" * 60)
    print("🔍 ANÁLISE DAS IMAGENS DE PREVIEW")
    print("=" * 60)
    print()
    
    preview_dir = "roi_preview"
    if not os.path.exists(preview_dir):
        print("❌ Diretório roi_preview não encontrado!")
        print("   Execute o calibrador e pressione 'V' para gerar previews")
        return
    
    # Analisa cartas da mesa
    print("🟢 CARTAS DA MESA:")
    print("-" * 30)
    for i in range(1, 6):  # 5 cartas da mesa
        img_path = f"{preview_dir}/board_card_{i}.png"
        if os.path.exists(img_path):
            img = cv2.imread(img_path)
            if img is not None:
                h, w = img.shape[:2]
                print(f"   Carta {i}: {w}x{h} pixels")
                
                # Analisa qualidade da imagem
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                mean_intensity = gray.mean()
                std_intensity = gray.std()
                
                print(f"      Intensidade média: {mean_intensity:.1f}")
                print(f"      Desvio padrão: {std_intensity:.1f}")
                
                # Verifica se há contraste suficiente
                if std_intensity > 30:
                    print(f"      ✅ Contraste adequado")
                else:
                    print(f"      ⚠️  Contraste baixo")
            else:
                print(f"   Carta {i}: ❌ Erro ao carregar")
        else:
            print(f"   Carta {i}: ❌ Arquivo não encontrado")
    
    print()
    
    # Analisa cartas do jogador
    print("🔵 CARTAS DO JOGADOR:")
    print("-" * 30)
    for i in range(1, 3):  # 2 cartas do jogador
        img_path = f"{preview_dir}/player_card_{i}.png"
        if os.path.exists(img_path):
            img = cv2.imread(img_path)
            if img is not None:
                h, w = img.shape[:2]
                print(f"   Carta {i}: {w}x{h} pixels")
                
                # Analisa qualidade da imagem
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                mean_intensity = gray.mean()
                std_intensity = gray.std()
                
                print(f"      Intensidade média: {mean_intensity:.1f}")
                print(f"      Desvio padrão: {std_intensity:.1f}")
                
                # Verifica se há contraste suficiente
                if std_intensity > 30:
                    print(f"      ✅ Contraste adequado")
                else:
                    print(f"      ⚠️  Contraste baixo")
            else:
                print(f"   Carta {i}: ❌ Erro ao carregar")
        else:
            print(f"   Carta {i}: ❌ Arquivo não encontrado")
    
    print()
    
    # Analisa pote
    print("🟠 POTE:")
    print("-" * 30)
    pot_path = f"{preview_dir}/pot.png"
    if os.path.exists(pot_path):
        img = cv2.imread(pot_path)
        if img is not None:
            h, w = img.shape[:2]
            print(f"   Pote: {w}x{h} pixels")
            
            # Analisa qualidade da imagem
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            mean_intensity = gray.mean()
            std_intensity = gray.std()
            
            print(f"      Intensidade média: {mean_intensity:.1f}")
            print(f"      Desvio padrão: {std_intensity:.1f}")
            
            if std_intensity > 20:
                print(f"      ✅ Contraste adequado")
            else:
                print(f"      ⚠️  Contraste baixo")
        else:
            print(f"   Pote: ❌ Erro ao carregar")
    else:
        print(f"   Pote: ❌ Arquivo não encontrado")
    
    print()
    
    # Analisa stack do hero
    print("🟡 STACK DO HERO:")
    print("-" * 30)
    hero_path = f"{preview_dir}/hero_stack.png"
    if os.path.exists(hero_path):
        img = cv2.imread(hero_path)
        if img is not None:
            h, w = img.shape[:2]
            print(f"   Stack: {w}x{h} pixels")
            
            # Analisa qualidade da imagem
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            mean_intensity = gray.mean()
            std_intensity = gray.std()
            
            print(f"      Intensidade média: {mean_intensity:.1f}")
            print(f"      Desvio padrão: {std_intensity:.1f}")
            
            if std_intensity > 20:
                print(f"      ✅ Contraste adequado")
            else:
                print(f"      ⚠️  Contraste baixo")
        else:
            print(f"   Stack: ❌ Erro ao carregar")
    else:
        print(f"   Stack: ❌ Arquivo não encontrado")
    
    print()
    print("💡 DICAS:")
    print("   - Abra as imagens em roi_preview/ para verificar visualmente")
    print("   - Se alguma zona estiver incorreta, recalibre com o calibrador")
    print("   - Contraste baixo pode indicar zona mal posicionada")
    print("   - Tamanhos muito pequenos podem afetar a precisão do OCR")

def test_ocr_on_preview():
    """Testa OCR nas imagens de preview."""
    print("\n" + "=" * 60)
    print("🔤 TESTE DE OCR NAS IMAGENS DE PREVIEW")
    print("=" * 60)
    print()
    
    import pytesseract
    import settings
    
    pytesseract.pytesseract.tesseract_cmd = settings.tesseract_path
    
    preview_dir = "roi_preview"
    
    # Testa cartas da mesa
    print("🟢 TESTE OCR - CARTAS DA MESA:")
    print("-" * 40)
    for i in range(1, 6):
        img_path = f"{preview_dir}/board_card_{i}.png"
        if os.path.exists(img_path):
            img = cv2.imread(img_path)
            if img is not None:
                # Pré-processa para OCR
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                gray = cv2.normalize(gray, None, 0, 255, cv2.NORM_MINMAX)
                gray = cv2.GaussianBlur(gray, (3, 3), 0)
                _, th = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
                if th.mean() > 127:
                    th = cv2.bitwise_not(th)
                
                # Testa OCR
                config = "--oem 3 --psm 10 -c tessedit_char_whitelist=23456789JQKA"
                result = pytesseract.image_to_string(th, config=config)
                cleaned = result.replace("\f", "").replace("\n", "").replace("\r", "").replace(" ", "")
                
                if cleaned:
                    print(f"   Carta {i}: '{cleaned}'")
                else:
                    print(f"   Carta {i}: (sem resultado)")
            else:
                print(f"   Carta {i}: ❌ Erro ao carregar")
        else:
            print(f"   Carta {i}: ❌ Arquivo não encontrado")
    
    print()
    
    # Testa cartas do jogador
    print("🔵 TESTE OCR - CARTAS DO JOGADOR:")
    print("-" * 40)
    for i in range(1, 3):
        img_path = f"{preview_dir}/player_card_{i}.png"
        if os.path.exists(img_path):
            img = cv2.imread(img_path)
            if img is not None:
                # Pré-processa para OCR
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                gray = cv2.normalize(gray, None, 0, 255, cv2.NORM_MINMAX)
                gray = cv2.GaussianBlur(gray, (3, 3), 0)
                _, th = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
                if th.mean() > 127:
                    th = cv2.bitwise_not(th)
                
                # Testa OCR
                config = "--oem 3 --psm 10 -c tessedit_char_whitelist=23456789JQKA"
                result = pytesseract.image_to_string(th, config=config)
                cleaned = result.replace("\f", "").replace("\n", "").replace("\r", "").replace(" ", "")
                
                if cleaned:
                    print(f"   Carta {i}: '{cleaned}'")
                else:
                    print(f"   Carta {i}: (sem resultado)")
            else:
                print(f"   Carta {i}: ❌ Erro ao carregar")
        else:
            print(f"   Carta {i}: ❌ Arquivo não encontrado")

if __name__ == "__main__":
    analyze_preview_images()
    test_ocr_on_preview()
