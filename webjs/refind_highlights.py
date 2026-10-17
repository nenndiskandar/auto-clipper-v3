#!/usr/bin/env python3
"""Regenerate highlights untuk sesi yang sudah ada.
Usage: refind_highlights.py <session_id> <num_clips|0> <result_file>
Result JSON: {ok, count?, error?}: highlights ditulis ulang ke session_data.json sesi tsb.
Satu URL satu sesi: find jalan di workdir isolasi (<sesi>/_refind_tmp) agar
tidak bikin folder ganda output/sessions/<video_id>."""
import sys
import json
import shutil
import traceback
from pathlib import Path

SID = sys.argv[1]
NUM_CLIPS = int(sys.argv[2])
RESULT_FILE = sys.argv[3]

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clip_common import APP_DIR, build_core, write_json
from utils.logger import debug_log


def _progress_cb(message, fraction):
    try:
        pct = max(0.0, min(1.0, float(fraction))) * 100.0
        debug_log(f"[progress] {message} (overall: {pct:.1f}%)", flush=True)
    except Exception:
        pass


def main():
    core, cfg = build_core()
    num = "auto"
    sess_dir = Path(APP_DIR) / "output" / "sessions" / SID
    sdf = sess_dir / "session_data.json"
    data = json.loads(sdf.read_text(encoding="utf-8"))
    url = data.get("url")
    if not url:
        raise RuntimeError("Session tidak punya URL sumber.")

    debug_log(f"[progress] Refind start (overall: 0.0%)", flush=True)
    debug_log(f"[refind] URL={url} num_clips={num}", flush=True)
    workdir = sess_dir / "_refind_tmp"
    workdir.mkdir(parents=True, exist_ok=True)
    sd = core.find_highlights_only(url, num, session_dir=workdir, progress_callback=_progress_cb)
    highlights = sd.get("highlights") or []
    if not highlights:
        raise RuntimeError("AI tidak menemukan highlight dari video ini.")
    highlights.sort(key=lambda h: h.get("virality_score", 0) or 0, reverse=True)

    try:
        dst_dir = sess_dir / "_temp"
        if not list(dst_dir.glob("source.*.srt")):
            cands = sorted(workdir.glob("source.*.srt"))
            if cands:
                dst_dir.mkdir(parents=True, exist_ok=True)
                shutil.copy2(cands[0], dst_dir / cands[0].name)
    except Exception:
        pass
    try:
        shutil.rmtree(workdir)
    except Exception:
        pass
    try:
        from utils.helpers import extract_video_id
        vid = extract_video_id(url)
        if vid and vid != SID:
            stray = Path(APP_DIR) / "output" / "sessions" / vid
            if stray.is_dir() and stray.resolve() != sess_dir.resolve():
                sdf2 = stray / "session_data.json"
                if sdf2.exists() and json.loads(sdf2.read_text(encoding="utf-8")).get("url") == url:
                    if not (stray / "campaign_brief.json").exists():
                        clips = stray / "clips"
                        if not (clips.is_dir() and any(clips.iterdir())):
                            shutil.rmtree(stray)
                            debug_log(f"[refind] folder ganda {vid} dihapus.", flush=True)
    except Exception as e:
        debug_log(f"[refind] cleanup stray gagal: {e}", flush=True)
    data["highlights"] = highlights
    data["status"] = "highlights_ready"
    data["video_info"] = sd.get("video_info") or data.get("video_info") or data.get("video_info")
    sdf.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    debug_log(f"[refind] {len(highlights)} highlight tersimpan.", flush=True)
    debug_log(f"[progress] Refind complete {len(highlights)} highlights (overall: 100.0%)", flush=True)
    write_json(RESULT_FILE, {"ok": True, "count": len(highlights)})


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception:
        traceback.print_exc()
        try:
            write_json(RESULT_FILE, {"ok": False, "error": traceback.format_exc()[-1500:]})
        except Exception:
            pass
        sys.exit(1)
