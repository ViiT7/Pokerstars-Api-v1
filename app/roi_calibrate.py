import os
import json
import argparse

import cv2
from ctypes import windll


def _best_display_scale(img_w, img_h, max_ratio=0.92, max_side=1600):
    # Usa tamanho de tela para calcular escala confortável
    try:
        sw = windll.user32.GetSystemMetrics(0)
        sh = windll.user32.GetSystemMetrics(1)
    except Exception:
        sw, sh = 1920, 1080
    max_w = int(sw * max_ratio)
    max_h = int(sh * max_ratio)
    # limita também pelo lado maior fixo
    max_w = min(max_w, max_side)
    max_h = min(max_h, max_side)
    scale = min(max_w / img_w, max_h / img_h)
    return max(1.0, scale) if (img_w <= max_w and img_h <= max_h) else scale


def _select_scaled(title, img, scale):
    print(f"Selecione: {title} (ENTER para confirmar, ESC para cancelar)")
    disp = img
    if abs(scale - 1.0) > 1e-3:
        disp = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    r = cv2.selectROI("roi-calibrator", disp, fromCenter=False, showCrosshair=True)
    x, y, w, h = r
    if w == 0 or h == 0:
        raise RuntimeError("ROI inválido ou cancelado.")
    # Converte de volta para coordenadas do original
    inv = 1.0 / scale
    return int(round(x * inv)), int(round(y * inv)), int(round(w * inv)), int(round(h * inv))


def main(image_path: str, out_path: str):
    img = cv2.imread(image_path)
    if img is None:
        # Segundo tentativa: caminhos com acentos
        from PIL import Image
        import numpy as np
        pil = Image.open(image_path).convert("RGB")
        img = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)

    ih, iw = img.shape[:2]

    scale = _best_display_scale(iw, ih)
    cv2.namedWindow("roi-calibrator", cv2.WINDOW_NORMAL)
    disp_w = int(round(iw * scale))
    disp_h = int(round(ih * scale))
    cv2.resizeWindow("roi-calibrator", disp_w, disp_h)
    if abs(scale - 1.0) > 1e-3:
        cv2.imshow("roi-calibrator", cv2.resize(img, (disp_w, disp_h), interpolation=cv2.INTER_AREA))
    else:
        cv2.imshow("roi-calibrator", img)

    print("\n=== Calibração das ROIs ===")
    print("1) Selecione o canto superior esquerdo da área com valor+naipes da 1ª carta da MESA.")
    r1 = _select_scaled("Mesa - Carta 1", img, scale)

    print("2) Selecione a mesma área para a 2ª carta da MESA (para calcular espaçamento).")
    r2 = _select_scaled("Mesa - Carta 2", img, scale)

    print("3) Selecione a área da 1ª carta do JOGADOR (canto superior esquerdo, valor+naipe).")
    rp1 = _select_scaled("Jogador - Carta 1", img, scale)

    print("4) Selecione a área da 2ª carta do JOGADOR (para espaçamento).")
    rp2 = _select_scaled("Jogador - Carta 2", img, scale)

    def rect_to_frac(r):
        x, y, w, h = r
        return {
            "left": x / iw,
            "top": y / ih,
            "width": w / iw,
            "height": h / ih,
        }

    board1 = rect_to_frac(r1)
    board2 = rect_to_frac(r2)
    player1 = rect_to_frac(rp1)
    player2 = rect_to_frac(rp2)

    board_step_x = max(0.0, (board2["left"] - board1["left"]))
    player_step_x = max(0.0, (player2["left"] - player1["left"]))

    cfg = {
        "base": {"width": 640, "height": 540},
        "board": {
            "top": board1["top"],
            "height": board1["height"],
            "left": board1["left"],
            "width": board1["width"],
            "step_x": board_step_x,
            "count": 5,
        },
        "player": {
            "top": player1["top"],
            "height": player1["height"],
            "left": player1["left"],
            "width": player1["width"],
            "step_x": player_step_x,
            "count": 2,
        },
    }

    # Campos opcionais: pote e stack do hero
    ans = input("Deseja marcar ROI do POTE? (s/N): ").strip().lower()
    if ans == "s":
        rp = _select_scaled("Pote (texto do centro)", img, scale)
        pot = rect_to_frac(rp)
        cfg["pot"] = pot

    ans = input("Deseja marcar ROI do STACK do HERO? (s/N): ").strip().lower()
    if ans == "s":
        rh = _select_scaled("Stack do Hero (valor embaixo do seu nick)", img, scale)
        hero = rect_to_frac(rh)
        cfg["hero_stack"] = hero

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

    print(f"\nROI salva em: {out_path}")
    print("Resumo:")
    print(json.dumps(cfg, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Calibrador interativo de ROIs para OCR.")
    parser.add_argument("--image", required=True, help="Caminho do screenshot de teste.")
    parser.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "roi_config.json"), help="Arquivo JSON de saída.")
    args = parser.parse_args()

    main(args.image, args.out)
