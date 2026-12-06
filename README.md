# CRT-Scaler-Processor

A Python + **PyTorch** project for upscaling low-resolution retro game frames (240p/480p) to modern resolutions, so they look like they're on a CRT instead of being blurry or blocky.

The goal is to learn deep learning (tensors, datasets, training loops, convolutional networks) on a problem I care about. Classic scaling algorithms come first as the baseline to beat.

> **Status:** planning. `main.py` is a placeholder.

## The idea

1. **Classic baselines:** nearest-neighbor, integer scaling, bilinear, and "sharp bilinear", all written in NumPy so I understand what each one does to the pixels.
2. **CRT look by hand:** scanlines, a phosphor mask (aperture grille / slot mask), slight bloom and curvature. This also produces the *target* images for training.
3. **Learned upscaler:** a small super-resolution CNN (SRCNN → ESPCN-style with `PixelShuffle`) trained on pairs of
   `low-res frame → high-res CRT-styled frame`, so the network learns the look end-to-end.
4. **Compare:** side-by-side images and metrics (PSNR / SSIM), plus speed per frame. Could it run in real time?

## Roadmap

- [ ] Project setup: virtual env, `requirements.txt`, folder layout
- [ ] Load and save frames with Pillow; nearest / integer / bilinear in NumPy
- [ ] Scanline + shadow-mask filter (the "CRT shader" in Python)
- [ ] Build a dataset of frame pairs (screenshots from emulators I own the games for)
- [ ] First PyTorch model (SRCNN), training loop, loss curves
- [ ] ESPCN with `PixelShuffle` and a comparison against the baselines
- [ ] Run on a short video clip, frame by frame
- [ ] Stretch: export to ONNX and time it, or try it on a live capture

## Planned layout

```
CRT-Scaler-Processor/
├── data/            # raw frames + generated pairs (git-ignored)
├── scalers/         # classic algorithms (NumPy)
├── crt/             # scanline / mask / bloom filters
├── models/          # PyTorch networks
├── train.py
├── upscale.py       # run a trained model on an image or folder
└── requirements.txt
```

## Stack

- Python 3.12+
- NumPy, Pillow, OpenCV (video I/O)
- PyTorch (+ torchvision)
- matplotlib for comparisons and loss curves

## Reading list

- PyTorch "Learn the Basics": https://pytorch.org/tutorials/beginner/basics/intro.html
- SRCNN paper (Dong et al., 2014): https://arxiv.org/abs/1501.00092
- ESPCN / sub-pixel convolution (Shi et al., 2016): https://arxiv.org/abs/1609.05158
- `torch.nn.PixelShuffle`: https://pytorch.org/docs/stable/generated/torch.nn.PixelShuffle.html
- Libretro CRT shader docs (how the hand-made CRT filters work): https://docs.libretro.com/shader/crt/
