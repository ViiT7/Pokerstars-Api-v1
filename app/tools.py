import cv2
import numpy as np
from datetime import datetime
from PIL import Image
import pytesseract
import os
import json
import win32gui
import win32ui
from ctypes import windll
import settings
import models



def readPlayerCards(filename: str) -> list:
    cards = []

    image = cv2.imread(filename)
    h, w = image.shape[:2]

    rects = __rects_from_cfg("player", w, h)
    if len(rects) >= 2:
        x1, y1, x2, y2 = rects[0]
        x3, y3, x4, y4 = rects[1]
        card1 = image[y1:y2, x1:x2]
        card2 = image[y3:y4, x3:x4]

        # if card not on table yet (use orange felt detection)
        if not emptyCard(card2):
            cards.append(cardInfo(card1))
            cards.append(cardInfo(card2))

    return cards

def readTableCards(filename: str) -> list:
    cards = []

    image = cv2.imread(filename)
    h, w = image.shape[:2]

    rects = __rects_from_cfg("board", w, h)
    for x1, y1, x2, y2 in rects:
        card_roi = image[y1:y2, x1:x2]
        if not emptyCard(card_roi):
            cards.append(cardInfo(card_roi))

    return cards


def emptyCard(img) -> bool:
    img_hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    orange_lower = np.array([10, 100, 20], np.uint8)
    orange_upper = np.array([25, 255, 255], np.uint8)
    orange_mask = cv2.inRange(img_hsv, orange_lower, orange_upper)
    orange_ratio = float(np.count_nonzero(orange_mask)) / max(1, img.shape[0] * img.shape[1])
    # Original limiar era ~100/176 ~= 0.57
    return orange_ratio > 0.55

pytesseract.pytesseract.tesseract_cmd = settings.tesseract_path

def __searchHwnds(name: str) -> list:
    """
    Searches for windows by partial name and returns list of hwnd
    """
    hwnds = []
    needle = name.lower()
    def foreach_window(hwnd, lParam):
        title = win32gui.GetWindowText(hwnd)
        if not title:
            return
        if needle in title.lower():
            hwnds.append(hwnd)
    win32gui.EnumWindows(foreach_window, None)
    return hwnds

def grabScreen(windows: list) -> list:
    """
    Takes screenshots and returns list of models.Screenshot objects

    Credits to hazzey from stackoverflow 
    I've just edited his function to search for windows by partial name, screenshot all of them and grab table name
    
    https://stackoverflow.com/questions/19695214/python-screenshot-of-inactive-window-printwindow-win32gui
    """
    screenshots = []
    for hwnd in windows:
        left, top, right, bot = win32gui.GetWindowRect(hwnd)
        w = right - left
        h = bot - top
        hwndDC = win32gui.GetWindowDC(hwnd)
        mfcDC  = win32ui.CreateDCFromHandle(hwndDC)
        saveDC = mfcDC.CreateCompatibleDC()

        saveBitMap = win32ui.CreateBitmap()
        saveBitMap.CreateCompatibleBitmap(mfcDC, w, h)

        saveDC.SelectObject(saveBitMap)

        # Tenta renderizar conteúdo completo (2). Em alguns ambientes retorna 0.
        result = windll.user32.PrintWindow(hwnd, saveDC.GetSafeHdc(), 2)
        if result != 1:
            # Fallback para modo antigo
            result = windll.user32.PrintWindow(hwnd, saveDC.GetSafeHdc(), 0)

        bmpinfo = saveBitMap.GetInfo()
        bmpstr = saveBitMap.GetBitmapBits(True)

        im = Image.frombuffer(
            'RGB',
            (bmpinfo['bmWidth'], bmpinfo['bmHeight']),
            bmpstr, 'raw', 'BGRX', 0, 1)

        win32gui.DeleteObject(saveBitMap.GetHandle())
        saveDC.DeleteDC()
        mfcDC.DeleteDC()
        win32gui.ReleaseDC(hwnd, hwndDC)

        if result == 1:
            filename = datetime.now().strftime("%H%M%S_%f") + '.png'
            im.save(filename)
            tablename = win32gui.GetWindowText(hwnd).split("-")[0]
            screenshot = models.Screenshot(tablename, filename)
            screenshots.append(screenshot)
    return screenshots



def moveAndResizeWindows() -> list:
    """
    Moving windows is not really important. Only windows size matters
    this function prepares windows, it can be easly changed if anything will require visibility
    returns output of __searchHwnds (all found hwnds)
    """
    name = "Limit" # partial window name

    game_window = [0,0,640,540]
    game_windows = __searchHwnds(name)
    for hwnd in game_windows:
        win32gui.MoveWindow(hwnd, *game_window, True)
    return game_windows

