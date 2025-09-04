#!/usr/bin/env python3
"""
Sistema integrado de OCR que combina todas as técnicas avançadas.
"""

import cv2
import numpy as np
import json
import os
from typing import Dict, List, Tuple
from smart_ocr import SmartOCR
import rank_recognition as rr

class IntegratedOCR:
    def __init__(self):
        self.smart_ocr = SmartOCR()
        self.results_file = "integrated_results.json"
        self.load_results()
    
    def load_results(self):
        """Carrega resultados anteriores."""
        if os.path.exists(self.results_file):
            with open(self.results_file, 'r', encoding='utf-8') as f:
                self.results = json.load(f)
        else:
            self.results = {}
    
    def save_results(self):
        """Salva resultados."""
        with open(self.results_file, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)
    
    def detect_orange_card(self, img: np.ndarray) -> bool:
        """
        Detecta se uma carta tem cor laranja (não está em jogo).
        Cor laranja: bd582c (189, 88, 44)
        """
        # Converte para HSV para melhor detecção de cor
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        
        # Define range para cor laranja
        lower_orange = np.array([10, 100, 100])
        upper_orange = np.array([25, 255, 255])
        
        # Cria máscara para cor laranja
        mask = cv2.inRange(hsv, lower_orange, upper_orange)
        
        # Conta pixels laranja
        orange_pixels = cv2.countNonZero(mask)
        total_pixels = img.shape[0] * img.shape[1]
        
        # Se mais de 5% dos pixels são laranja, considera carta não em jogo
        orange_ratio = orange_pixels / total_pixels
        return orange_ratio > 0.05

    def analyze_card_with_all_methods(self, img: np.ndarray, card_id: str) -> Dict:
        """
        Analisa uma carta usando todos os métodos disponíveis.
        """
        results = {
            'card_id': card_id,
            'is_orange': False,
            'template_matching': None,
            'smart_ocr': None,
            'final_result': None,
            'confidence': 0.0
        }
        
        # Verifica se a carta tem cor laranja (não está em jogo)
        results['is_orange'] = self.detect_orange_card(img)
        
        if results['is_orange']:
            results['final_result'] = 'N/A'
            results['confidence'] = 1.0
            return results
        
        # 1. Template Matching
        try:
            t_label, t_score, t_ratio = rr.predict_rank(img)
            if t_label is not None and t_score > 0.5:
                results['template_matching'] = {
                    'rank': t_label,
                    'score': t_score,
                    'ratio': t_ratio
                }
        except Exception as e:
            results['template_matching'] = {'error': str(e)}
        
        # 2. Smart OCR
        try:
            smart_result = self.smart_ocr.smart_ocr_rank(img)
            results['smart_ocr'] = {
                'rank': smart_result,
                'method': 'smart_ocr'
            }
        except Exception as e:
            results['smart_ocr'] = {'error': str(e)}
        
        # 3. Decisão final
        final_rank = self.decide_final_rank(results)
        results['final_result'] = final_rank
        results['confidence'] = self.calculate_confidence(results)
        
        return results
    
    def decide_final_rank(self, results: Dict) -> str:
        """
        Decide o rank final baseado em todos os métodos.
        """
        # Prioridade: Template Matching > Smart OCR
        
        # Se template matching tem alta confiança, usa ele
        if (results['template_matching'] and 
            'rank' in results['template_matching'] and
            results['template_matching']['score'] > 0.7):
            return results['template_matching']['rank']
        
        # Se smart OCR tem resultado, usa ele
        if (results['smart_ocr'] and 
            'rank' in results['smart_ocr'] and
            results['smart_ocr']['rank'] != 'X'):
            return results['smart_ocr']['rank']
        
        # Se template matching tem resultado, usa ele
        if (results['template_matching'] and 
            'rank' in results['template_matching']):
            return results['template_matching']['rank']
        
        return 'X'
    
    def calculate_confidence(self, results: Dict) -> float:
        """
        Calcula confiança baseada em todos os métodos.
        """
        confidence = 0.0
        
        # Template matching confidence
        if (results['template_matching'] and 
            'score' in results['template_matching']):
            confidence += results['template_matching']['score'] * 0.6
        
        # Smart OCR confidence (assume 0.8 se funcionou)
        if (results['smart_ocr'] and 
            'rank' in results['smart_ocr'] and
            results['smart_ocr']['rank'] != 'X'):
            confidence += 0.8 * 0.4
        
        return min(confidence, 1.0)
    
    def analyze_image(self, image_path: str) -> Dict:
        """
        Analisa uma imagem completa usando o sistema integrado.
        """
        print(f"🔍 ANALISANDO IMAGEM: {image_path}")
        print("=" * 60)
        
        # Carrega imagem
        img = cv2.imread(image_path)
        if img is None:
            from PIL import Image
            pil_img = Image.open(image_path).convert("RGB")
            rgb = np.array(pil_img)
            img = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        
        h, w = img.shape[:2]
        print(f"Imagem: {w}x{h}")
        
        # Carrega configuração ROI
        with open("roi_config.json", 'r', encoding='utf-8') as f:
            cfg = json.load(f)
        
        results = {
            'image_path': image_path,
            'image_size': [w, h],
            'board_cards': [],
            'player_cards': [],
            'pot': None,
            'hero_stack': None
        }
        
        # Analisa cartas da mesa
        if 'board' in cfg:
            board_config = cfg['board']
            print(f"\n🟢 CARTAS DA MESA:")
            for i in range(board_config['count']):
                x = int(round((board_config['left'] + i * board_config['step_x']) * w))
                y = int(round(board_config['top'] * h))
                w_rect = int(round(board_config['width'] * w))
                h_rect = int(round(board_config['height'] * h))
                
                crop = img[y:y+h_rect, x:x+w_rect].copy()
                if crop.size > 0:
                    card_result = self.analyze_card_with_all_methods(crop, f'board_{i+1}')
                    results['board_cards'].append(card_result)
                    
                    if card_result['is_orange']:
                        print(f"   Carta {i+1}: N/A (Laranja - não em jogo)")
                    else:
                        print(f"   Carta {i+1}: {card_result['final_result']} (conf: {card_result['confidence']:.2f})")
                        if card_result['template_matching'] and 'rank' in card_result['template_matching']:
                            print(f"      Template: {card_result['template_matching']['rank']} (score: {card_result['template_matching']['score']:.2f})")
                        if card_result['smart_ocr'] and 'rank' in card_result['smart_ocr']:
                            print(f"      Smart OCR: {card_result['smart_ocr']['rank']}")
        
        # Analisa cartas do jogador
        if 'player' in cfg:
            player_config = cfg['player']
            print(f"\n🔵 CARTAS DO JOGADOR:")
            for i in range(player_config['count']):
                x = int(round((player_config['left'] + i * player_config['step_x']) * w))
                y = int(round(player_config['top'] * h))
                w_rect = int(round(player_config['width'] * w))
                h_rect = int(round(player_config['height'] * h))
                
                crop = img[y:y+h_rect, x:x+w_rect].copy()
                if crop.size > 0:
                    card_result = self.analyze_card_with_all_methods(crop, f'player_{i+1}')
                    results['player_cards'].append(card_result)
                    
                    if card_result['is_orange']:
                        print(f"   Carta {i+1}: N/A (Laranja - não em jogo)")
                    else:
                        print(f"   Carta {i+1}: {card_result['final_result']} (conf: {card_result['confidence']:.2f})")
                        if card_result['template_matching'] and 'rank' in card_result['template_matching']:
                            print(f"      Template: {card_result['template_matching']['rank']} (score: {card_result['template_matching']['score']:.2f})")
                        if card_result['smart_ocr'] and 'rank' in card_result['smart_ocr']:
                            print(f"      Smart OCR: {card_result['smart_ocr']['rank']}")
        
        # Salva resultados
        self.results[image_path] = results
        self.save_results()
        
        return results
    
    def show_summary(self, results: Dict):
        """
        Mostra resumo dos resultados.
        """
        print(f"\n📊 RESUMO DOS RESULTADOS:")
        print("=" * 60)
        
        # Cartas da mesa
        board_ranks = [card['final_result'] for card in results['board_cards']]
        board_orange = sum(1 for card in results['board_cards'] if card['is_orange'])
        print(f"🟢 Cartas da mesa: {board_ranks}")
        if board_orange > 0:
            print(f"   🟠 {board_orange} cartas laranja (não em jogo)")
        
        # Cartas do jogador
        player_ranks = [card['final_result'] for card in results['player_cards']]
        player_orange = sum(1 for card in results['player_cards'] if card['is_orange'])
        print(f"🔵 Cartas do jogador: {player_ranks}")
        if player_orange > 0:
            print(f"   🟠 {player_orange} cartas laranja (não em jogo)")
        
        # Estatísticas
        total_cards = len(board_ranks) + len(player_ranks)
        orange_cards = board_orange + player_orange
        detected_cards = sum(1 for rank in board_ranks + player_ranks if rank not in ['X', 'N/A'])
        detection_rate = (detected_cards / (total_cards - orange_cards) * 100) if (total_cards - orange_cards) > 0 else 0
        
        print(f"📈 Taxa de detecção: {detection_rate:.1f}% ({detected_cards}/{total_cards - orange_cards})")
        print(f"🟠 Cartas laranja: {orange_cards}/{total_cards}")
        
        # Confiança média
        all_confidences = []
        for card in results['board_cards'] + results['player_cards']:
            all_confidences.append(card['confidence'])
        
        if all_confidences:
            avg_confidence = np.mean(all_confidences)
            print(f"🎯 Confiança média: {avg_confidence:.2f}")

