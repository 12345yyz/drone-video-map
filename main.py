import argparse
import math
from pathlib import Path

import cv2
import folium
from folium.raster_layers import ImageOverlay


def sample_frames(video: Path, sample_rate: float, max_frames: int):
    capture = cv2.VideoCapture(str(video))
    try:
        if not capture.isOpened():
            raise ValueError(f"Could not open video: {video}")
        fps = capture.get(cv2.CAP_PROP_FPS)
        if not math.isfinite(fps) or fps <= 0:
            raise ValueError("The video did not report a valid frame rate.")

        step = fps / min(fps, sample_rate)
        next_sample = 0.0
        frame_index = 0
        frames = []
        while len(frames) < max_frames:
            ok, frame = capture.read()
            if not ok:
                break
            if frame_index >= round(next_sample):
                frames.append(frame)
                next_sample += step
            frame_index += 1
        return frames
    finally:
        capture.release()


def stitch_frames(frames, output: Path):
    if len(frames) < 2:
        raise ValueError("At least two video frames are required for stitching.")
    stitcher = cv2.Stitcher.create(cv2.Stitcher_PANORAMA)
    status, panorama = stitcher.stitch(frames)
    if status != cv2.Stitcher_OK:
        raise ValueError(f"OpenCV stitching failed (code {status}). Try a clip with more overlap.")
    if not cv2.imwrite(str(output), panorama):
        raise OSError(f"Could not save the panorama: {output}")


def save_map(image: Path, bounds, output: Path):
    (south, west), (north, east) = bounds
    center = [(south + north) / 2, (west + east) / 2]
    result = folium.Map(location=center)
    ImageOverlay(str(image), bounds=bounds, opacity=0.8, alt="Stitched aerial footage").add_to(result)
    result.fit_bounds(bounds)
    result.save(str(output))


def main():
    parser = argparse.ArgumentParser(description="Stitch aerial video frames and overlay them on a map.")
    parser.add_argument("video", type=Path, help="Input video file")
    parser.add_argument("--bounds", nargs=4, type=float, metavar=("SOUTH", "WEST", "NORTH", "EAST"), required=True)
    parser.add_argument("--fps", type=float, default=1.0, help="Frames to sample per second (default: 1)")
    parser.add_argument("--max-frames", type=int, default=20, help="Maximum sampled frames (default: 20)")
    parser.add_argument("--output-dir", type=Path, default=Path("map-output"))
    args = parser.parse_args()

    south, west, north, east = args.bounds
    if not (-90 <= south < north <= 90 and -180 <= west < east <= 180):
        parser.error("Bounds must be ordered as south west north east and within latitude/longitude ranges.")
    if not math.isfinite(args.fps) or args.fps <= 0 or args.max_frames < 2:
        parser.error("Use a positive, finite sampling rate and at least two frames.")
    if not args.video.is_file():
        parser.error(f"Video does not exist: {args.video}")

    try:
        frames = sample_frames(args.video, args.fps, args.max_frames)
        args.output_dir.mkdir(parents=True, exist_ok=True)
        panorama = args.output_dir / "panorama.png"
        map_html = args.output_dir / "map.html"
        stitch_frames(frames, panorama)
        save_map(panorama, [[south, west], [north, east]], map_html)
    except (ValueError, OSError, cv2.error) as error:
        parser.exit(1, f"Error: {error}\n")

    print(f"Panorama: {panorama.resolve()}\nMap: {map_html.resolve()}")


if __name__ == "__main__":
    main()
