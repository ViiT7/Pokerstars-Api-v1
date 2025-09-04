import os
from glob import glob
from typing import Dict, List, Tuple, Optional

import cv2
import numpy as np


TEMPLATES_CACHE: Optional[Dict[str, List[np.ndarray]]] = None


def _preprocess_rank(bgr: np.ndarray, rank_ratio: float = 0.6) -> np.ndarray:
    """
    Prepara a imagem para comparação por template:
    - recorta a parte esquerda (valor) mantendo o símbolo do naipe de fora
    - amplia, gray, normaliza, desfoca, binariza e fechamento leve
    - retorna imagem binária com texto preto (0) em fundo branco (255)
    """
    h, w = bgr.shape[:2]
    rank_w = max(1, int(round(w * rank_ratio)))
    bgr = bgr[:, :rank_w]

    scale = 3
    up = cv2.resize(bgr, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    gray = cv2.cvtColor(up, cv2.COLOR_BGR2GRAY)
    gray = cv2.normalize(gray, None, 0, 255, cv2.NORM_MINMAX)
    gray = cv2.GaussianBlur(gray, (3, 3), 0)
    _, th = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    if th.mean() > 127:
        th = cv2.bitwise_not(th)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
    th = cv2.morphologyEx(th, cv2.MORPH_CLOSE, kernel, iterations=1)
    return th


def _load_templates(base_dir: str) -> Dict[str, List[np.ndarray]]:
    global TEMPLATES_CACHE
    if TEMPLATES_CACHE is not None:
        return TEMPLATES_CACHE

    templates: Dict[str, List[np.ndarray]] = {}
    ranks_dir = os.path.join(base_dir, "templates", "ranks")
    if not os.path.isdir(ranks_dir):
        TEMPLATES_CACHE = {}
        return TEMPLATES_CACHE

    for label_dir in glob(os.path.join(ranks_dir, "*")):
        label = os.path.basename(label_dir)
        imgs = []
        for path in glob(os.path.join(label_dir, "*.png")):
            img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
            if img is None:
                continue
            # binariza e normaliza para preto em branco
            _, img = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            if img.mean() > 127:
                img = cv2.bitwise_not(img)
            imgs.append(img)
        if imgs:
            templates[label] = imgs

    TEMPLATES_CACHE = templates
    return templates


def predict_rank(bgr_roi: np.ndarray, base_dir: Optional[str] = None) -> Tuple[Optional[str], float, float]:
    """
    Prediz o valor da carta usando template matching se houver templates.
    Retorna (label, score, ratio_usado). Se não houver templates, label=None.
    """
    if base_dir is None:
        base_dir = os.path.dirname(__file__)

    templates = _load_templates(base_dir)
    if not templates:
        return None, 0.0, 0.0

    best_label = None
    best_score = -1.0
    best_ratio = 0.0

    for ratio in (0.55, 0.60, 0.65, 0.70):
        roi_bin = _preprocess_rank(bgr_roi, ratio)
        for label, tpls in templates.items():
            for tpl in tpls:
                # redimensiona ROI para o tamanho do template
                roi_resized = cv2.resize(roi_bin, (tpl.shape[1], tpl.shape[0]), interpolation=cv2.INTER_AREA)
                # correlação normalizada, resultado 1x1
                res = cv2.matchTemplate(roi_resized, tpl, cv2.TM_CCOEFF_NORMED)
                score = float(res[0][0])
                if score > best_score:
                    best_score = score
                    best_label = label
                    best_ratio = ratio

    # Aceita se acima do limiar
    threshold = 0.55
    if best_score >= threshold:
        # normaliza rótulo (ex.: T -> 10, t10 -> 10)
        lab = best_label.strip().upper()
        if lab in ("T", "10", "TEN"):
            lab = "10"
        return lab, best_score, best_ratio
    return None, best_score, best_ratio

