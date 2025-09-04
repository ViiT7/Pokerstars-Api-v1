#!/usr/bin/env python3
"""
Script para extrair templates de cartas das imagens coletadas.
"""

import cv2
import numpy as np
import json
import os
from typing import List, Tuple
import glob

class TemplateExtractor:
    def __init__(self):
        self.collection_dir = "template_collection"
        self.templates_dir = "templates/ranks"
        self.roi_config_file = "roi_config.json"
        
        # Carrega configuração ROI
        with open(self.roi_config_file, 'r', encoding='utf-8') as f:
            self.roi_config = json.load(f)
    
    def extract_all_templates(self):
        """Extrai todos os templates das imagens coletadas."""
        if not os.path.exists(self.collection_dir):
            print("❌ Diretório de coleta não encontrado!")
            return
        
        # Encontra todas as imagens
        image_files = glob.glob(os.path.join(self.collection_dir, "*.png"))
        
        if not image_files:
            print("❌ Nenhuma imagem encontrada!")
            return
        
        print(f"🔧 EXTRAINDO TEMPLATES DE {len(image_files)} IMAGENS")
        print("=" * 60)
        
        total_templates = 0
        
        for img_path in sorted(image_files):
            print(f"\n📁 Processando: {os.path.basename(img_path)}")
            
            # Carrega imagem
            img = cv2.imread(img_path)
            if img is None:
                print("❌ Erro ao carregar imagem")
                continue
            
            # Extrai templates
            templates = self.extract_templates_from_image(img, img_path)
            total_templates += len(templates)
            
            print(f"   ✅ {len(templates)} templates extraídos")
        
        print(f"\n🎯 TOTAL: {total_templates} templates extraídos!")
    
    def extract_templates_from_image(self, img: np.ndarray, img_path: str) -> List[str]:
        """Extrai templates de uma imagem específica."""
        h, w = img.shape[:2]
        templates = []
        
        # Extrai cartas da mesa
        if 'board' in self.roi_config:
            board_templates = self.extract_board_templates(img, w, h, img_path)
            templates.extend(board_templates)
        
        # Extrai cartas do jogador
        if 'player' in self.roi_config:
            player_templates = self.extract_player_templates(img, w, h, img_path)
            templates.extend(player_templates)
        
        return templates
    
    def extract_board_templates(self, img: np.ndarray, w: int, h: int, img_path: str) -> List[str]:
        """Extrai templates das cartas da mesa."""
        board_config = self.roi_config['board']
        templates = []
        
        for i in range(board_config['count']):
            x = int(round((board_config['left'] + i * board_config['step_x']) * w))
            y = int(round(board_config['top'] * h))
            w_rect = int(round(board_config['width'] * w))
            h_rect = int(round(board_config['height'] * h))
            
            # Corta a carta
            card_crop = img[y:y+h_rect, x:x+w_rect].copy()
            
            if card_crop.size > 0:
                # Salva template
                template_name = self.save_template(card_crop, f"board_{i+1}", img_path)
                if template_name:
                    templates.append(template_name)
        
        return templates
    
    def extract_player_templates(self, img: np.ndarray, w: int, h: int, img_path: str) -> List[str]:
        """Extrai templates das cartas do jogador."""
        player_config = self.roi_config['player']
        templates = []
        
        for i in range(player_config['count']):
            x = int(round((player_config['left'] + i * player_config['step_x']) * w))
            y = int(round(player_config['top'] * h))
            w_rect = int(round(player_config['width'] * w))
            h_rect = int(round(player_config['height'] * h))
            
            # Corta a carta
            card_crop = img[y:y+h_rect, x:x+w_rect].copy()
            
            if card_crop.size > 0:
                # Salva template
                template_name = self.save_template(card_crop, f"player_{i+1}", img_path)
                if template_name:
                    templates.append(template_name)
        
        return templates
    
    def save_template(self, card_crop: np.ndarray, card_type: str, img_path: str) -> str:
        """Salva um template de carta."""
        # Cria diretório para templates desconhecidos
        unknown_dir = os.path.join(self.templates_dir, "unknown")
        os.makedirs(unknown_dir, exist_ok=True)
        
        # Gera nome do arquivo
        img_name = os.path.splitext(os.path.basename(img_path))[0]
        template_name = f"{card_type}_{img_name}.png"
        template_path = os.path.join(unknown_dir, template_name)
        
        # Salva template
        cv2.imwrite(template_path, card_crop)
        
        return template_name
    
    def organize_templates_by_rank(self):
        """Organiza templates por rank (requer input manual)."""
        unknown_dir = os.path.join(self.templates_dir, "unknown")
        
        if not os.path.exists(unknown_dir):
            print("❌ Nenhum template desconhecido encontrado!")
            return
        
        templates = os.listdir(unknown_dir)
        
        if not templates:
            print("❌ Nenhum template desconhecido encontrado!")
            return
        
        print("🏷️ ORGANIZANDO TEMPLATES POR RANK")
        print("=" * 60)
        print("📋 INSTRUÇÕES:")
        print("   Para cada template, digite o rank correto")
        print("   Digite 'pular' para pular um template")
        print("   Digite 'sair' para terminar")
        print()
        
        for template in sorted(templates):
            template_path = os.path.join(unknown_dir, template)
            
            # Carrega e mostra template
            img = cv2.imread(template_path)
            if img is None:
                continue
            
            # Redimensiona para visualização
            display_img = cv2.resize(img, (200, 300))
            cv2.imshow("Template", display_img)
            
            print(f"📁 Template: {template}")
            rank = input("   Rank correto (2-9, J, Q, K, A, 10, pular, sair): ").strip().upper()
            
            if rank == "SAIR":
                break
            elif rank == "PULAR":
                continue
            elif rank in ["2", "3", "4", "5", "6", "7", "8", "9", "J", "Q", "K", "A", "10"]:
                # Move template para diretório do rank
                rank_dir = os.path.join(self.templates_dir, rank)
                os.makedirs(rank_dir, exist_ok=True)
                
                new_path = os.path.join(rank_dir, template)
                os.rename(template_path, new_path)
                
                print(f"   ✅ Movido para: {rank}/{template}")
            else:
                print("   ❌ Rank inválido!")
            
            cv2.destroyAllWindows()
        
        print("\n✅ Organização concluída!")
    
    def list_templates(self):
        """Lista todos os templates organizados por rank."""
        print("📁 TEMPLATES ORGANIZADOS POR RANK")
        print("=" * 60)
        
        if not os.path.exists(self.templates_dir):
            print("❌ Diretório de templates não encontrado!")
            return
        
        ranks = [d for d in os.listdir(self.templates_dir) if os.path.isdir(os.path.join(self.templates_dir, d))]
        ranks.sort()
        
        total_templates = 0
        
        for rank in ranks:
            rank_dir = os.path.join(self.templates_dir, rank)
            templates = [f for f in os.listdir(rank_dir) if f.endswith('.png')]
            
            if templates:
                print(f"🃏 {rank}: {len(templates)} templates")
                total_templates += len(templates)
                
                # Mostra alguns exemplos
                for template in sorted(templates)[:3]:
                    print(f"   - {template}")
                
                if len(templates) > 3:
                    print(f"   ... e mais {len(templates) - 3}")
                print()
        
        print(f"🎯 TOTAL: {total_templates} templates organizados")

def main():
    """Função principal."""
    extractor = TemplateExtractor()
    
    print("🔧 EXTRATOR DE TEMPLATES")
    print("=" * 60)
    print()
    print("Escolha uma opção:")
    print("1. Extrair todos os templates")
    print("2. Organizar templates por rank")
    print("3. Listar templates organizados")
    print("4. Ver configuração")
    
    choice = input("\nSua escolha (1-4): ").strip()
    
    if choice == "1":
        extractor.extract_all_templates()
    elif choice == "2":
        extractor.organize_templates_by_rank()
    elif choice == "3":
        extractor.list_templates()
    elif choice == "4":
        print(f"\n📋 CONFIGURAÇÃO:")
        print(f"   Diretório de coleta: {extractor.collection_dir}")
        print(f"   Diretório de templates: {extractor.templates_dir}")
        print(f"   Configuração ROI: {extractor.roi_config_file}")
    else:
        print("Opção inválida!")

if __name__ == "__main__":
    main()
