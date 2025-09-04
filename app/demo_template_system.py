#!/usr/bin/env python3
"""
Demonstração do sistema completo de templates e detecção de cor laranja.
"""

import os
import cv2
import numpy as np
from template_collector import TemplateCollector
from template_extractor import TemplateExtractor
from integrated_ocr import IntegratedOCR

def demo_template_collection():
    """Demonstra o sistema de coleta de templates."""
    print("🎯 DEMONSTRAÇÃO: COLETA DE TEMPLATES")
    print("=" * 60)
    print()
    print("📋 COMO USAR:")
    print("   1. Execute: python template_collector.py")
    print("   2. Escolha opção 1 (Coletar templates)")
    print("   3. Abra uma mesa do PokerStars")
    print("   4. Aguarde cartas com cor laranja aparecerem")
    print("   5. Pressione ENTER para capturar")
    print("   6. Digite 'sair' para terminar")
    print()
    print("🟠 O sistema detecta automaticamente cartas laranja!")
    print("💾 Imagens são salvas em: template_collection/")
    print()

def demo_template_extraction():
    """Demonstra a extração de templates."""
    print("🔧 DEMONSTRAÇÃO: EXTRAÇÃO DE TEMPLATES")
    print("=" * 60)
    print()
    print("📋 COMO USAR:")
    print("   1. Execute: python template_extractor.py")
    print("   2. Escolha opção 1 (Extrair todos os templates)")
    print("   3. Escolha opção 2 (Organizar templates por rank)")
    print("   4. Para cada template, digite o rank correto")
    print("   5. Templates são organizados em: templates/ranks/")
    print()
    print("🏷️ RANKS SUPORTADOS: 2, 3, 4, 5, 6, 7, 8, 9, J, Q, K, A, 10")
    print()

def demo_integrated_ocr():
    """Demonstra o sistema integrado de OCR."""
    print("🤖 DEMONSTRAÇÃO: SISTEMA INTEGRADO DE OCR")
    print("=" * 60)
    print()
    print("📋 COMO USAR:")
    print("   1. Execute: python integrated_ocr.py")
    print("   2. Escolha opção 1 (Analisar imagem)")
    print("   3. Digite o caminho da imagem")
    print("   4. Sistema analisa com todos os métodos")
    print()
    print("🎯 RECURSOS:")
    print("   ✅ Detecção de cor laranja (cartas não em jogo)")
    print("   ✅ Template matching para cartas conhecidas")
    print("   ✅ Smart OCR para cartas novas")
    print("   ✅ Combinação de métodos para máxima precisão")
    print()

def demo_orange_detection():
    """Demonstra a detecção de cor laranja."""
    print("🟠 DEMONSTRAÇÃO: DETECÇÃO DE COR LARANJA")
    print("=" * 60)
    print()
    print("📋 COMO FUNCIONA:")
    print("   🎨 Cor laranja: #bd582c (189, 88, 44)")
    print("   🔍 Tolerância: 5% dos pixels")
    print("   📊 Detecta cartas não em jogo")
    print("   🎯 Indica fase do jogo")
    print()
    print("💡 EXEMPLOS:")
    print("   🟠 Carta laranja = N/A (não em jogo)")
    print("   🟢 Carta normal = Rank detectado")
    print("   🔴 Carta não detectada = X")
    print()

def demo_complete_workflow():
    """Demonstra o fluxo completo de trabalho."""
    print("🚀 FLUXO COMPLETO DE TRABALHO")
    print("=" * 60)
    print()
    print("📋 ETAPAS:")
    print()
    print("1️⃣ COLETA DE TEMPLATES:")
    print("   python template_collector.py")
    print("   → Captura imagens com cartas laranja")
    print()
    print("2️⃣ EXTRAÇÃO DE TEMPLATES:")
    print("   python template_extractor.py")
    print("   → Extrai e organiza templates por rank")
    print()
    print("3️⃣ ANÁLISE COM SISTEMA INTEGRADO:")
    print("   python integrated_ocr.py")
    print("   → Analisa imagens com todos os métodos")
    print()
    print("4️⃣ TESTE COM OCR PRINCIPAL:")
    print("   python ocr_test.py --image [imagem]")
    print("   → Testa detecção com cor laranja")
    print()
    print("🎯 RESULTADO: Sistema completo de detecção!")
    print()

def show_current_templates():
    """Mostra templates atuais."""
    print("📁 TEMPLATES ATUAIS")
    print("=" * 60)
    
    templates_dir = "templates/ranks"
    if not os.path.exists(templates_dir):
        print("❌ Diretório de templates não encontrado!")
        return
    
    ranks = [d for d in os.listdir(templates_dir) if os.path.isdir(os.path.join(templates_dir, d))]
    ranks.sort()
    
    if not ranks:
        print("❌ Nenhum template encontrado!")
        return
    
    total_templates = 0
    for rank in ranks:
        rank_dir = os.path.join(templates_dir, rank)
        templates = [f for f in os.listdir(rank_dir) if f.endswith('.png')]
        
        if templates:
            print(f"🃏 {rank}: {len(templates)} templates")
            total_templates += len(templates)
    
    print(f"\n🎯 TOTAL: {total_templates} templates organizados")
    print()

def show_collection_status():
    """Mostra status da coleta."""
    print("📊 STATUS DA COLETA")
    print("=" * 60)
    
    collection_dir = "template_collection"
    if not os.path.exists(collection_dir):
        print("❌ Nenhuma imagem coletada ainda.")
        return
    
    images = [f for f in os.listdir(collection_dir) if f.endswith('.png')]
    
    if not images:
        print("❌ Nenhuma imagem coletada ainda.")
        return
    
    print(f"📁 Imagens coletadas: {len(images)}")
    print(f"💾 Diretório: {collection_dir}")
    print()
    
    # Mostra algumas imagens
    for i, img in enumerate(sorted(images)[:5], 1):
        print(f"   {i}. {img}")
    
    if len(images) > 5:
        print(f"   ... e mais {len(images) - 5} imagens")

def main():
    """Função principal."""
    print("🎯 SISTEMA COMPLETO DE TEMPLATES E DETECÇÃO")
    print("=" * 80)
    print()
    print("Escolha uma demonstração:")
    print("1. Coleta de templates")
    print("2. Extração de templates")
    print("3. Sistema integrado de OCR")
    print("4. Detecção de cor laranja")
    print("5. Fluxo completo de trabalho")
    print("6. Ver templates atuais")
    print("7. Ver status da coleta")
    print("8. Todas as demonstrações")
    
    choice = input("\nSua escolha (1-8): ").strip()
    
    if choice == "1":
        demo_template_collection()
    elif choice == "2":
        demo_template_extraction()
    elif choice == "3":
        demo_integrated_ocr()
    elif choice == "4":
        demo_orange_detection()
    elif choice == "5":
        demo_complete_workflow()
    elif choice == "6":
        show_current_templates()
    elif choice == "7":
        show_collection_status()
    elif choice == "8":
        demo_template_collection()
        print("\n" + "="*80 + "\n")
        demo_template_extraction()
        print("\n" + "="*80 + "\n")
        demo_integrated_ocr()
        print("\n" + "="*80 + "\n")
        demo_orange_detection()
        print("\n" + "="*80 + "\n")
        demo_complete_workflow()
        print("\n" + "="*80 + "\n")
        show_current_templates()
        print("\n" + "="*80 + "\n")
        show_collection_status()
    else:
        print("Opção inválida!")

if __name__ == "__main__":
    main()
