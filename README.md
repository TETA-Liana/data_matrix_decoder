# Data Matrix Decoder (Python + Web)

## Python CLI

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Decode from an image file:

```bash
python dm_decode.py --image path/to/datamatrix.png
```

3. Tough images (denoise/threshold):

```bash
python dm_decode.py --image path/to/datamatrix.png --preprocess
```

4. Live webcam scanner (press `q` to quit):

```bash
python dm_decode.py --webcam
```

## Web camera page

Open `web/scanner.html` in a modern browser (Edge/Chrome). Grant camera permission and watch results print on screen and console.
