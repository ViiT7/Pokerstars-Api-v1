import os
import argparse
from datetime import datetime
from ctypes import windll

from PIL import Image, ImageGrab
import win32gui
import win32ui
import win32con


def _enum_windows(patterns):
    """
    Return a list of (hwnd, title) for visible top-level windows whose title
    contains any of the provided case-insensitive patterns.
    """
    found = []

    def cb(hwnd, _):
        if not win32gui.IsWindowVisible(hwnd):
            return
        title = win32gui.GetWindowText(hwnd)
        if not title:
            return
        low = title.lower()
        if any(p.lower() in low for p in patterns):
            found.append((hwnd, title))

    win32gui.EnumWindows(cb, None)
    return found


def _restore_and_resize(hwnd, width=1280, height=800, x=50, y=50):
    """
    Ensure window is restored (not minimized) and move/resize it.
    """
    try:
        # Restore if minimized
        placement = win32gui.GetWindowPlacement(hwnd)
        show_cmd = placement[1]
        if show_cmd == win32con.SW_SHOWMINIMIZED:
            win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
        
        # Bring window to front
        win32gui.SetForegroundWindow(hwnd)
        
        # Small delay to ensure window is ready
        import time
        time.sleep(0.5)
        
        # Move + resize
        win32gui.MoveWindow(hwnd, x, y, width, height, True)
        
        # Another small delay after resize
        time.sleep(0.3)
        
    except Exception:
        # Best-effort; continue even if moving fails
        pass


def _screenshot_printwindow(hwnd):
    """
    Capture a window using PrintWindow with PW_RENDERFULLCONTENT (2).
    Returns a PIL.Image if successful, else None.
    """
    try:
        # Ensure window is visible and not minimized
        if not win32gui.IsWindowVisible(hwnd):
            return None
            
        left, top, right, bottom = win32gui.GetWindowRect(hwnd)
        w = max(1, right - left)
        h = max(1, bottom - top)
        
        # Skip if window is too small (likely minimized or invalid)
        if w < 100 or h < 100:
            return None

        hwndDC = win32gui.GetWindowDC(hwnd)
        mfcDC = win32ui.CreateDCFromHandle(hwndDC)
        saveDC = mfcDC.CreateCompatibleDC()

        saveBitMap = win32ui.CreateBitmap()
        saveBitMap.CreateCompatibleBitmap(mfcDC, w, h)
        saveDC.SelectObject(saveBitMap)

        # Try multiple methods for better capture
        result = 0
        
        # Method 1: PW_RENDERFULLCONTENT (best for modern apps)
        result = windll.user32.PrintWindow(hwnd, saveDC.GetSafeHdc(), 2)
        if result != 1:
            # Method 2: Standard PrintWindow
            result = windll.user32.PrintWindow(hwnd, saveDC.GetSafeHdc(), 0)
        if result != 1:
            # Method 3: BitBlt as fallback
            result = windll.gdi32.BitBlt(saveDC.GetSafeHdc(), 0, 0, w, h, hwndDC, 0, 0, 0x00CC0020)

        bmpinfo = saveBitMap.GetInfo()
        bmpstr = saveBitMap.GetBitmapBits(True)

        img = Image.frombuffer(
            'RGB',
            (bmpinfo['bmWidth'], bmpinfo['bmHeight']),
            bmpstr, 'raw', 'BGRX', 0, 1
        )

        # Cleanup GDI objects
        win32gui.DeleteObject(saveBitMap.GetHandle())
        saveDC.DeleteDC()
        mfcDC.DeleteDC()
        win32gui.ReleaseDC(hwnd, hwndDC)

        # Check if image is not completely black/empty
        if result == 1:
            # Convert to grayscale to check if image has content
            gray = img.convert('L')
            # If more than 5% of pixels are not black, consider it valid
            non_black_pixels = sum(1 for pixel in gray.getdata() if pixel > 10)
            total_pixels = gray.size[0] * gray.size[1]
            if non_black_pixels > total_pixels * 0.05:
                return img
        
        return None
    except Exception:
        return None


def _screenshot_region(hwnd):
    """
    Fallback: capture screen region bounding the window using PIL.ImageGrab.
    Works only if the region is visible and not covered.
    """
    try:
        left, top, right, bottom = win32gui.GetWindowRect(hwnd)
        bbox = (left, top, right, bottom)
        return ImageGrab.grab(bbox=bbox)
    except Exception:
        return None


