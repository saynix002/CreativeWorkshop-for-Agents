"""Burn a moving waveform strip onto a video."""
import os


def waveform_overlay(adapter, inp, settings, out_dir):
    s = settings or {}
    info = adapter._probe(inp)
    if not info.get("has_audio"):
        raise ValueError("video has no audio track to draw")
    height = int(s.get("height", 120) or 120)
    color = str(s.get("color", "#7C5CFF") or "#7C5CFF").lstrip("#")
    position = str(s.get("position", "bottom") or "bottom")
    opacity = float(s.get("opacity", 0.85) or 0.85)
    if height < 24 or height > 480:
        raise ValueError("height must be between 24 and 480")
    if opacity < 0.1 or opacity > 1:
        raise ValueError("opacity must be between 0.1 and 1")
    if position not in ("top", "bottom", "center"):
        raise ValueError("position must be top, bottom, or center")
    y = {"top": "0", "bottom": f"H-{height}", "center": f"(H-{height})/2"}[position]
    mode = str(s.get("mode", "cline") or "cline")
    if mode not in ("cline", "line", "p2p", "point"):
        raise ValueError("mode must be cline, line, p2p, or point")
    out = os.path.join(out_dir, "waveform-video.mp4")
    filt = (
        f"[0:a]showwaves=s={info['width']}x{height}:mode={mode}:colors=0x{color}:rate={max(1, int(info.get('fps') or 25))},"
        f"format=yuva420p,colorchannelmixer=aa={opacity:.3f}[wave];"
        f"[0:v][wave]overlay=0:{y}:shortest=1[v]"
    )
    adapter._run([
        "-i", inp, "-filter_complex", filt, "-map", "[v]", "-map", "0:a",
        *adapter._video_encode_args(), out,
    ])
    result = adapter._video_out(out, "mp4")
    result["props"]["waveform_height"] = height
    result["props"]["position"] = position
    return {"video": result}


def waveform_strip_size(adapter, inp, settings):
    info = adapter._probe(inp)
    height = int((settings or {}).get("height", 120) or 120)
    width = int(info.get("width") or 0)
    if width <= 0:
        raise ValueError("could not read video width")
    return width, height

def waveform_y(position, canvas_height, strip_height):
    if position == "top":
        return 0
    if position == "center":
        return max(0, (canvas_height - strip_height) // 2)
    if position == "bottom":
        return max(0, canvas_height - strip_height)
    raise ValueError("position must be top, bottom, or center")


def waveform_color(value):
    text = str(value or "#7C5CFF").strip().lstrip("#")
    if len(text) != 6:
        raise ValueError("color must be a 6-digit hex value")
    return text
