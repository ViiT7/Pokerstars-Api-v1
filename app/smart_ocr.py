#!/usr/bin/env python3
"""
Sistema inteligente de OCR que aprende com correções do usuário.
"""

import cv2
import numpy as np
import json
import os
from typing import Dict, List, Tuple, Optional
from advanced_ocr import AdvancedCardOCR

class SmartOCR:
    def __init__(self):
        self.ocr = AdvancedCardOCR()
        self.learning_data = "ocr_learning.json"
        self.load_learning_data()
    
    def load_learning_data(self):
        """Carrega dados de aprendizado."""
        if os.path.exists(self.learning_data):
            with open(self.learning_data, 'r', encoding='utf-8') as f:
                self.learning = json.load(f)
        else:
            self.learning = {
                'patterns': {},  # Padrões de imagem → rank correto
                'confidence_thresholds': {},  # Limiares de confiança por tipo
                'preprocessing_preferences': {}  # Preferências de pré-processamento
            }
    
    def save_learning_data(self):
        """Salva dados de aprendizado."""
        with open(self.learning_data, 'w', encoding='utf-8') as f:
            json.dump(self.learning, f, indent=2, ensure_ascii=False)
    
    def extract_image_features(self, img: np.ndarray) -> Dict:
        """Extrai características da imagem para aprendizado."""
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Características básicas
        features = {
            'mean_intensity': float(gray.mean()),
            'std_intensity': float(gray.std()),
            'size': img.shape[:2],
            'aspect_ratio': float(img.shape[1] / img.shape[0]),
            'contrast_ratio': float(gray.std() / gray.mean() if gray.mean() > 0 else 0)
        }
        
        # Características de bordas
        edges = cv2.Canny(gray, 50, 150)
        features['edge_density'] = float(np.sum(edges > 0) / edges.size)
        
        # Histograma simplificado
        hist = cv2.calcHist([gray], [0], None, [8], [0, 256])
        features['histogram'] = [float(x) for x in hist.flatten()]
        
        return features
    
    def find_similar_pattern(self, features: Dict) -> Optional[str]:
        """Encontra padrão similar nos dados de aprendizado."""
        if not self.learning['patterns']:
            return None
        
        best_match = None
        best_similarity = 0
        
        for pattern_id, pattern_data in self.learning['patterns'].items():
            similarity = self.calculate_similarity(features, pattern_data['features'])
            if similarity > best_similarity and similarity > 0.8:  # 80% de similaridade
                best_similarity = similarity
                best_match = pattern_data['correct_rank']
        
        return best_match
    
    def calculate_similarity(self, features1: Dict, features2: Dict) -> float:
        """Calcula similaridade entre duas imagens."""
        # Compara características numéricas
        numeric_features = ['mean_intensity', 'std_intensity', 'aspect_ratio', 'contrast_ratio', 'edge_density']
        
        similarities = []
        for feature in numeric_features:
            if feature in features1 and feature in features2:
                val1, val2 = features1[feature], features2[feature]
                if val1 == 0 and val2 == 0:
                    similarities.append(1.0)
                elif val1 == 0 or val2 == 0:
                    similarities.append(0.0)
                else:
                    similarity = 1.0 - abs(val1 - val2) / max(val1, val2)
                    similarities.append(max(0, similarity))
        
        # Compara histogramas
        if 'histogram' in features1 and 'histogram' in features2:
            hist1, hist2 = np.array(features1['histogram'], dtype=np.float32), np.array(features2['histogram'], dtype=np.float32)
            hist_similarity = cv2.compareHist(hist1, hist2, cv2.HISTCMP_CORREL)
            similarities.append(max(0, hist_similarity))
        
        return np.mean(similarities) if similarities else 0.0
    
    def learn_from_correction(self, img: np.ndarray, ocr_result: str, correct_result: str):
        """Aprende com uma correção do usuário."""
        features = self.extract_image_features(img)
        
        # Cria ID único para o padrão
        pattern_id = f"pattern_{len(self.learning['patterns'])}"
        
        # Salva o padrão
        self.learning['patterns'][pattern_id] = {
            'features': features,
            'ocr_result': ocr_result,
            'correct_rank': correct_result,
            'confidence': 1.0  # Confiança inicial
        }
        
        # Atualiza preferências de pré-processamento
        if correct_result not in self.learning['preprocessing_preferences']:
            self.learning['preprocessing_preferences'][correct_result] = {}
        
        # Salva dados de aprendizado
        self.save_learning_data()
        
        print(f"🧠 Aprendizado salvo: '{ocr_result}' → '{correct_result}'")
    
    def smart_ocr_rank(self, img: np.ndarray) -> str:
        """
        OCR inteligente que usa aprendizado para melhorar resultados.
        """
        # Extrai características da imagem
        features = self.extract_image_features(img)
        
        # Procura padrão similar
        similar_rank = self.find_similar_pattern(features)
        if similar_rank:
            print(f"🎯 Padrão similar encontrado: {similar_rank}")
            return similar_rank
        
        # Se não encontrou padrão similar, usa OCR avançado
        rank, confidence, method = self.ocr.advanced_ocr_rank(img)
        
        # Se confiança é baixa, pede correção
        if confidence < 70:
            print(f"❓ OCR incerto: '{rank}' (conf: {confidence:.1f}%)")
            correct_rank = self.ocr.interactive_correction(img, rank, confidence)
            
            # Aprende com a correção
            if correct_rank != rank:
                self.learn_from_correction(img, rank, correct_rank)
            
            return correct_rank
        
        return rank
    
    def batch_learn_from_previews(self):
        """Aprende em lote a partir das imagens de preview."""
        print("🧠 APRENDENDO EM LOTE A PARTIR DAS IMAGENS DE PREVIEW")
        print("=" * 60)
        
        preview_dir = "roi_preview"
        if not os.path.exists(preview_dir):
            print("❌ Diretório roi_preview não encontrado!")
            return
        
        print("📋 INSTRUÇÕES:")
        print("   Para cada imagem, me diga qual é o rank correto")
        print("   Isso ajudará o sistema a aprender e melhorar")
        print()
        
        # Processa cartas da mesa
        print("🟢 CARTAS DA MESA:")
        for i in range(1, 6):
            img_path = f"{preview_dir}/board_card_{i}.png"
            if os.path.exists(img_path):
                img = cv2.imread(img_path)
                if img is not None:
                    print(f"\n📁 board_card_{i}.png")
                    print("   Abra a imagem para verificar")
                    
                    while True:
                        correct_rank = input(f"   Qual é o rank correto? (2-9, J, Q, K, A, 10, X): ").strip()
                        if correct_rank in "23456789JQKA" or correct_rank == "10" or correct_rank == "X":
                            break
                        print("   Entrada inválida. Use: 2-9, J, Q, K, A, 10, X")
                    
                    # Aprende com a correção
                    self.learn_from_correction(img, "unknown", correct_rank)
        
        # Processa cartas do jogador
        print("\n🔵 CARTAS DO JOGADOR:")
        for i in range(1, 3):
            img_path = f"{preview_dir}/player_card_{i}.png"
            if os.path.exists(img_path):
                img = cv2.imread(img_path)
                if img is not None:
                    print(f"\n📁 player_card_{i}.png")
                    print("   Abra a imagem para verificar")
                    
                    while True:
                        correct_rank = input(f"   Qual é o rank correto? (2-9, J, Q, K, A, 10, X): ").strip()
                        if correct_rank in "23456789JQKA" or correct_rank == "10" or correct_rank == "X":
                            break
                        print("   Entrada inválida. Use: 2-9, J, Q, K, A, 10, X")
                    
                    # Aprende com a correção
                    self.learn_from_correction(img, "unknown", correct_rank)
        
        print(f"\n✅ Aprendizado concluído!")
        print(f"   {len(self.learning['patterns'])} padrões salvos")

