import io
import cv2
import numpy as np
from PIL import Image
from typing import Set, List

from core.exceptions import QRDecodingError
from core.logging import logger

PYZBAR_AVAILABLE = False
try:
    from pyzbar.pyzbar import decode as pyzbar_decode
    PYZBAR_AVAILABLE = True
except Exception:
    PYZBAR_AVAILABLE = False


class QRDecoder:
    def __init__(self):
        self.detector = cv2.QRCodeDetector()

    def decode_bytes(self, image_bytes: bytes) -> Set[str]:
        payloads: Set[str] = set()
        if not image_bytes:
            return payloads

        try:
            pil_image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
            cv_image = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
        except Exception:
            return payloads

        variants = self._build_preprocessed_variants(cv_image)

        for var in variants:
            decoded = self._decode_single_variant(var)
            for item in decoded:
                if item and item.strip():
                    payloads.add(item.strip())

        return payloads

    def _decode_single_variant(self, img_np: np.ndarray) -> List[str]:
        hits: List[str] = []

        if PYZBAR_AVAILABLE:
            try:
                results = pyzbar_decode(img_np)
                for res in results:
                    data = res.data.decode("utf-8", errors="ignore")
                    if data:
                        hits.append(data)
            except Exception:
                pass

        try:
            retval, decoded_info, _, _ = self.detector.detectAndDecodeMulti(img_np)
            if retval and decoded_info:
                for info in decoded_info:
                    if info:
                        hits.append(info)
            else:
                info, _, _ = self.detector.detectAndDecode(img_np)
                if info:
                    hits.append(info)
        except Exception:
            pass

        return hits

    def _build_preprocessed_variants(self, cv_img: np.ndarray) -> List[np.ndarray]:
        variants: List[np.ndarray] = [cv_img]

        try:
            gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
            variants.append(gray)

            clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
            enhanced = clahe.apply(gray)
            variants.append(enhanced)

            thresh = cv2.adaptiveThreshold(
                enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
            )
            variants.append(thresh)

            kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]], dtype=np.float32)
            sharpened = cv2.filter2D(gray, -1, kernel)
            variants.append(sharpened)
        except Exception:
            pass

        return variants
