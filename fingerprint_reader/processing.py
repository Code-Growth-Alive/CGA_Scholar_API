"""Extraction et comparaison intégrées (OpenCV/SIFT) sans dépendance externe.

Ce moteur est un fallback fonctionnel, pas un moteur forensique. Pour une
précision de référence, installer NBIS (mindtct/bozorth3) ou FingerNet : ils
sont détectés automatiquement par `matching.py`.
"""
import base64
import json

from .exceptions import InvalidImage

try:  # pragma: no cover - dépend de l'environnement
    import cv2
except ImportError:  # pragma: no cover
    cv2 = None

try:  # pragma: no cover
    import numpy as np
except ImportError:  # pragma: no cover
    np = None

MIN_DIMENSION = 96
MAX_DIMENSION = 900
MAX_FEATURES = 200
MIN_KEYPOINTS = 8
MIN_FOREGROUND_RATIO = 0.04


def dependencies_available():
    return cv2 is not None and np is not None


def _require_dependencies():
    if not dependencies_available():
        from .exceptions import BackendUnavailable

        raise BackendUnavailable(
            "Le moteur intégré requiert numpy et opencv-python-headless."
        )


def decode_image(image_bytes):
    """Décode une image (JPEG/PNG/BMP...) en niveaux de gris validés."""
    _require_dependencies()
    if not image_bytes:
        raise InvalidImage("Aucune image fournie.")

    buffer = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(buffer, cv2.IMREAD_GRAYSCALE)
    if image is None:
        try:
            from io import BytesIO

            from PIL import Image

            with Image.open(BytesIO(image_bytes)) as pil:
                image = np.array(pil.convert("L"))
        except Exception as exc:
            raise InvalidImage("Format d'image non pris en charge.") from exc

    if image is None or image.size == 0:
        raise InvalidImage("Image illisible.")
    height, width = image.shape[:2]
    if min(height, width) < MIN_DIMENSION:
        raise InvalidImage(
            f"Image trop petite ({width}×{height}); minimum {MIN_DIMENSION} px."
        )
    if max(height, width) > MAX_DIMENSION:
        scale = MAX_DIMENSION / max(height, width)
        image = cv2.resize(
            image,
            (int(width * scale), int(height * scale)),
            interpolation=cv2.INTER_AREA,
        )
    return image


def _foreground_mask(image):
    enhanced = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8)).apply(image)
    blurred = cv2.GaussianBlur(enhanced, (5, 5), 0)
    mean = cv2.boxFilter(blurred.astype(np.float32), -1, (15, 15))
    sqmean = cv2.boxFilter(
        np.square(blurred.astype(np.float32)), -1, (15, 15)
    )
    variance = sqmean - np.square(mean)
    threshold = max(12.0, float(np.percentile(variance, 35)))
    mask = (variance > threshold).astype(np.uint8) * 255
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
    return enhanced, mask


def _quality_score(image, mask, keypoint_count):
    ratio = float((mask > 0).mean())
    pixels = image[mask > 0]
    contrast = float(pixels.std()) if pixels.size else 0.0
    score = (
        0.35 * min(ratio / 0.40, 1.0)
        + 0.35 * min(contrast / 55.0, 1.0)
        + 0.30 * min(keypoint_count / 60.0, 1.0)
    )
    return int(round(max(0.0, min(score, 1.0)) * 100))