def main():
    """Função principal para teste do sistema inteligente."""
    smart_ocr = SmartOCR()
    
    print("🤖 SISTEMA INTELIGENTE DE OCR")
    print("=" * 60)
    print()
    print("Escolha uma opção:")
    print("1. Aprender em lote a partir das imagens de preview")
    print("2. Testar OCR inteligente")
    print("3. Ver estatísticas de aprendizado")
    
    choice = input("\nSua escolha (1-3): ").strip()
    
    if choice == "1":
        smart_ocr.batch_learn_from_previews()
    elif choice == "2":
        # Testa o sistema
        print("\n🧪 TESTANDO SISTEMA INTELIGENTE:")
        preview_dir = "roi_preview"
        if os.path.exists(preview_dir):
            for i in range(1, 6):
                img_path = f"{preview_dir}/board_card_{i}.png"
                if os.path.exists(img_path):
                    img = cv2.imread(img_path)
                    if img is not None:
                        result = smart_ocr.smart_ocr_rank(img)
                        print(f"   Carta {i}: {result}")
    elif choice == "3":
        print(f"\n📊 ESTATÍSTICAS DE APRENDIZADO:")
        print(f"   Padrões salvos: {len(smart_ocr.learning['patterns'])}")
        print(f"   Preferências: {len(smart_ocr.learning['preprocessing_preferences'])}")
    else:
        print("Opção inválida!")

if __name__ == "__main__":
    main()
