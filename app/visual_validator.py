#!/usr/bin/env python3
"""
Sistema de validação visual para correção rápida de OCR.
"""

import cv2
import numpy as np
import json
import os
from typing import List, Dict, Tuple

class VisualValidator:
    def __init__(self):
        self.results_file = "ocr_results.json"
        self.corrections_file = "ocr_corrections.json"
        self.load_data()
    
    def load_data(self):
        """Carrega dados existentes."""
        if os.path.exists(self.results_file):
            with open(self.results_file, 'r', encoding='utf-8') as f:
                self.results = json.load(f)
        else:
            self.results = {}
        
        if os.path.exists(self.corrections_file):
            with open(self.corrections_file, 'r', encoding='utf-8') as f:
                self.corrections = json.load(f)
        else:
            self.corrections = {}
    
    def save_data(self):
        """Salva dados."""
        with open(self.results_file, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)
        
        with open(self.corrections_file, 'w', encoding='utf-8') as f:
            json.dump(self.corrections, f, indent=2, ensure_ascii=False)
    
    def create_validation_grid(self, image_path: str) -> str:
        """
        Cria uma grade visual com todas as cartas para validação rápida.
        """
        print("🖼️  CRIANDO GRADE DE VALIDAÇÃO VISUAL")
        print("=" * 50)
        
        # Carrega imagem principal
        main_img = cv2.imread(image_path)
        if main_img is None:
            print(f"❌ Erro ao carregar imagem: {image_path}")
            return None
        
        # Carrega imagens de preview
        preview_dir = "roi_preview"
        if not os.path.exists(preview_dir):
            print("❌ Diretório roi_preview não encontrado!")
            return None
        
        # Cria grade
        grid_width = 800
        grid_height = 600
        grid = np.zeros((grid_height, grid_width, 3), dtype=np.uint8)
        
        # Cores
        colors = {
            'board': (0, 255, 0),    # Verde
            'player': (255, 0, 0),   # Azul
            'pot': (0, 165, 255),    # Laranja
            'hero': (0, 215, 255)    # Amarelo
        }
        
        # Posições na grade
        positions = {
            'board': [(50, 50), (200, 50), (350, 50), (500, 50), (650, 50)],
            'player': [(200, 300), (500, 300)],
            'pot': [(350, 450)],
            'hero': [(200, 500)]
        }
        
        # Carrega e posiciona imagens
        y_offset = 0
        for card_type, pos_list in positions.items():
            for i, pos in enumerate(pos_list):
                if card_type == 'board' and i < 5:
                    img_path = f"{preview_dir}/board_card_{i+1}.png"
                elif card_type == 'player' and i < 2:
                    img_path = f"{preview_dir}/player_card_{i+1}.png"
                elif card_type == 'pot':
                    img_path = f"{preview_dir}/pot.png"
                elif card_type == 'hero':
                    img_path = f"{preview_dir}/hero_stack.png"
                else:
                    continue
                
                if os.path.exists(img_path):
                    img = cv2.imread(img_path)
                    if img is not None:
                        # Redimensiona para caber na grade
                        h, w = img.shape[:2]
                        scale = min(100/w, 80/h)
                        new_w, new_h = int(w*scale), int(h*scale)
                        img_resized = cv2.resize(img, (new_w, new_h))
                        
                        # Posiciona na grade
                        x, y = pos
                        grid[y:y+new_h, x:x+new_w] = img_resized
                        
                        # Adiciona label
                        label = f"{card_type}_{i+1}" if card_type != 'pot' and card_type != 'hero' else card_type
                        cv2.putText(grid, label, (x, y-5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, colors[card_type], 1)
        
        # Salva grade
        grid_path = "validation_grid.png"
        cv2.imwrite(grid_path, grid)
        
        print(f"✅ Grade de validação criada: {grid_path}")
        return grid_path
    
    def interactive_validation(self, image_path: str):
        """
        Validação interativa com o usuário.
        """
        print("🎯 VALIDAÇÃO INTERATIVA DE OCR")
        print("=" * 50)
        
        # Cria grade visual
        grid_path = self.create_validation_grid(image_path)
        if not grid_path:
            return
        
        print(f"\n📋 INSTRUÇÕES:")
        print(f"   1. Abra a imagem: {grid_path}")
        print(f"   2. Verifique cada carta na grade")
        print(f"   3. Me diga quais estão incorretas")
        print()
        
        # Lista de cartas para validar
        cards_to_validate = [
            ("board_1", "Carta 1 da mesa"),
            ("board_2", "Carta 2 da mesa"),
            ("board_3", "Carta 3 da mesa"),
            ("board_4", "Carta 4 da mesa"),
            ("board_5", "Carta 5 da mesa"),
            ("player_1", "Carta 1 do jogador"),
            ("player_2", "Carta 2 do jogador"),
            ("pot", "Pote"),
            ("hero", "Stack do hero")
        ]
        
        corrections = {}
        
        for card_id, description in cards_to_validate:
            print(f"🔍 {description} ({card_id}):")
            
            # Mostra resultado atual do OCR
            if card_id in self.results:
                current_result = self.results[card_id]
                print(f"   Resultado atual: {current_result}")
            else:
                print(f"   Resultado atual: Não detectado")
            
            # Pergunta se está correto
            while True:
                response = input(f"   Está correto? (s/n): ").strip().lower()
                if response in ['s', 'n', 'sim', 'não', 'nao']:
                    break
                print("   Digite 's' para sim ou 'n' para não")
            
            if response in ['n', 'não', 'nao']:
                # Pede correção
                while True:
                    correct_value = input(f"   Qual é o valor correto? ").strip()
                    if correct_value:
                        corrections[card_id] = correct_value
                        break
                    print("   Digite o valor correto")
            else:
                # Aceita resultado atual
                if card_id in self.results:
                    corrections[card_id] = self.results[card_id]
        
        # Salva correções
        self.corrections.update(corrections)
        self.save_data()
        
        print(f"\n✅ Validação concluída!")
        print(f"   {len(corrections)} correções salvas")
        
        return corrections
    
    def generate_corrected_results(self, image_path: str) -> Dict:
        """
        Gera resultados corrigidos baseados na validação.
        """
        print("📊 GERANDO RESULTADOS CORRIGIDOS")
        print("=" * 50)
        
        # Carrega resultados do OCR
        if image_path in self.results:
            ocr_results = self.results[image_path]
        else:
            print("❌ Nenhum resultado OCR encontrado para esta imagem")
            return {}
        
        # Aplica correções
        corrected_results = ocr_results.copy()
        for card_id, correct_value in self.corrections.items():
            if card_id in corrected_results:
                corrected_results[card_id] = correct_value
        
        # Salva resultados corrigidos
        corrected_file = "ocr_results_corrected.json"
        with open(corrected_file, 'w', encoding='utf-8') as f:
            json.dump(corrected_results, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Resultados corrigidos salvos em: {corrected_file}")
        
        # Mostra resumo
        print(f"\n📋 RESUMO DOS RESULTADOS:")
        print(f"   Cartas da mesa: {[corrected_results.get(f'board_{i}', 'X') for i in range(1, 6)]}")
        print(f"   Cartas do jogador: {[corrected_results.get(f'player_{i}', 'X') for i in range(1, 3)]}")
        print(f"   Pote: {corrected_results.get('pot', '?')}")
        print(f"   Stack hero: {corrected_results.get('hero', '?')}")
        
        return corrected_results

def main():
    """Função principal."""
    validator = VisualValidator()
    
    print("🎯 SISTEMA DE VALIDAÇÃO VISUAL")
    print("=" * 50)
    print()
    print("Escolha uma opção:")
    print("1. Criar grade de validação")
    print("2. Validação interativa")
    print("3. Gerar resultados corrigidos")
    
    choice = input("\nSua escolha (1-3): ").strip()
    
    if choice == "1":
        image_path = input("Caminho da imagem: ").strip()
        validator.create_validation_grid(image_path)
    elif choice == "2":
        image_path = input("Caminho da imagem: ").strip()
        validator.interactive_validation(image_path)
    elif choice == "3":
        image_path = input("Caminho da imagem: ").strip()
        validator.generate_corrected_results(image_path)
    else:
        print("Opção inválida!")

if __name__ == "__main__":
    main()