def extract_template(image):
    """Extrait un gabarit SIFT (points d'intérêt de crêtes) et sa qualité."""
    _require_dependencies()
    gray = image if isinstance(image, np.ndarray) else decode_image(image)
    enhanced, mask = _foreground_mask(gray)
    foreground_ratio = float((mask > 0).mean())
    if foreground_ratio < MIN_FOREGROUND_RATIO:
        raise InvalidImage("Empreinte non détectée (zone utile insuffisante).")

    sift = cv2.SIFT_create(
        nfeatures=MAX_FEATURES,
        contrastThreshold=0.01,
        edgeThreshold=10,
        sigma=1.6,
    )
    keypoints, descriptors = sift.detectAndCompute(enhanced, mask)
    if descriptors is None or len(keypoints) < MIN_KEYPOINTS:
        raise InvalidImage(
            "Trop peu de minuties détectées; nettoyez le capteur et réessayez."
        )

    ordered = sorted(
        zip(keypoints, descriptors), key=lambda item: item[0].response, reverse=True
    )[:MAX_FEATURES]
    keypoints = [item[0] for item in ordered]
    descriptors = np.stack([item[1] for item in ordered]).astype(np.float32)

    template = {
        "version": 1,
        "backend": "BUILTIN",
        "width": int(gray.shape[1]),
        "height": int(gray.shape[0]),
        "keypoints": [
            [
                round(float(kp.pt[0]), 2),
                round(float(kp.pt[1]), 2),
                round(float(kp.angle), 2),
                round(float(kp.size), 2),
                round(float(kp.response), 4),
            ]
            for kp in keypoints
        ],
        "descriptors": base64.b64encode(descriptors.tobytes()).decode("ascii"),
    }
    return template, _quality_score(gray, mask, len(keypoints)), len(keypoints)


def _template_arrays(template):
    if not isinstance(template, dict) or template.get("backend") != "BUILTIN":
        return None
    keypoints = template.get("keypoints") or []
    encoded = template.get("descriptors")
    if not keypoints or not encoded:
        return None
    try:
        raw = base64.b64decode(encoded)
        descriptors = np.frombuffer(raw, dtype=np.float32).reshape(len(keypoints), -1)
    except Exception:
        return None
    points = np.array([[kp[0], kp[1]] for kp in keypoints], dtype=np.float32)
    return points, descriptors


def match_templates(probe, gallery):
    """Compare deux gabarits SIFT. Retourne (score 0..1, nb de correspondances)."""
    _require_dependencies()
    probe_data = _template_arrays(probe)
    gallery_data = _template_arrays(gallery)
    if probe_data is None or gallery_data is None:
        return None, 0

    probe_points, probe_desc = probe_data
    gallery_points, gallery_desc = gallery_data
    if not len(probe_desc) or not len(gallery_desc):
        return 0.0, 0

    matcher = cv2.BFMatcher(cv2.NORM_L2)
    try:
        pairs = matcher.knnMatch(probe_desc, gallery_desc, k=2)
    except cv2.error:
        return 0.0, 0
    good = [
        first
        for pair in pairs
        if len(pair) == 2
        for first, second in [pair]
        if first.distance < 0.75 * second.distance
    ]
    if len(good) < 4:
        return 0.0, len(good)

    source = probe_points[[match.queryIdx for match in good]].reshape(-1, 1, 2)
    target = gallery_points[[match.trainIdx for match in good]].reshape(-1, 1, 2)
    _, inliers = cv2.estimateAffinePartial2D(
        source, target, method=cv2.RANSAC, ransacReprojThreshold=8.0
    )
    inlier_count = int(inliers.sum()) if inliers is not None else 0
    denominator = max(1, min(len(probe_desc), len(gallery_desc)))
    return round(inlier_count / denominator, 4), inlier_count


def extract_features(image_data):
    """Compatibilité : renvoie directement le gabarit extrait."""
    template, quality, count = extract_template(image_data)
    return {
        "template": template,
        "template_data": json.dumps(template),
        "algorithm": "BUILTIN",
        "quality": quality,
        "minutiae_count": count,
    }


def match_fingerprint(probe_template, template_list):
    """Compatibilité : meilleure correspondance dans une liste de gabarits."""
    best = {"score": 0.0, "match": False, "staff_id": None}
    for item in template_list:
        score, _ = match_templates(probe_template, item)
        if score is not None and score > best["score"]:
            best = {
                "score": score,
                "match": False,
                "staff_id": item.get("staff_id") if isinstance(item, dict) else None,
            }
    return best