def main():
    """Função principal."""
    ocr = IntegratedOCR()
    
    print("🤖 SISTEMA INTEGRADO DE OCR")
    print("=" * 60)
    print()
    print("Escolha uma opção:")
    print("1. Analisar imagem com sistema integrado")
    print("2. Ver resultados anteriores")
    print("3. Comparar métodos")
    
    choice = input("\nSua escolha (1-3): ").strip()
    
    if choice == "1":
        image_path = input("Caminho da imagem: ").strip()
        if os.path.exists(image_path):
            results = ocr.analyze_image(image_path)
            ocr.show_summary(results)
        else:
            print("❌ Imagem não encontrada!")
    elif choice == "2":
        if ocr.results:
            print(f"\n📁 RESULTADOS ANTERIORES:")
            for path, result in ocr.results.items():
                print(f"   {os.path.basename(path)}")
                board_ranks = [card['final_result'] for card in result['board_cards']]
                player_ranks = [card['final_result'] for card in result['player_cards']]
                print(f"      Mesa: {board_ranks}, Jogador: {player_ranks}")
        else:
            print("❌ Nenhum resultado anterior encontrado!")
    elif choice == "3":
        print("🔍 COMPARAÇÃO DE MÉTODOS:")
        print("   - Template Matching: Melhor para cartas conhecidas")
        print("   - Smart OCR: Melhor para cartas novas")
        print("   - Sistema Integrado: Combina ambos para máxima precisão")
    else:
        print("Opção inválida!")

if __name__ == "__main__":
    main()
