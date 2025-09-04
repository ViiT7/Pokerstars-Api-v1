#!/usr/bin/env python3
"""
Demonstração do sistema de calibração ROI.
Este script mostra como usar o calibrador interativo.
"""

import os
import json

def show_instructions():
    """Mostra instruções detalhadas de como usar o calibrador."""
    print("=" * 60)
    print("🎯 SISTEMA DE CALIBRAÇÃO ROI INTERATIVO")
    print("=" * 60)
    print()
    print("📋 COMO USAR:")
    print()
    print("1️⃣  EXECUTE O CALIBRADOR:")
    print("   python calibrate_roi.py")
    print()
    print("2️⃣  SELECIONE UMA IMAGEM:")
    print("   - Escolha uma imagem recente do PokerStars")
    print("   - Use 'latest' para a mais recente")
    print()
    print("3️⃣  DEFINA AS ZONAS:")
    print("   - Pressione 'B' para modo MESA")
    print("   - Clique e arraste para desenhar retângulos nas cartas da mesa")
    print("   - Pressione 'P' para modo JOGADOR")
    print("   - Clique e arraste para desenhar retângulos nas cartas do jogador")
    print("   - Pressione 'O' para modo POTE")
    print("   - Clique e arraste para desenhar retângulo no pote")
    print("   - Pressione 'H' para modo STACK HERO")
    print("   - Clique e arraste para desenhar retângulo no stack do hero")
    print()
    print("4️⃣  VALIDE AS ZONAS:")
    print("   - Pressione 'V' para gerar imagens de preview")
    print("   - Verifique se as zonas estão corretas")
    print("   - Ajuste se necessário")
    print()
    print("5️⃣  SALVE A CONFIGURAÇÃO:")
    print("   - Pressione 'S' para salvar em roi_config.json")
    print("   - Pressione 'Q' para sair")
    print()
    print("⌨️  COMANDOS DO TECLADO:")
    print("   B - Modo mesa (board)")
    print("   P - Modo jogador (player)")
    print("   O - Modo pote (pot)")
    print("   H - Modo stack hero")
    print("   S - Salvar configuração")
    print("   R - Resetar zona atual")
    print("   C - Limpar todas as zonas")
    print("   V - Gerar previews")
    print("   + - Zoom in")
    print("   - - Zoom out")
    print("   Z - Resetar zoom")
    print("   Q - Sair")
    print()
    print("🖱️  CONTROLES DO MOUSE:")
    print("   Clique e arraste - Desenhar retângulos")
    print("   Scroll - Zoom in/out")
    print()
    print("🎨 CORES DAS ZONAS:")
    print("   🟢 Verde - Cartas da mesa")
    print("   🔵 Azul - Cartas do jogador")
    print("   🟠 Laranja - Pote")
    print("   🟡 Amarelo - Stack do hero")
    print()

def show_current_config():
    """Mostra a configuração ROI atual."""
    if os.path.exists("roi_config.json"):
        print("📄 CONFIGURAÇÃO ROI ATUAL:")
        print("-" * 40)
        
        with open("roi_config.json", "r", encoding="utf-8") as f:
            config = json.load(f)
        
        if "board" in config:
            board = config["board"]
            print(f"🟢 Mesa: {board['count']} cartas")
            print(f"   Posição: ({board['left']:.3f}, {board['top']:.3f})")
            print(f"   Tamanho: {board['width']:.3f} x {board['height']:.3f}")
            print(f"   Espaçamento: {board['step_x']:.3f}")
        
        if "player" in config:
            player = config["player"]
            print(f"🔵 Jogador: {player['count']} cartas")
            print(f"   Posição: ({player['left']:.3f}, {player['top']:.3f})")
            print(f"   Tamanho: {player['width']:.3f} x {player['height']:.3f}")
            print(f"   Espaçamento: {player['step_x']:.3f}")
        
        if "pot" in config:
            pot = config["pot"]
            print(f"🟠 Pote:")
            print(f"   Posição: ({pot['left']:.3f}, {pot['top']:.3f})")
            print(f"   Tamanho: {pot['width']:.3f} x {pot['height']:.3f}")
        
        if "hero_stack" in config:
            hero = config["hero_stack"]
            print(f"🟡 Stack Hero:")
            print(f"   Posição: ({hero['left']:.3f}, {hero['top']:.3f})")
            print(f"   Tamanho: {hero['width']:.3f} x {hero['height']:.3f}")
        
        print()
    else:
        print("❌ Nenhuma configuração ROI encontrada.")
        print("   Execute o calibrador primeiro!")
        print()

def show_preview_info():
    """Mostra informações sobre os previews."""
    if os.path.exists("roi_preview"):
        print("🖼️  IMAGENS DE PREVIEW DISPONÍVEIS:")
        print("-" * 40)
        
        preview_files = os.listdir("roi_preview")
        preview_files.sort()
        
        for file in preview_files:
            if file.endswith(".png"):
                print(f"   📁 roi_preview/{file}")
        
        print()
        print("💡 DICA: Abra essas imagens para verificar se as zonas estão corretas!")
        print()
    else:
        print("❌ Nenhuma imagem de preview encontrada.")
        print("   Execute o calibrador e pressione 'V' para gerar previews!")
        print()

def main():
    """Função principal da demonstração."""
    show_instructions()
    show_current_config()
    show_preview_info()
    
    print("🚀 PRONTO PARA CALIBRAR?")
    print("   Execute: python calibrate_roi.py")
    print()

if __name__ == "__main__":
    main()
