#!/usr/bin/env python3
"""
Guia completo de como usar o calibrador ROI.
"""

def mostrar_guia():
    """Mostra o guia completo de calibração."""
    print("=" * 80)
    print("🎯 GUIA COMPLETO DE CALIBRAÇÃO ROI")
    print("=" * 80)
    print()
    
    print("📋 PASSO A PASSO:")
    print("-" * 40)
    print()
    
    print("1️⃣ ABRIR O CALIBRADOR:")
    print("   python roi_calibrator.py --image [caminho_da_imagem]")
    print("   Exemplo: python roi_calibrator.py --image captures_hd/Hyperborea_...png")
    print()
    
    print("2️⃣ CONTROLES DO TECLADO:")
    print("   B - Selecionar zona da mesa (board) - 5 cartas")
    print("   P - Selecionar zona do jogador (player) - 2 cartas")
    print("   O - Selecionar zona do pote (pot)")
    print("   H - Selecionar zona do stack do hero")
    print("   S - Salvar configuração")
    print("   R - Resetar zona atual")
    print("   C - Limpar todas as zonas")
    print("   V - Gerar imagens de preview")
    print("   + - Zoom in")
    print("   - - Zoom out")
    print("   Z - Resetar zoom")
    print("   Q - Sair")
    print()
    
    print("3️⃣ CONTROLES DO MOUSE:")
    print("   Clique e arraste - Desenhar retângulos")
    print("   Scroll - Zoom in/out")
    print()
    
    print("4️⃣ PROCESSO DE CALIBRAÇÃO:")
    print("   a) Pressione 'B' para selecionar cartas da mesa")
    print("   b) Desenhe 5 retângulos nas cartas da mesa (clique e arraste)")
    print("   c) Pressione 'P' para selecionar cartas do jogador")
    print("   d) Desenhe 2 retângulos nas cartas do jogador")
    print("   e) Pressione 'O' para selecionar o pote")
    print("   f) Desenhe 1 retângulo no pote")
    print("   g) Pressione 'H' para selecionar o stack do hero")
    print("   h) Desenhe 1 retângulo no stack do hero")
    print("   i) Pressione 'S' para salvar")
    print("   j) Pressione 'V' para gerar previews")
    print("   k) Pressione 'Q' para sair")
    print()
    
    print("5️⃣ DICAS IMPORTANTES:")
    print("   - Use o zoom (+) para maior precisão")
    print("   - Os retângulos devem cobrir apenas o rank da carta")
    print("   - Evite incluir o naipe no retângulo do rank")
    print("   - Para o pote, cubra apenas o número")
    print("   - Para o stack, cubra apenas o valor")
    print()
    
    print("6️⃣ VALIDAÇÃO:")
    print("   - Após pressionar 'V', verifique as imagens em roi_preview/")
    print("   - Use python validate_preview.py para analisar")
    print("   - Teste com python ocr_test.py [imagem]")
    print()
    
    print("🔧 COMANDOS ÚTEIS:")
    print("-" * 40)
    print("   # Abrir calibrador")
    print("   python roi_calibrator.py --image captures_hd/Hyperborea_...png")
    print()
    print("   # Validar previews")
    print("   python validate_preview.py")
    print()
    print("   # Testar OCR")
    print("   python ocr_test.py captures_hd/Hyperborea_...png")
    print()
    print("   # Analisar previews")
    print("   python analyze_preview.py")
    print()

def mostrar_imagens_disponiveis():
    """Mostra as imagens disponíveis para calibração."""
    print("\n" + "=" * 80)
    print("📁 IMAGENS DISPONÍVEIS PARA CALIBRAÇÃO")
    print("=" * 80)
    print()
    
    import os
    
    # Verifica captures_hd
    if os.path.exists("captures_hd"):
        print("🟢 IMAGENS HD (captures_hd/):")
        print("-" * 40)
        for file in os.listdir("captures_hd"):
            if file.endswith(".png") and not file.startswith("analysis_"):
                print(f"   📁 {file}")
        print()
    
    # Verifica captures_debug
    if os.path.exists("captures_debug"):
        print("🟡 IMAGENS DEBUG (captures_debug/):")
        print("-" * 40)
        for file in os.listdir("captures_debug"):
            if file.endswith(".png") and not file.startswith("analysis_"):
                print(f"   📁 {file}")
        print()
    
    print("💡 RECOMENDAÇÃO:")
    print("   Use uma imagem HD (captures_hd/) para melhor qualidade")

if __name__ == "__main__":
    mostrar_guia()
    mostrar_imagens_disponiveis()
