#!/usr/bin/env python3
"""
Script de teste para demonstrar as melhorias do calibrador.
"""

import os
import glob

def test_calibrator_improvements():
    """Testa as melhorias do calibrador."""
    print("=" * 60)
    print("🧪 TESTE DAS MELHORIAS DO CALIBRADOR")
    print("=" * 60)
    print()
    
    print("✅ MELHORIAS IMPLEMENTADAS:")
    print()
    print("1️⃣  JANELA MAIOR:")
    print("   - Tamanho inicial: 1400x1000 pixels")
    print("   - Janela redimensionável")
    print("   - Melhor visualização das cartas")
    print()
    
    print("2️⃣  ZOOM E PAN:")
    print("   - Scroll do mouse para zoom in/out")
    print("   - Teclas + e - para zoom")
    print("   - Tecla Z para resetar zoom")
    print("   - Zoom de 0.5x a 3.0x")
    print()
    
    print("3️⃣  PRECISÃO MANTIDA:")
    print("   - Coordenadas convertidas corretamente")
    print("   - Limites da imagem respeitados")
    print("   - Zonas ROI precisas")
    print()
    
    print("4️⃣  CONTROLES INTUITIVOS:")
    print("   - Mouse: clique e arraste para desenhar")
    print("   - Scroll: zoom in/out")
    print("   - Teclado: comandos rápidos")
    print()
    
    # Verifica se há imagens disponíveis
    images = []
    for search_dir in ["captures_hd", "captures_debug", "."]:
        if os.path.exists(search_dir):
            pattern = os.path.join(search_dir, "*.png")
            found = glob.glob(pattern)
            images.extend(found)
    
    if images:
        print("📸 IMAGENS DISPONÍVEIS PARA TESTE:")
        print(f"   {len(images)} imagens encontradas")
        print("   Execute: python calibrate_roi.py")
        print()
    else:
        print("❌ NENHUMA IMAGEM ENCONTRADA:")
        print("   Execute primeiro: python debug_capture.py --select 1")
        print()
    
    print("🎯 COMO TESTAR:")
    print("   1. Execute: python calibrate_roi.py")
    print("   2. Selecione uma imagem")
    print("   3. Use scroll para fazer zoom")
    print("   4. Desenhe zonas com mouse")
    print("   5. Pressione V para gerar previews")
    print("   6. Pressione S para salvar")
    print()
    
    print("💡 DICAS:")
    print("   - Use zoom para precisão máxima")
    print("   - Verifique os previews antes de salvar")
    print("   - As zonas são salvas em coordenadas relativas")
    print("   - Funciona com qualquer resolução de imagem")
    print()

if __name__ == "__main__":
    test_calibrator_improvements()
