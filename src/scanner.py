import cv2
import numpy as np
import google.generativeai as genai
import json
from PIL import Image

class BookScanner:
    def __init__(self, api_key):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-3-flash-preview')
        
        self.TARGET_HEIGHT = 3508
        self.TARGET_WIDTH = 2480
        self.BLOCK_SIZE = 61
        self.C_CONST = 15

    def _ask_gemini_logic(self, img_cv2):
        """
        Pede para a IA identificar a orientação física da página.
        """
        img_rgb = cv2.cvtColor(img_cv2, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(img_rgb)

        # PROMPT OTIMIZADO: Pergunta onde está o TOPO da página.
        prompt = """
        Look at this book page. Locate the top of the text/header.
        Return a raw JSON object with:
        
        1. "top_position": Where is the top of the page currently pointing?
           - "UP": Text is upright (readable normally).
           - "RIGHT": The top of the page is pointing to the right side of the image.
           - "LEFT": The top of the page is pointing to the left side of the image.
           - "DOWN": The text is upside down.
        
        2. "layout": "SINGLE" or "DOUBLE".
        """

        try:
            response = self.model.generate_content([prompt, pil_img])
            text = response.text.replace('```json', '').replace('```', '').strip()
            return json.loads(text)
        except Exception:
            return {"top_position": "UP", "layout": "SINGLE"}

    def _apply_rotation(self, img, orientation):
        """ Aplica a correção baseada na posição física do topo """
        print(f"   [Orientação] Topo detectado na: {orientation}")
        
        if orientation == "UP":
            return img # Já está certo
            
        elif orientation == "RIGHT":
            # Se o topo está na Direita, precisamos girar para a Esquerda (Anti-Horário)
            return cv2.rotate(img, cv2.ROTATE_90_COUNTERCLOCKWISE)
            
        elif orientation == "LEFT":
            # Se o topo está na Esquerda, precisamos girar para a Direita (Horário)
            return cv2.rotate(img, cv2.ROTATE_90_CLOCKWISE)
            
        elif orientation == "DOWN":
            return cv2.rotate(img, cv2.ROTATE_180)
            
        return img

    # --- (Os métodos de geometria abaixo permanecem IDÊNTICOS à versão anterior) ---
    def _find_page_contour(self, img):
        ratio = img.shape[0] / 800.0
        h = int(img.shape[0] / ratio)
        w = int(img.shape[1] / ratio)
        small = cv2.resize(img, (w, h))
        small = cv2.copyMakeBorder(small, 10, 10, 10, 10, cv2.BORDER_CONSTANT, value=[0,0,0])
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        edged = cv2.Canny(blurred, 30, 150)
        edged = cv2.dilate(edged, np.ones((5,5), np.uint8), iterations=2)
        cnts, _ = cv2.findContours(edged, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
        cnts = sorted(cnts, key=cv2.contourArea, reverse=True)[:5]
        screenCnt = None
        for c in cnts:
            if len(cv2.approxPolyDP(c, 0.02 * cv2.arcLength(c, True), True)) == 4:
                screenCnt = cv2.approxPolyDP(c, 0.02 * cv2.arcLength(c, True), True)
                break
        if screenCnt is None and cnts:
            screenCnt = np.int0(cv2.boxPoints(cv2.minAreaRect(cnts[0])))
        if screenCnt is None: return None
        return (screenCnt.reshape(4, 2) - [10, 10]) * ratio

    def _order_points(self, pts):
        rect = np.zeros((4, 2), dtype="float32")
        s = pts.sum(axis=1)
        rect[0], rect[2] = pts[np.argmin(s)], pts[np.argmax(s)]
        diff = np.diff(pts, axis=1)
        rect[1], rect[3] = pts[np.argmin(diff)], pts[np.argmax(diff)]
        return rect

    def _four_point_transform(self, image, pts):
        rect = self._order_points(pts)
        dst = np.array([[0, 0], [self.TARGET_WIDTH - 1, 0], [self.TARGET_WIDTH - 1, self.TARGET_HEIGHT - 1], [0, self.TARGET_HEIGHT - 1]], dtype="float32")
        return cv2.warpPerspective(image, cv2.getPerspectiveTransform(rect, dst), (self.TARGET_WIDTH, self.TARGET_HEIGHT))

    def _clean_image(self, img):
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        return cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, self.BLOCK_SIZE, self.C_CONST)

    def process_image(self, image_path):
        stream = np.fromfile(image_path, dtype=np.uint8)
        original = cv2.imdecode(stream, cv2.IMREAD_COLOR)
        if original is None: raise ValueError(f"Erro: {image_path}")

        # 1. IA Decide Orientação Física
        ai_data = self._ask_gemini_logic(original)
        
        # 2. Corrige Rotação
        oriented = self._apply_rotation(original, ai_data.get("top_position", "UP"))

        processed_pages = []
        
        # 3. Processa Layout
        if ai_data.get("layout") == "DOUBLE":
            print("   [IA] Página Dupla.")
            h, w = oriented.shape[:2]
            mid, margin = w // 2, int(w * 0.03)
            for side in [oriented[:, 0:mid-margin], oriented[:, mid+margin:w]]:
                pts = self._find_page_contour(side)
                warped = self._four_point_transform(side, pts) if pts is not None else cv2.resize(side, (self.TARGET_WIDTH, self.TARGET_HEIGHT))
                processed_pages.append(self._clean_image(warped))
        else:
            print("   [IA] Página Única.")
            pts = self._find_page_contour(oriented)
            warped = self._four_point_transform(oriented, pts) if pts is not None else cv2.resize(oriented, (self.TARGET_WIDTH, self.TARGET_HEIGHT))
            processed_pages.append(self._clean_image(warped))

        return processed_pages