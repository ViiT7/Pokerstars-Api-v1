#!/usr/bin/env python3
"""
Sistema de coleta de templates para cartas não existentes.
"""

import cv2
import numpy as np
import json
import os
from datetime import datetime
from typing import List, Tuple
import win32gui
import win32ui
import win32con
from PIL import Image, ImageGrab
import time

class TemplateCollector:
    def __init__(self):
        self.collection_dir = "template_collection"
        self.templates_dir = "templates/ranks"
        self.roi_config_file = "roi_config.json"
        self.orange_color = (189, 88, 44)  # bd582c em RGB
        self.orange_tolerance = 30
        
        # Cria diretórios se não existirem
        os.makedirs(self.collection_dir, exist_ok=True)
        os.makedirs(self.templates_dir, exist_ok=True)
        
        # Carrega configuração ROI
        with open(self.roi_config_file, 'r', encoding='utf-8') as f:
            self.roi_config = json.load(f)
    
    def detect_orange_cards(self, img: np.ndarray) -> List[Tuple[int, int, str]]:
        """
        Detecta cartas com cor laranja (não em jogo).
        Retorna lista de (x, y, tipo) onde tipo é 'board' ou 'player'
        """
        orange_cards = []
        
        # Converte para HSV para melhor detecção de cor
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        
        # Define range para cor laranja
        lower_orange = np.array([10, 100, 100])
        upper_orange = np.array([25, 255, 255])
        
        # Cria máscara para cor laranja
        mask = cv2.inRange(hsv, lower_orange, upper_orange)
        
        # Encontra contornos
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        h, w = img.shape[:2]
        
        # Verifica se contornos estão nas áreas de cartas
        for contour in contours:
            x, y, w_rect, h_rect = cv2.boundingRect(contour)
            
            # Verifica se está na área de cartas da mesa
            if self.is_in_board_area(x, y, w, h):
                orange_cards.append((x, y, 'board'))
            
            # Verifica se está na área de cartas do jogador
            elif self.is_in_player_area(x, y, w, h):
                orange_cards.append((x, y, 'player'))
        
        return orange_cards
    
    def is_in_board_area(self, x: int, y: int, img_w: int, img_h: int) -> bool:
        """Verifica se coordenadas estão na área de cartas da mesa."""
        if 'board' not in self.roi_config:
            return False
        
        board = self.roi_config['board']
        left = int(board['left'] * img_w)
        top = int(board['top'] * img_h)
        right = left + int(board['width'] * img_w) * board['count']
        bottom = top + int(board['height'] * img_h)
        
        return left <= x <= right and top <= y <= bottom
    
    def is_in_player_area(self, x: int, y: int, img_w: int, img_h: int) -> bool:
        """Verifica se coordenadas estão na área de cartas do jogador."""
        if 'player' not in self.roi_config:
            return False
        
        player = self.roi_config['player']
        left = int(player['left'] * img_w)
        top = int(player['top'] * img_h)
        right = left + int(player['width'] * img_w) * player['count']
        bottom = top + int(player['height'] * img_h)
        
        return left <= x <= right and top <= y <= bottom
    
    def capture_poker_window(self) -> np.ndarray:
        """Captura a janela do PokerStars."""
        def enum_windows_callback(hwnd, windows):
            if win32gui.IsWindowVisible(hwnd):
                window_title = win32gui.GetWindowText(hwnd)
                if any(keyword in window_title.lower() for keyword in ['limit', 'hold\'em', 'pokerstars']):
                    windows.append((hwnd, window_title))
            return True
        
        windows = []
        win32gui.EnumWindows(enum_windows_callback, windows)
        
        if not windows:
            print("❌ Nenhuma janela do PokerStars encontrada!")
            return None
        
        # Usa a primeira janela encontrada
        hwnd, title = windows[0]
        print(f"📱 Capturando janela: {title}")
        
        # Restaura e redimensiona a janela
        win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
        win32gui.SetForegroundWindow(hwnd)
        time.sleep(0.5)
        
        # Captura usando PrintWindow
        try:
            left, top, right, bottom = win32gui.GetWindowRect(hwnd)
            w = right - left
            h = bottom - top
            
            if w < 100 or h < 100:
                print("❌ Janela muito pequena!")
                return None
            
            hwndDC = win32gui.GetWindowDC(hwnd)
            mfcDC = win32ui.CreateDCFromHandle(hwndDC)
            saveDC = mfcDC.CreateCompatibleDC()
            
            saveBitMap = win32ui.CreateBitmap()
            saveBitMap.CreateCompatibleBitmap(mfcDC, w, h)
            saveDC.SelectObject(saveBitMap)
            
            result = win32gui.PrintWindow(hwnd, saveDC.GetSafeHdc(), 2)
            
            if result:
                bmpinfo = saveBitMap.GetInfo()
                bmpstr = saveBitMap.GetBitmapBits(True)
                
                img = np.frombuffer(bmpstr, dtype='uint8')
                img.shape = (h, w, 4)
                img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
                
                # Verifica se a imagem não está vazia
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                if np.mean(gray) > 10:  # Não é uma imagem preta
                    return img
            
        except Exception as e:
            print(f"❌ Erro na captura: {e}")
        
        return None
    
    def collect_templates(self):
        """Coleta templates de cartas não existentes."""
        print("🎯 COLETOR DE TEMPLATES")
        print("=" * 50)
        print("📋 INSTRUÇÕES:")
        print("   1. Abra uma mesa do PokerStars")
        print("   2. Aguarde cartas com cor laranja aparecerem")
        print("   3. Pressione ENTER para capturar")
        print("   4. Digite 'sair' para terminar")
        print()
        
        while True:
            input("Pressione ENTER para capturar (ou 'sair' para terminar): ")
            
            # Captura a janela
            img = self.capture_poker_window()
            if img is None:
                print("❌ Falha na captura. Tente novamente.")
                continue
            
            # Detecta cartas laranja
            orange_cards = self.detect_orange_cards(img)
            
            if not orange_cards:
                print("❌ Nenhuma carta laranja detectada. Tente novamente.")
                continue
            
            print(f"🟠 Detectadas {len(orange_cards)} cartas laranja!")
            
            # Salva imagem com timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"collection_{timestamp}.png"
            filepath = os.path.join(self.collection_dir, filename)
            
            cv2.imwrite(filepath, img)
            print(f"💾 Imagem salva: {filename}")
            
            # Salva metadados
            metadata = {
                'filename': filename,
                'timestamp': timestamp,
                'orange_cards': orange_cards,
                'image_size': [img.shape[1], img.shape[0]]
            }
            
            metadata_file = os.path.join(self.collection_dir, f"metadata_{timestamp}.json")
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
            
            print(f"📝 Metadados salvos: metadata_{timestamp}.json")
            print()
    
    def list_collected_images(self):
        """Lista imagens coletadas."""
        if not os.path.exists(self.collection_dir):
            print("❌ Nenhuma imagem coletada ainda.")
            return
        
        images = [f for f in os.listdir(self.collection_dir) if f.endswith('.png')]
        
        if not images:
            print("❌ Nenhuma imagem coletada ainda.")
            return
        
        print(f"📁 IMAGENS COLETADAS ({len(images)}):")
        print("=" * 50)
        
        for i, img in enumerate(sorted(images), 1):
            print(f"{i:2d}. {img}")
            
            # Carrega metadados se existir
            metadata_file = img.replace('.png', '.json').replace('collection_', 'metadata_')
            metadata_path = os.path.join(self.collection_dir, metadata_file)
            
            if os.path.exists(metadata_path):
                with open(metadata_path, 'r', encoding='utf-8') as f:
                    metadata = json.load(f)
                    orange_count = len(metadata.get('orange_cards', []))
                    print(f"     🟠 {orange_count} cartas laranja detectadas")
            print()
    
    def extract_templates_from_collection(self):
        """Extrai templates das imagens coletadas."""
        if not os.path.exists(self.collection_dir):
            print("❌ Nenhuma imagem coletada ainda.")
            return
        
        images = [f for f in os.listdir(self.collection_dir) if f.endswith('.png')]
        
        if not images:
            print("❌ Nenhuma imagem coletada ainda.")
            return
        
        print("🔧 EXTRAÇÃO DE TEMPLATES")
        print("=" * 50)
        
        for img_file in sorted(images):
            print(f"\n📁 Processando: {img_file}")
            
            # Carrega imagem
            img_path = os.path.join(self.collection_dir, img_file)
            img = cv2.imread(img_path)
            
            if img is None:
                print("❌ Erro ao carregar imagem")
                continue
            
            # Carrega metadados
            metadata_file = img_file.replace('.png', '.json').replace('collection_', 'metadata_')
            metadata_path = os.path.join(self.collection_dir, metadata_file)
            
            if not os.path.exists(metadata_path):
                print("❌ Metadados não encontrados")
                continue
            
            with open(metadata_path, 'r', encoding='utf-8') as f:
                metadata = json.load(f)
            
            orange_cards = metadata.get('orange_cards', [])
            
            if not orange_cards:
                print("❌ Nenhuma carta laranja nos metadados")
                continue
            
            # Extrai templates
            self.extract_templates_from_image(img, orange_cards, img_file)
    
    def extract_templates_from_image(self, img: np.ndarray, orange_cards: List, img_file: str):
        """Extrai templates de uma imagem específica."""
        h, w = img.shape[:2]
        
        for i, (x, y, card_type) in enumerate(orange_cards):
            print(f"   🟠 Carta {i+1} ({card_type}): ({x}, {y})")
            
            # Determina área de corte baseada no tipo
            if card_type == 'board':
                config = self.roi_config['board']
            else:
                config = self.roi_config['player']
            
            # Calcula posição da carta
            card_w = int(config['width'] * w)
            card_h = int(config['height'] * h)
            
            # Ajusta coordenadas para o centro da carta
            card_x = x - card_w // 2
            card_y = y - card_h // 2
            
            # Garante que está dentro da imagem
            card_x = max(0, min(card_x, w - card_w))
            card_y = max(0, min(card_y, h - card_h))
            
            # Corta a carta
            card_crop = img[card_y:card_y+card_h, card_x:card_x+card_w]
            
            if card_crop.size == 0:
                print("     ❌ Erro no corte da carta")
                continue
            
            # Salva template
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            template_name = f"{card_type}_{i+1}_{timestamp}.png"
            
            # Cria diretório para rank desconhecido
            unknown_dir = os.path.join(self.templates_dir, "unknown")
            os.makedirs(unknown_dir, exist_ok=True)
            
            template_path = os.path.join(unknown_dir, template_name)
            cv2.imwrite(template_path, card_crop)
            
            print(f"     💾 Template salvo: {template_name}")

def main():
    """Função principal."""
    collector = TemplateCollector()
    
    print("🎯 COLETOR DE TEMPLATES DE CARTAS")
    print("=" * 60)
    print()
    print("Escolha uma opção:")
    print("1. Coletar templates (capturar imagens)")
    print("2. Listar imagens coletadas")
    print("3. Extrair templates das imagens")
    print("4. Ver configuração atual")
    
    choice = input("\nSua escolha (1-4): ").strip()
    
    if choice == "1":
        collector.collect_templates()
    elif choice == "2":
        collector.list_collected_images()
    elif choice == "3":
        collector.extract_templates_from_collection()
    elif choice == "4":
        print(f"\n📋 CONFIGURAÇÃO ATUAL:")
        print(f"   Diretório de coleta: {collector.collection_dir}")
        print(f"   Diretório de templates: {collector.templates_dir}")
        print(f"   Cor laranja: {collector.orange_color}")
        print(f"   Tolerância: {collector.orange_tolerance}")
    else:
        print("Opção inválida!")

if __name__ == "__main__":
    main()