def cardInfo(image) -> models.Card:
    """
    Calls __getCardValue and __getCardColor and returns Card object
    """
    card = models.Card(__getCardValue(cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)),
        __getCardColor(image))

    return card

def __getCardValue(image) -> str:
    """
    Do not use, it's is being called by cardInfo()
    
    Takes an image and returns card as a string:
        -> 2
        -> ...
        -> A
        -> X - error

    Uses --pcm 7 and --pcm 9 if first one fails
    Tested on grayscale images, more tests are requied.
    """
    card = pytesseract.image_to_string(image, config=settings.config_single_line).replace("\f", "").replace("\n", "").replace("\r", "").replace(" ", "")
    try:
        if card in '23456789JQKA':
            return card[0]
        elif '10' in card:
            return card[:2]
    except:
        try:
            card = pytesseract.image_to_string(image, config=settings.config_single_word).replace("\f", "").replace("\n", "").replace("\r", "").replace(" ", "")
            if card in '23456789JQKA':
                return card[0]
            elif '10' in card:
                return card[:2]
        except:
            return "?"
    return "X"

def __getCardColor(image) -> models.Colors:
    """
    Do not use, it's is being called by cardInfo()

    Takes an image in BGR format an returns a string:
        -> Tile
        -> Heart 
        -> Clover
        -> Pike
        -> Error
    """
    image = cv2.cvtColor(image, cv2.COLOR_BGR2HSV) 
    if __checkBlue(image):
        return models.Colors.Tiles
    elif __checkRed(image):
        return models.Colors.Hearts
    elif __checkGreen(image):
        return models.Colors.Clovers
    elif __checkBlack(image):
        return models.Colors.Pikes
    return models.Colors.Error

def __checkRed(img) -> bool:
    red_lower = np.array([136, 87, 111], np.uint8)
    red_upper = np.array([180, 255, 255], np.uint8)
    red_mask = cv2.inRange(img, red_lower, red_upper)
    ratio = float(np.count_nonzero(red_mask)) / max(1, img.shape[0] * img.shape[1])
    return ratio > 0.17
        
def __checkGreen(img) -> bool:
    green_lower = np.array([25, 52, 72], np.uint8)
    green_upper = np.array([102, 255, 255], np.uint8)
    green_mask = cv2.inRange(img, green_lower, green_upper)
    ratio = float(np.count_nonzero(green_mask)) / max(1, img.shape[0] * img.shape[1])
    return ratio > 0.17

def __checkBlue(img) -> bool:
    blue_lower = np.array([94, 80, 2], np.uint8)
    blue_upper = np.array([120, 255, 255], np.uint8)
    blue_mask = cv2.inRange(img, blue_lower, blue_upper)
    ratio = float(np.count_nonzero(blue_mask)) / max(1, img.shape[0] * img.shape[1])
    return ratio > 0.17

def __checkBlack(img) -> bool:
    black_lower = np.array([0, 0, 0], np.uint8)
    black_upper = np.array([50, 50, 50], np.uint8)
    black_mask = cv2.inRange(img, black_lower, black_upper)
    ratio = float(np.count_nonzero(black_mask)) / max(1, img.shape[0] * img.shape[1])
    return ratio > 0.114

# -----------------
# ROI configuration
# -----------------

_ROI_CONFIG_CACHE = None


def __load_roi_config():
    global _ROI_CONFIG_CACHE
    if _ROI_CONFIG_CACHE is not None:
        return _ROI_CONFIG_CACHE
    try:
        cfg_path = os.path.join(os.path.dirname(__file__), "roi_config.json")
        with open(cfg_path, "r", encoding="utf-8") as f:
            _ROI_CONFIG_CACHE = json.load(f)
    except Exception:
        _ROI_CONFIG_CACHE = None
    return _ROI_CONFIG_CACHE


def __rects_from_cfg(section_key: str, img_w: int, img_h: int):
    cfg = __load_roi_config()
    if not cfg or section_key not in cfg:
        # fallback to original hardcoded positions assuming 640x540
        if section_key == "player":
            # original rects
            rects = []
            # [x1,x2,y1,y2] -> convert to x1,y1,x2,y2
            r1 = [285, 296, 298, 312]
            diff = 37
            r2 = [285 + diff, 296 + diff, 298, 312]
            for r in (r1, r2):
                rects.append((r[0], r[2], r[1], r[3]))
            return rects
        if section_key == "board":
            rects = []
            cards_y1, cards_y2 = 174, 190
            cards_diff = 39
            x1, x2 = 226, 237
            for i in range(5):
                left = x1 + cards_diff * i
                right = x2 + cards_diff * i
                rects.append((left, cards_y1, right, cards_y2))
            return rects

    section = cfg[section_key]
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
        rects.append((x, y, x + w, y + h))
    return rects
