# Drone Video Map

A redistribution of public-domain software for sampling aerial video frames, stitching a panorama, and overlaying it on an interactive map. This edition accepts local video paths and geographic bounds as command-line arguments.

## Usage

```sh
python -m pip install -r requirements.txt
python main.py flight.mp4 --bounds 39.90 116.35 39.92 116.38
```

Set the bounds to your own video's coverage in `south west north east` order. The tool saves `panorama.png` and `map.html` in `map-output/` by default. Use `--fps`, `--max-frames`, and `--output-dir` to change these settings.

The overlay uses the supplied bounds as an approximation. It does not orthorectify imagery or automatically georeference it. The HTML map may retrieve base-map tiles from an external provider.

## License

The source is provided under the terms in `LICENSE`. Dependencies are installed separately under their own licenses.
