#!/usr/bin/env python3
"""
Sistema avançado de OCR para cartas de poker.
Implementa múltiplas técnicas para máxima precisão.
"""

import cv2
import numpy as np
import pytesseract
import settings
from typing import List, Tuple, Optional, Dict
import json
import os

pytesseract.pytesseract.tesseract_cmd = settings.tesseract_path

class AdvancedCardOCR:
    def __init__(self):
        self.ocr_configs = [
            # Configurações específicas para cartas
            "--oem 3 --psm 10 -c tessedit_char_whitelist=23456789JQKA",
            "--oem 3 --psm 13 -c tessedit_char_whitelist=23456789JQKA", 
            "--oem 3 --psm 7 -c tessedit_char_whitelist=23456789JQKA",
            "--oem 3 --psm 8 -c tessedit_char_whitelist=23456789JQKA",
            "--oem 3 --psm 6 -c tessedit_char_whitelist=23456789JQKA",
            "--oem 3 --psm 9 -c tessedit_char_whitelist=23456789JQKA",
        ]
        
        # Histórico de correções do usuário
        self.corrections_file = "ocr_corrections.json"
        self.load_corrections()
    
    def load_corrections(self):
        """Carrega correções anteriores do usuário."""
        if os.path.exists(self.corrections_file):
            with open(self.corrections_file, 'r', encoding='utf-8') as f:
                self.corrections = json.load(f)
        else:
            self.corrections = {}
    
    def save_corrections(self):
        """Salva correções do usuário."""
        with open(self.corrections_file, 'w', encoding='utf-8') as f:
            json.dump(self.corrections, f, indent=2, ensure_ascii=False)
    
    def preprocess_for_ocr(self, img: np.ndarray, method: str = "adaptive") -> List[np.ndarray]:
        """
        Aplica múltiplos métodos de pré-processamento.
        Retorna lista de imagens processadas para teste.
        """
        processed_images = []
        
        if method == "adaptive":
            # Método 1: Threshold adaptativo
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            th1 = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
            processed_images.append(th1)
            
            # Método 2: Otsu
            _, th2 = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            processed_images.append(th2)
            
            # Método 3: Morphology
            kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
            th3 = cv2.morphologyEx(th2, cv2.MORPH_CLOSE, kernel)
            processed_images.append(th3)
            
            # Método 4: Bilateral + Otsu
            bilateral = cv2.bilateralFilter(gray, 9, 75, 75)
            _, th4 = cv2.threshold(bilateral, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            processed_images.append(th4)
            
        elif method == "enhanced":
            # Método 5: CLAHE + Otsu
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
            enhanced = clahe.apply(gray)
            _, th5 = cv2.threshold(enhanced, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            processed_images.append(th5)
            
            # Método 6: Gaussian + Otsu
            blurred = cv2.GaussianBlur(gray, (3, 3), 0)
            _, th6 = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            processed_images.append(th6)
        
        # Garante texto preto em fundo branco
        for i, th in enumerate(processed_images):
            if th.mean() > 127:
                processed_images[i] = cv2.bitwise_not(th)
        
        return processed_images
    
    def ocr_with_confidence(self, img: np.ndarray) -> List[Tuple[str, float, str]]:
        """
        Executa OCR com múltiplas configurações e retorna resultados com confiança.
        Retorna: [(texto, confiança, configuração), ...]
        """
        results = []
        
        for config in self.ocr_configs:
            try:
                # Obtém dados detalhados do OCR
                data = pytesseract.image_to_data(img, config=config, output_type=pytesseract.Output.DICT)
                
                for i in range(len(data['text'])):
                    text = data['text'][i].strip()
                    conf = int(data['conf'][i])
                    
                    if text and conf > 0:
                        cleaned = text.replace("\f", "").replace("\n", "").replace("\r", "").replace(" ", "")
                        if cleaned:
                            results.append((cleaned, conf, config))
                            
            except Exception as e:
                continue
        
        # Remove duplicatas e ordena por confiança
        unique_results = {}
        for text, conf, config in results:
            if text not in unique_results or conf > unique_results[text][1]:
                unique_results[text] = (text, conf, config)
        
        return sorted(unique_results.values(), key=lambda x: x[1], reverse=True)
    
    def advanced_ocr_rank(self, img: np.ndarray) -> Tuple[str, float, str]:
        """
        OCR avançado para ranks de cartas.
        Testa múltiplos métodos de pré-processamento.
        """
        # Testa diferentes métodos de pré-processamento
        methods = ["adaptive", "enhanced"]
        all_results = []
        
        for method in methods:
            processed_images = self.preprocess_for_ocr(img, method)
            
            for i, processed_img in enumerate(processed_images):
                results = self.ocr_with_confidence(processed_img)
                for text, conf, config in results:
                    all_results.append((text, conf, f"{method}_{i}_{config}"))
        
        # Filtra resultados válidos para cartas
        valid_results = []
        for text, conf, method in all_results:
            if text in "23456789JQKA" or text == "10":
                valid_results.append((text, conf, method))
        
        if valid_results:
            # Retorna o melhor resultado
            best = max(valid_results, key=lambda x: x[1])
            return best
        
        return ("X", 0.0, "no_valid_result")
    
    def interactive_correction(self, img: np.ndarray, ocr_result: str, confidence: float) -> str:
        """
        Sistema interativo de correção com o usuário.
        """
        # Gera hash da imagem para identificar correções similares
        img_hash = str(hash(img.tobytes()))
        
        # Verifica se já temos correção para esta imagem
        if img_hash in self.corrections:
            return self.corrections[img_hash]
        
        # Se confiança é alta, aceita automaticamente
        if confidence > 80:
            return ocr_result
        
        # Salva imagem para análise do usuário
        debug_dir = "ocr_debug"
        os.makedirs(debug_dir, exist_ok=True)
        
        debug_path = f"{debug_dir}/rank_debug_{len(self.corrections)}.png"
        cv2.imwrite(debug_path, img)
        
        print(f"\n🔍 OCR INCERTO DETECTADO:")
        print(f"   Resultado: '{ocr_result}' (confiança: {confidence:.1f}%)")
        print(f"   Imagem salva: {debug_path}")
        print(f"   Abra a imagem para verificar")
        
        # Pergunta ao usuário
        while True:
            user_input = input(f"   Qual é o rank correto? (ou 's' para aceitar '{ocr_result}'): ").strip()
            
            if user_input.lower() == 's':
                corrected = ocr_result
                break
            elif user_input in "23456789JQKA" or user_input == "10":
                corrected = user_input
                break
            elif user_input.lower() == 'x':
                corrected = "X"
                break
            else:
                print("   Entrada inválida. Use: 2-9, J, Q, K, A, 10, X ou 's'")
        
        # Salva correção
        self.corrections[img_hash] = corrected
        self.save_corrections()
        
        print(f"   ✅ Correção salva: '{ocr_result}' → '{corrected}'")
        return corrected
    
    def analyze_card_image(self, img: np.ndarray) -> Dict:
        """
        Análise completa de uma imagem de carta.
        """
        # OCR avançado
        rank, confidence, method = self.advanced_ocr_rank(img)
        
        # Correção interativa se necessário
        if confidence < 80:
            rank = self.interactive_correction(img, rank, confidence)
        
        # Análise de qualidade da imagem
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        quality_metrics = {
            'mean_intensity': float(gray.mean()),
            'std_intensity': float(gray.std()),
            'contrast_ratio': float(gray.std() / gray.mean() if gray.mean() > 0 else 0),
            'size': img.shape[:2]
        }
        
        return {
            'rank': rank,
            'confidence': confidence,
            'method': method,
            'quality': quality_metrics,
            'needs_correction': confidence < 80
        }

def test_advanced_ocr():
    """Testa o sistema avançado de OCR."""
    print("=" * 60)
    print("🧪 TESTE DO SISTEMA AVANÇADO DE OCR")
    print("=" * 60)
    print()
    
    ocr = AdvancedCardOCR()
    
    # Testa nas imagens de preview
    preview_dir = "roi_preview"
    if not os.path.exists(preview_dir):
        print("❌ Diretório roi_preview não encontrado!")
        print("   Execute o calibrador e pressione 'V' para gerar previews")
        return
    
    print("🟢 TESTANDO CARTAS DA MESA:")
    print("-" * 40)
    
    for i in range(1, 6):
        img_path = f"{preview_dir}/board_card_{i}.png"
        if os.path.exists(img_path):
            img = cv2.imread(img_path)
            if img is not None:
                result = ocr.analyze_card_image(img)
                print(f"   Carta {i}: {result['rank']} (conf: {result['confidence']:.1f}%)")
                if result['needs_correction']:
                    print(f"      ⚠️  Precisa de correção")
            else:
                print(f"   Carta {i}: ❌ Erro ao carregar")
        else:
            print(f"   Carta {i}: ❌ Arquivo não encontrado")
    
    print()
    print("🔵 TESTANDO CARTAS DO JOGADOR:")
    print("-" * 40)
    
    for i in range(1, 3):
        img_path = f"{preview_dir}/player_card_{i}.png"
        if os.path.exists(img_path):
            img = cv2.imread(img_path)
            if img is not None:
                result = ocr.analyze_card_image(img)
                print(f"   Carta {i}: {result['rank']} (conf: {result['confidence']:.1f}%)")
                if result['needs_correction']:
                    print(f"      ⚠️  Precisa de correção")
            else:
                print(f"   Carta {i}: ❌ Erro ao carregar")
        else:
            print(f"   Carta {i}: ❌ Arquivo não encontrado")

if __name__ == "__main__":
    test_advanced_ocr()