def capture_all(search_patterns=None, out_dir="captures_hd", width=1280, height=800, only_active=False, select_indices=None):
    """
    - Find PokerStars tables by title patterns
    - Restore + resize to larger default
    - Capture full-window PNGs
    Returns a list of (title, path, method) for each capture.
    """
    if search_patterns is None:
        # Focado em mesas de poker com "Limit" no nome
        search_patterns = [
            "limit",
            "hold'em",
            "pokerstars",
        ]

    os.makedirs(out_dir, exist_ok=True)

    windows = _enum_windows(search_patterns)
    if not windows:
        return []
    
    # Filter to only windows with "Limit" in the title (poker tables)
    limit_windows = []
    for hwnd, title in windows:
        if "limit" in title.lower():
            limit_windows.append((hwnd, title))
    
    # If no "Limit" windows found, use all windows
    if limit_windows:
        windows = limit_windows

    # Filtra pela janela ativa, se solicitado
    if only_active:
        active = win32gui.GetForegroundWindow()
        windows = [(h, t) for (h, t) in windows if h == active]
        if not windows:
            # se a ativa não bater, mantenha todas
            windows = _enum_windows(search_patterns)

    # Seleção por índices (ex.: [0,2])
    if select_indices is not None:
        sel = []
        for i in select_indices:
            if 0 <= i < len(windows):
                sel.append(windows[i])
        if sel:
            windows = sel

    results = []

    for hwnd, title in windows:
        if not win32gui.IsWindow(hwnd):
            continue

        _restore_and_resize(hwnd, width=width, height=height)

        img = _screenshot_printwindow(hwnd)
        method = "printwindow"
        if img is None:
            img = _screenshot_region(hwnd)
            method = "region"

        if img is None:
            results.append((title, None, "failed"))
            continue

        fname = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        safe_title = "".join(c for c in title if c.isalnum() or c in ("_", "-", " ")).strip().replace(" ", "_")
        path = os.path.join(out_dir, f"{safe_title}_{fname}.png")
        img.save(path)
        results.append((title, path, method))

    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Captura screenshots de mesas do PokerStars em alta resolução.")
    parser.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "captures_hd"), help="Pasta de saída dos PNGs.")
    parser.add_argument("--width", type=int, default=1920, help="Largura para redimensionar a janela (mínimo 1280).")
    parser.add_argument("--height", type=int, default=1200, help="Altura para redimensionar a janela (mínimo 720).")
    parser.add_argument("--active", action="store_true", help="Capturar somente a janela ativa (mesa atual).")
    parser.add_argument("--all", action="store_true", help="Capturar todas as janelas encontradas.")
    parser.add_argument("--select", type=str, default=None, help="Capturar pelas posições listadas (ex.: 0,2). Use --list para ver índices.")
    parser.add_argument("--list", action="store_true", help="Listar janelas encontradas e sair.")
    args = parser.parse_args()

    # Normaliza limites mínimos para HD
    w = max(1280, int(args.width))
    h = max(720, int(args.height))

    windows = _enum_windows(["limit", "hold'em", "pokerstars"])
    if args.list:
        if not windows:
            print("Nenhuma janela encontrada.")
        else:
            print("Janelas detectadas:")
            for i, (_, title) in enumerate(windows):
                print(f"[{i}] {title}")
        raise SystemExit(0)

    select_indices = None
    if args.select:
        try:
            select_indices = [int(x) for x in args.select.split(",") if x.strip() != ""]
        except Exception:
            print("--select deve ser algo como: 0,2,3")
            raise SystemExit(1)

    if not args.all and not args.active and select_indices is None:
        # Se nada especificado, padrão: ativa
        args.active = True

    captures = capture_all(out_dir=args.out, width=w, height=h, only_active=args.active, select_indices=select_indices)
    if not captures:
        print("Nenhuma janela correspondente encontrada. Abra a mesa do PokerStars e tente novamente.")
    else:
        print("Resultados da captura:")
        for title, path, method in captures:
            print(f"- {title} -> {path if path else 'Falhou'} (método: {method})")

