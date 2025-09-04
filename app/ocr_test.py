import json
import os
from glob import glob
from dataclasses import dataclass
from typing import List, Tuple

import cv2
import numpy as np
from PIL import Image
import pytesseract

import settings
import rank_recognition as rr


pytesseract.pytesseract.tesseract_cmd = settings.tesseract_path


@dataclass
class Rect:
    x: int
    y: int
    w: int
    h: int

    def as_tuple(self) -> Tuple[int, int, int, int]:
        return self.x, self.y, self.w, self.h


def _load_config(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _rects_from_config(section: dict, img_w: int, img_h: int) -> List[Rect]:
    top = section["top"]
    height = section["height"]
    left = section["left"]
    width = section["width"]
    step_x = section["step_x"]
    count = section["count"]

    rects = []
    for i in range(count):
        x = int(round((left + i * step_x) * img_w))
        y = int(round(top * img_h))
        w = int(round(width * img_w))
        h = int(round(height * img_h))
        rects.append(Rect(x, y, w, h))
    return rects


def _detect_orange_card(img: np.ndarray) -> bool:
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


def _preprocess_for_ocr(bgr: np.ndarray, rank_ratio: float = 0.6) -> np.ndarray:
    # 1) recorta para a área mais à esquerda (onde fica o valor)
    h, w = bgr.shape[:2]
    rank_w = max(1, int(round(w * rank_ratio)))  # descarta o símbolo do naipe na direita
    bgr = bgr[:, :rank_w]
    # 2) amplia para ajudar o OCR
    scale = 3
    bgr_big = cv2.resize(bgr, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    gray = cv2.cvtColor(bgr_big, cv2.COLOR_BGR2GRAY)
    # 3) equaliza e suaviza
    gray = cv2.normalize(gray, None, 0, 255, cv2.NORM_MINMAX)
    gray = cv2.GaussianBlur(gray, (3, 3), 0)
    # 4) binariza
    _, th = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    # 5) garante texto preto em fundo branco
    if th.mean() > 127:
        th = cv2.bitwise_not(th)
    # 6) fecha pequenas falhas nos traços (melhora diferenciação de 5 vs 2)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
    th = cv2.morphologyEx(th, cv2.MORPH_CLOSE, kernel, iterations=1)
    return th


def _ocr_value(img_bin: np.ndarray) -> str:
    # Tente modos de 1 caractere antes dos multi-caracteres
    configs = [
        "--oem 3 --psm 10 -c tessedit_char_whitelist=0123456789JQKA",
        "--oem 3 --psm 13 -c tessedit_char_whitelist=0123456789JQKA",
        "--oem 3 --psm 7 -c tessedit_char_whitelist=0123456789JQKA",
        "--oem 3 --psm 8 -c tessedit_char_whitelist=0123456789JQKA",
    ]
    for cfg in configs:
        txt = pytesseract.image_to_string(img_bin, config=cfg)
        cleaned = txt.replace("\f", "").replace("\n", "").replace("\r", "").replace(" ", "")
        if not cleaned:
            continue
        if cleaned[:2] == "10":
            return "10"
        if cleaned[0] in "23456789JQKA":
            return cleaned[0]
    return "X"


def _suit_from_color(bgr: np.ndarray) -> str:
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    # Broad thresholds to start; can be tuned
    masks = {
        "H": cv2.inRange(hsv, np.array([0, 70, 50]), np.array([10, 255, 255]))
            | cv2.inRange(hsv, np.array([170, 70, 50]), np.array([180, 255, 255])),
        "C": cv2.inRange(hsv, np.array([35, 50, 50]), np.array([85, 255, 255])),
        "T": cv2.inRange(hsv, np.array([90, 50, 50]), np.array([130, 255, 255])),
        "P": cv2.inRange(hsv, np.array([0, 0, 0]), np.array([50, 50, 80])),
    }
    counts = {k: int(np.count_nonzero(m)) for k, m in masks.items()}
    label = max(counts, key=counts.get)
    if counts[label] < 15:
        return "X"
    return label


def analyze(image_path: str, save_dir: str = None):
    if not os.path.exists(image_path):
        raise FileNotFoundError(image_path)

    cfg = _load_config(os.path.join(os.path.dirname(__file__), "roi_config.json"))

    bgr = cv2.imread(image_path)
    if bgr is None:
        # Fallback para caminhos com acentos/Unicode no Windows
        try:
            pil_img = Image.open(image_path).convert("RGB")
            rgb = np.array(pil_img)
            bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        except Exception as e:
            raise RuntimeError(f"Falha ao ler imagem (path='{image_path}')") from e
    h, w = bgr.shape[:2]

    board_rects = _rects_from_config(cfg["board"], w, h)
    player_rects = _rects_from_config(cfg["player"], w, h)

    if save_dir is None:
        base = os.path.splitext(os.path.basename(image_path))[0]
        save_dir = os.path.join(os.path.dirname(image_path), f"analysis_{base}")
    os.makedirs(save_dir, exist_ok=True)

    overlay = bgr.copy()

    def process_rects(rects: List[Rect], label_prefix: str):
        results = []
        for idx, r in enumerate(rects):
            crop = bgr[r.y:r.y + r.h, r.x:r.x + r.w].copy()
            
            # Verifica se a carta tem cor laranja (não está em jogo)
            is_orange = _detect_orange_card(crop)
            
            if is_orange:
                # Carta não está em jogo
                val = "N/A"
                suit = "N/A"
                chosen_pre = _preprocess_for_ocr(crop)
                color = (0, 165, 255)  # Laranja
                txt = "N/A (Laranja)"
            else:
                # 1) tenta templates (se existirem)
                t_label, t_score, t_ratio = rr.predict_rank(crop)
                if t_label is not None:
                    val = t_label
                    chosen_pre = _preprocess_for_ocr(crop, t_ratio if t_ratio else 0.6)
                else:
                    # 2) fallback Tesseract testando múltiplos recortes
                    chosen_val = "X"
                    chosen_pre = None
                    for ratio in (0.55, 0.60, 0.65, 0.70):
                        pre = _preprocess_for_ocr(crop, ratio)
                        v = _ocr_value(pre)
                        if v != "X":
                            chosen_val = v
                            chosen_pre = pre
                            break
                    if chosen_pre is None:
                        chosen_pre = _preprocess_for_ocr(crop)
                    val = chosen_val
                suit = _suit_from_color(crop)
                color = (0, 255, 0) if val != "X" else (0, 0, 255)
                txt = f"{val}{suit}"
            
            results.append((val, suit))
            
            # Save crops
            cv2.imwrite(os.path.join(save_dir, f"{label_prefix}_{idx+1}_crop.png"), crop)
            cv2.imwrite(os.path.join(save_dir, f"{label_prefix}_{idx+1}_rank_bin.png"), chosen_pre)
            
            # Draw overlay
            cv2.rectangle(overlay, (r.x, r.y), (r.x + r.w, r.y + r.h), color, 2)
            cv2.putText(overlay, txt, (r.x, max(0, r.y - 5)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1, cv2.LINE_AA)
        return results

    board_res = process_rects(board_rects, "board")
    player_res = process_rects(player_rects, "player")

    # Optional: pot and hero stack if defined in config
    def _rect_from_section(section_name: str):
        if section_name in cfg:
            s = cfg[section_name]
            x = int(round(s["left"] * w))
            y = int(round(s["top"] * h))
            rw = int(round(s["width"] * w))
            rh = int(round(s["height"] * h))
            return Rect(x, y, rw, rh)
        return None

    def _ocr_amount(bgr_roi: np.ndarray) -> str:
        scale = 2
        up = cv2.resize(bgr_roi, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
        gray = cv2.cvtColor(up, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (3, 3), 0)
        _, th = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        configs = [
            "--oem 3 --psm 7 -c tessedit_char_whitelist=0123456789.,",
            "--oem 3 --psm 6 -c tessedit_char_whitelist=0123456789.,",
        ]
        for cfg in configs:
            txt = pytesseract.image_to_string(th, config=cfg)
            cleaned = txt.strip().replace("\n", "").replace("\r", "").replace(" ", "")
            if cleaned:
                return cleaned
        return "?"

    pot_txt = None
    hero_txt = None
    pot_rect = _rect_from_section("pot")
    if pot_rect:
        pr = pot_rect
        crop = bgr[pr.y:pr.y+pr.h, pr.x:pr.x+pr.w]
        pot_txt = _ocr_amount(crop)
        cv2.rectangle(overlay, (pr.x, pr.y), (pr.x+pr.w, pr.y+pr.h), (255, 165, 0), 2)
        cv2.putText(overlay, f"$:{pot_txt}", (pr.x, max(0, pr.y-5)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 165, 0), 1, cv2.LINE_AA)

    hero_rect = _rect_from_section("hero_stack")
    if hero_rect:
        hr = hero_rect
        crop = bgr[hr.y:hr.y+hr.h, hr.x:hr.x+hr.w]
        hero_txt = _ocr_amount(crop)
        cv2.rectangle(overlay, (hr.x, hr.y), (hr.x+hr.w, hr.y+hr.h), (0, 215, 255), 2)
        cv2.putText(overlay, f"H:{hero_txt}", (hr.x, max(0, hr.y-5)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 215, 255), 1, cv2.LINE_AA)

    overlay_path = os.path.join(save_dir, "overlay.png")
    cv2.imwrite(overlay_path, overlay)

    # Print results
    print(f"Imagem: {image_path}")
    print(f"Overlay salvo em: {overlay_path}")
    print(f"Cartas da mesa: {board_res}")
    print(f"Cartas do jogador: {player_res}")
    if pot_txt is not None:
        print(f"Pote (center): {pot_txt}")
    if hero_txt is not None:
        print(f"Hero stack: {hero_txt}")


def _latest_capture() -> str:
    files = sorted(glob(os.path.join(os.path.dirname(__file__), "captures_debug", "*.png")))
    return files[-1] if files else None


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Testa OCR e ROIs em um screenshot salvo.")
    parser.add_argument("--image", type=str, default=None, help="Caminho do PNG de teste. Se omitido, usa o último em captures_debug.")
    parser.add_argument("--rect", type=str, default=None, help="Utilitário: passa x,y,w,h para converter em razões relativas ao tamanho da imagem --image.")
    args = parser.parse_args()

    img = args.image or _latest_capture()
    if not img:
        print("Nenhuma imagem encontrada. Rode debug_capture.py primeiro.")
        exit(1)

    if args.rect:
        try:
            x, y, w, h = map(int, args.rect.split(","))
        except Exception:
            print("--rect deve ser no formato x,y,w,h (inteiros)")
            exit(1)
        bgr = cv2.imread(img)
        ih, iw = bgr.shape[:2]
        print("Razões (para roi_config.json):")
        print(f"left:  {x/iw:.5f}")
        print(f"top:   {y/ih:.5f}")
        print(f"width: {w/iw:.5f}")
        print(f"height:{h/ih:.5f}")
        exit(0)

    analyze(img)
