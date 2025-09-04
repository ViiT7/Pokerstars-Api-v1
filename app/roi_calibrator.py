import cv2
import numpy as np
import json
import os
from typing import List, Tuple, Optional
from PIL import Image

class ROICalibrator:
    def __init__(self, image_path: str):
        self.image_path = image_path
        self.image = None
        self.display_image = None
        self.zones = {
            'board': [],
            'player': [],
            'pot': None,
            'hero_stack': None
        }
        self.current_zone_type = 'board'
        self.current_zone_index = 0
        self.drawing = False
        self.start_point = None
        self.end_point = None
        self.zoom_factor = 1.0
        self.pan_x = 0
        self.pan_y = 0
        
        self.load_image()
        
    def load_image(self):
        """Carrega a imagem base para calibração."""
        self.image = cv2.imread(self.image_path)
        if self.image is None:
            # Fallback para PIL se OpenCV falhar
            pil_img = Image.open(self.image_path).convert("RGB")
            rgb = np.array(pil_img)
            self.image = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        
        self.display_image = self.image.copy()
        self.h, self.w = self.image.shape[:2]
        print(f"Imagem carregada: {self.w}x{self.h}")
        
    def mouse_callback(self, event, x, y, flags, param):
        """Callback para eventos do mouse."""
        # Converte coordenadas da tela para coordenadas da imagem
        img_x = int((x - self.pan_x) / self.zoom_factor)
        img_y = int((y - self.pan_y) / self.zoom_factor)
        
        # Limita coordenadas aos limites da imagem
        img_x = max(0, min(img_x, self.w - 1))
        img_y = max(0, min(img_y, self.h - 1))
        
        if event == cv2.EVENT_LBUTTONDOWN:
            self.drawing = True
            self.start_point = (img_x, img_y)
            self.end_point = (img_x, img_y)
            
        elif event == cv2.EVENT_MOUSEMOVE and self.drawing:
            self.end_point = (img_x, img_y)
            self.update_display()
            
        elif event == cv2.EVENT_LBUTTONUP:
            self.drawing = False
            if self.start_point and self.end_point:
                self.add_zone(self.start_point, self.end_point)
            self.start_point = None
            self.end_point = None
            
        # Zoom com scroll do mouse
        elif event == cv2.EVENT_MOUSEWHEEL:
            if flags > 0:  # Scroll para cima - zoom in
                self.zoom_factor = min(self.zoom_factor * 1.1, 3.0)
            else:  # Scroll para baixo - zoom out
                self.zoom_factor = max(self.zoom_factor / 1.1, 0.5)
            self.update_display()
            
    def update_display(self):
        """Atualiza a imagem de display com as zonas atuais."""
        self.display_image = self.image.copy()
        
        # Desenha zonas existentes
        self.draw_existing_zones()
        
        # Desenha zona sendo criada
        if self.drawing and self.start_point and self.end_point:
            cv2.rectangle(self.display_image, self.start_point, self.end_point, (0, 255, 0), 2)
            
        # Adiciona informações na tela
        self.draw_info()
        
        # Aplica zoom e pan
        self.apply_zoom_and_pan()
        
    def draw_existing_zones(self):
        """Desenha todas as zonas já definidas."""
        colors = {
            'board': (0, 255, 0),    # Verde
            'player': (255, 0, 0),   # Azul
            'pot': (0, 165, 255),    # Laranja
            'hero_stack': (0, 215, 255)  # Amarelo
        }
        
        # Desenha zonas da mesa
        for i, zone in enumerate(self.zones['board']):
            color = colors['board']
            cv2.rectangle(self.display_image, zone[0], zone[1], color, 2)
            cv2.putText(self.display_image, f"B{i+1}", 
                       (zone[0][0], zone[0][1] - 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
        
        # Desenha zonas do jogador
        for i, zone in enumerate(self.zones['player']):
            color = colors['player']
            cv2.rectangle(self.display_image, zone[0], zone[1], color, 2)
            cv2.putText(self.display_image, f"P{i+1}", 
                       (zone[0][0], zone[0][1] - 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
        
        # Desenha zona do pote
        if self.zones['pot']:
            color = colors['pot']
            cv2.rectangle(self.display_image, self.zones['pot'][0], self.zones['pot'][1], color, 2)
            cv2.putText(self.display_image, "POT", 
                       (self.zones['pot'][0][0], self.zones['pot'][0][1] - 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
        
        # Desenha zona do stack do hero
        if self.zones['hero_stack']:
            color = colors['hero_stack']
            cv2.rectangle(self.display_image, self.zones['hero_stack'][0], self.zones['hero_stack'][1], color, 2)
            cv2.putText(self.display_image, "HERO", 
                       (self.zones['hero_stack'][0][0], self.zones['hero_stack'][0][1] - 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
    
    def draw_info(self):
        """Desenha informações na tela."""
        info_text = [
            f"Zona atual: {self.current_zone_type}",
            f"Zonas mesa: {len(self.zones['board'])}",
            f"Zonas jogador: {len(self.zones['player'])}",
            "",
            "Comandos:",
            "1-4: Selecionar tipo de zona",
            "B: Mesa (board)",
            "P: Jogador (player)", 
            "O: Pote (pot)",
            "H: Stack hero",
            "S: Salvar configuração",
            "R: Resetar zona atual",
            "C: Limpar tudo",
            "Q: Sair"
        ]
        
        y_offset = 30
        for i, text in enumerate(info_text):
            color = (255, 255, 255) if i < 4 else (200, 200, 200)
            cv2.putText(self.display_image, text, (10, y_offset + i * 20), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
    
    def add_zone(self, start: Tuple[int, int], end: Tuple[int, int]):
        """Adiciona uma nova zona."""
        # Garante que start seja o canto superior esquerdo
        x1, y1 = min(start[0], end[0]), min(start[1], end[1])
        x2, y2 = max(start[0], end[0]), max(start[1], end[1])
        
        zone = ((x1, y1), (x2, y2))
        
        if self.current_zone_type in ['board', 'player']:
            self.zones[self.current_zone_type].append(zone)
            print(f"Zona {self.current_zone_type} {len(self.zones[self.current_zone_type])} adicionada: {zone}")
        else:
            self.zones[self.current_zone_type] = zone
            print(f"Zona {self.current_zone_type} adicionada: {zone}")
        
        self.update_display()
    
    def reset_current_zone(self):
        """Resetar zona atual."""
        if self.current_zone_type in ['board', 'player']:
            self.zones[self.current_zone_type] = []
        else:
            self.zones[self.current_zone_type] = None
        print(f"Zona {self.current_zone_type} resetada")
        self.update_display()
    
    def clear_all(self):
        """Limpar todas as zonas."""
        self.zones = {
            'board': [],
            'player': [],
            'pot': None,
            'hero_stack': None
        }
        print("Todas as zonas foram limpas")
        self.update_display()
    
    def save_config(self):
        """Salva a configuração ROI em formato JSON."""
        if not any(self.zones.values()):
            print("Nenhuma zona definida para salvar!")
            return
        
        # Converte zonas para formato relativo
        config = {
            "base": {
                "width": self.w,
                "height": self.h
            }
        }
        
        # Converte zonas da mesa
        if self.zones['board']:
            board_zones = self.zones['board']
            if len(board_zones) >= 2:
                # Calcula parâmetros baseado na primeira zona
                first_zone = board_zones[0]
                x1, y1 = first_zone[0]
                x2, y2 = first_zone[1]
                
                left = x1 / self.w
                top = y1 / self.h
                width = (x2 - x1) / self.w
                height = (y2 - y1) / self.h
                
                # Calcula step_x baseado na diferença entre as primeiras duas zonas
                if len(board_zones) >= 2:
                    step_x = (board_zones[1][0][0] - board_zones[0][0][0]) / self.w
                else:
                    step_x = width * 1.2  # Fallback
                
                config["board"] = {
                    "top": top,
                    "height": height,
                    "left": left,
                    "width": width,
                    "step_x": step_x,
                    "count": len(board_zones)
                }
        
        # Converte zonas do jogador
        if self.zones['player']:
            player_zones = self.zones['player']
            if len(player_zones) >= 1:
                first_zone = player_zones[0]
                x1, y1 = first_zone[0]
                x2, y2 = first_zone[1]
                
                left = x1 / self.w
                top = y1 / self.h
                width = (x2 - x1) / self.w
                height = (y2 - y1) / self.h
                
                # Calcula step_x se houver múltiplas zonas
                if len(player_zones) >= 2:
                    step_x = (player_zones[1][0][0] - player_zones[0][0][0]) / self.w
                else:
                    step_x = width * 1.2  # Fallback
                
                config["player"] = {
                    "top": top,
                    "height": height,
                    "left": left,
                    "width": width,
                    "step_x": step_x,
                    "count": len(player_zones)
                }
        
        # Converte zona do pote
        if self.zones['pot']:
            zone = self.zones['pot']
            x1, y1 = zone[0]
            x2, y2 = zone[1]
            
            config["pot"] = {
                "left": x1 / self.w,
                "top": y1 / self.h,
                "width": (x2 - x1) / self.w,
                "height": (y2 - y1) / self.h
            }
        
        # Converte zona do stack do hero
        if self.zones['hero_stack']:
            zone = self.zones['hero_stack']
            x1, y1 = zone[0]
            x2, y2 = zone[1]
            
            config["hero_stack"] = {
                "left": x1 / self.w,
                "top": y1 / self.h,
                "width": (x2 - x1) / self.w,
                "height": (y2 - y1) / self.h
            }
        
        # Salva configuração
        with open("roi_config.json", "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        
        print(f"Configuração salva em roi_config.json")
        return config
    
    def generate_preview_images(self):
        """Gera imagens de preview das zonas definidas."""
        if not any(self.zones.values()):
            print("Nenhuma zona definida para gerar preview!")
            return
        
        preview_dir = "roi_preview"
        os.makedirs(preview_dir, exist_ok=True)
        
        print(f"\n=== GERANDO IMAGENS DE PREVIEW ===")
        
        # Preview das zonas da mesa
        if self.zones['board']:
            for i, zone in enumerate(self.zones['board']):
                x1, y1 = zone[0]
                x2, y2 = zone[1]
                crop = self.image[y1:y2, x1:x2].copy()
                if crop.size > 0:
                    preview_path = f"{preview_dir}/board_card_{i+1}.png"
                    cv2.imwrite(preview_path, crop)
                    print(f"Preview mesa {i+1}: {preview_path}")
        
        # Preview das zonas do jogador
        if self.zones['player']:
            for i, zone in enumerate(self.zones['player']):
                x1, y1 = zone[0]
                x2, y2 = zone[1]
                crop = self.image[y1:y2, x1:x2].copy()
                if crop.size > 0:
                    preview_path = f"{preview_dir}/player_card_{i+1}.png"
                    cv2.imwrite(preview_path, crop)
                    print(f"Preview jogador {i+1}: {preview_path}")
        
        # Preview da zona do pote
        if self.zones['pot']:
            zone = self.zones['pot']
            x1, y1 = zone[0]
            x2, y2 = zone[1]
            crop = self.image[y1:y2, x1:x2].copy()
            if crop.size > 0:
                preview_path = f"{preview_dir}/pot.png"
                cv2.imwrite(preview_path, crop)
                print(f"Preview pote: {preview_path}")
        
        # Preview da zona do stack do hero
        if self.zones['hero_stack']:
            zone = self.zones['hero_stack']
            x1, y1 = zone[0]
            x2, y2 = zone[1]
            crop = self.image[y1:y2, x1:x2].copy()
            if crop.size > 0:
                preview_path = f"{preview_dir}/hero_stack.png"
                cv2.imwrite(preview_path, crop)
                print(f"Preview hero stack: {preview_path}")
        
        # Preview completo com overlay
        overlay = self.image.copy()
        self.draw_existing_zones()
        overlay_path = f"{preview_dir}/overlay_complete.png"
        cv2.imwrite(overlay_path, overlay)
        print(f"Preview completo: {overlay_path}")
        
        print(f"\nTodas as imagens de preview foram salvas em: {preview_dir}/")
    
    def apply_zoom_and_pan(self):
        """Aplica zoom e pan na imagem de display."""
        if self.zoom_factor != 1.0:
            # Redimensiona a imagem
            new_w = int(self.w * self.zoom_factor)
            new_h = int(self.h * self.zoom_factor)
            self.display_image = cv2.resize(self.display_image, (new_w, new_h), interpolation=cv2.INTER_CUBIC)
            
            # Aplica pan
            if self.pan_x != 0 or self.pan_y != 0:
                # Cria uma imagem maior para acomodar o pan
                canvas_w = max(new_w + abs(self.pan_x), 1400)
                canvas_h = max(new_h + abs(self.pan_y), 1000)
                canvas = np.zeros((canvas_h, canvas_w, 3), dtype=np.uint8)
                
                # Posiciona a imagem no canvas
                start_x = max(0, self.pan_x)
                start_y = max(0, self.pan_y)
                end_x = start_x + new_w
                end_y = start_y + new_h
                
                canvas[start_y:end_y, start_x:end_x] = self.display_image
                self.display_image = canvas
    
    def run(self):
        """Executa o calibrador interativo."""
        cv2.namedWindow("ROI Calibrator", cv2.WINDOW_NORMAL)
        cv2.setMouseCallback("ROI Calibrator", self.mouse_callback)
        
        # Define tamanho inicial da janela (maior)
        cv2.resizeWindow("ROI Calibrator", 1400, 1000)
        
        print("\n=== ROI CALIBRATOR ===")
        print("Use o mouse para desenhar retângulos nas zonas das cartas")
        print("Comandos do teclado:")
        print("  B - Selecionar zona da mesa (board)")
        print("  P - Selecionar zona do jogador (player)")
        print("  O - Selecionar zona do pote (pot)")
        print("  H - Selecionar zona do stack do hero")
        print("  S - Salvar configuração")
        print("  R - Resetar zona atual")
        print("  C - Limpar todas as zonas")
        print("  V - Gerar imagens de preview")
        print("  + - Zoom in")
        print("  - - Zoom out")
        print("  Z - Resetar zoom")
        print("  Q - Sair")
        print("Controles do mouse:")
        print("  Clique e arraste - Desenhar retângulos")
        print("  Scroll - Zoom in/out")
        
        self.update_display()
        
        while True:
            cv2.imshow("ROI Calibrator", self.display_image)
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q'):
                break
            elif key == ord('b'):
                self.current_zone_type = 'board'
                print("Modo: Zonas da mesa (board)")
            elif key == ord('p'):
                self.current_zone_type = 'player'
                print("Modo: Zonas do jogador (player)")
            elif key == ord('o'):
                self.current_zone_type = 'pot'
                print("Modo: Zona do pote (pot)")
            elif key == ord('h'):
                self.current_zone_type = 'hero_stack'
                print("Modo: Zona do stack do hero")
            elif key == ord('s'):
                self.save_config()
            elif key == ord('r'):
                self.reset_current_zone()
            elif key == ord('c'):
                self.clear_all()
            elif key == ord('v'):
                self.generate_preview_images()
            elif key == ord('+') or key == ord('='):
                self.zoom_factor = min(self.zoom_factor * 1.2, 3.0)
                self.update_display()
            elif key == ord('-'):
                self.zoom_factor = max(self.zoom_factor / 1.2, 0.5)
                self.update_display()
            elif key == ord('z'):
                self.zoom_factor = 1.0
                self.pan_x = 0
                self.pan_y = 0
                self.update_display()
        
        cv2.destroyAllWindows()


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Calibrador interativo de zonas ROI")
    parser.add_argument("--image", type=str, required=True, 
                       help="Caminho para a imagem base para calibração")
    args = parser.parse_args()
    
    if not os.path.exists(args.image):
        print(f"Erro: Imagem não encontrada: {args.image}")
        return
    
    calibrator = ROICalibrator(args.image)
    calibrator.run()


if __name__ == "__main__":
    main()
