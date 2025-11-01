import argparse
import sys
from typing import Iterable

try:
    import cv2  # type: ignore
except Exception:
    cv2 = None  # OpenCV is optional except for webcam or preprocessing

from PIL import Image
from pylibdmtx.pylibdmtx import decode as dmtx_decode


def decode_pil(pil_img: Image.Image) -> list[str]:
    results = dmtx_decode(pil_img)
    out: list[str] = []
    for r in results:
        try:
            out.append(r.data.decode("utf-8", errors="replace"))
        except Exception:
            out.append(r.data.decode("latin1", errors="replace"))
    return out


def preprocess_image_for_dmtx(pil_img: Image.Image) -> Image.Image:
    if cv2 is None:
        return pil_img
    # Local import to avoid requiring numpy unless preprocessing is used
    import numpy as np  # type: ignore
    # Convert PIL -> OpenCV gray
    cv_img = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
    gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
    # Gentle denoise and adaptive thresholding for tough images
    gray = cv2.bilateralFilter(gray, 9, 75, 75)
    thr = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                                cv2.THRESH_BINARY, 31, 10)
    from PIL import Image as _Image
    return _Image.fromarray(thr)


def decode_image_file(path: str, preprocess: bool) -> int:
    try:
        img = Image.open(path)
    except Exception as e:
        print(f"Failed to open image: {e}")
        return 2

    if preprocess:
        if cv2 is None:
            print("Preprocess requested, but OpenCV is not available. Run: pip install opencv-python")
        else:
            # Apply preprocessing path
            img = preprocess_image_for_dmtx(img)

    payloads = decode_pil(img)
    if not payloads:
        print("No Data Matrix code detected")
        return 1
    for p in payloads:
        print(p)
    return 0


def decode_webcam(camera_index: int) -> int:
    if cv2 is None:
        print("Webcam mode requires OpenCV. Run: pip install opencv-python")
        return 2
    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        print(f"Could not open camera index {camera_index}")
        return 2
    seen = set()
    print("Press 'q' to quit.")
    while True:
        ok, frame = cap.read()
        if not ok:
            print("Failed to read frame")
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        # Convert to PIL and decode
        from PIL import Image as _Image
        pil = _Image.fromarray(gray)
        res = decode_pil(pil)
        for txt in res:
            if txt not in seen:
                print(txt)
                seen.add(txt)
        cv2.imshow("DataMatrix Scanner", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    cap.release()
    cv2.destroyAllWindows()
    return 0


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Decode Data Matrix codes from an image or webcam.")
    g = parser.add_mutually_exclusive_group(required=True)
    g.add_argument("--image", "-i", help="Path to image file to decode")
    g.add_argument("--webcam", "-w", action="store_true", help="Use webcam to scan live")
    parser.add_argument("--camera-index", type=int, default=0, help="Webcam index (default 0)")
    parser.add_argument("--preprocess", action="store_true", help="Apply preprocessing for tough images (requires OpenCV)")

    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.image:
        return decode_image_file(args.image, args.preprocess)
    else:
        return decode_webcam(args.camera_index)


if __name__ == "__main__":
    sys.exit(main())
