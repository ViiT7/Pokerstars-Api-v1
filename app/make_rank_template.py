import os
import argparse
from datetime import datetime

import cv2
import numpy as np
from PIL import Image

from rank_recognition import _preprocess_rank


def read_image(path: str):
    bgr = cv2.imread(path)
    if bgr is None:
        pil = Image.open(path).convert("RGB")
        bgr = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    return bgr


def main(image_path: str, label: str, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    bgr = read_image(image_path)
    cv2.namedWindow("make-template", cv2.WINDOW_NORMAL)
    cv2.imshow("make-template", bgr)
    print("Selecione a área do canto da carta (valor + símbolo). ENTER para confirmar.")
    r = cv2.selectROI("make-template", bgr, fromCenter=False, showCrosshair=True)
    cv2.destroyWindow("make-template")
    x, y, w, h = map(int, r)
    if w == 0 or h == 0:
        print("ROI inválida ou cancelada.")
        return
    crop = bgr[y:y+h, x:x+w]
    # recorta internamente para o rank e preprocessa para binário
    bin_rank = _preprocess_rank(crop, 0.6)

    safe = label.strip().upper()
    if safe in ("T", "TEN"):
        safe = "10"
    label_dir = os.path.join(out_dir, safe)
    os.makedirs(label_dir, exist_ok=True)
    fname = datetime.now().strftime("%Y%m%d_%H%M%S_%f") + ".png"
    path = os.path.join(label_dir, fname)
    cv2.imwrite(path, bin_rank)
    print(f"Template salvo em: {path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Cria templates de rank a partir de um screenshot.")
    parser.add_argument("--image", required=True, help="Caminho do screenshot.")
    parser.add_argument("--label", required=True, help="Rótulo do valor: 2-10,J,Q,K,A (T ou TEN vira 10).")
    parser.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "templates", "ranks"), help="Pasta base dos templates.")
    args = parser.parse_args()

    main(args.image, args.label, args.out)

