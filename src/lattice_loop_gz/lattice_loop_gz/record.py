"""Video and stills of a run, from a chase camera on the vehicle.

    python3 -m lattice_loop_gz.record RUN_DIR [--worlds-dir DIR] [--name NAME] [--color terrain|rho|tilt]
        [--ssp JSON] [--gui] [--src-worlds DIR]

RUN_DIR is a run of a sweep (it has sweep_run.json). The run is operated again with the same
parameters, lock-stepped, so it repeats the sweep's run, in a recording world: the same collision
heightmap plus a visual mesh of the area of the run (visual_world.py; default
worlds_vis/<run name>/, made here from the run's driven path, start and goal plus 30 m). The box
vehicle carries a camera 6 m behind it (chase_camera:=true); Gazebo renders it at 25 Hz of sim
time, so the frames are on sim time and do not depend on the screen. Each frame gets a caption
(route, parameters, sim time); the last frame is held for 3 s with the outcome.

Output: results/recordings/<NAME>/ with the run (run.npz, summary.json, metrics.json, run.png),
frames/*.jpg, still_start.jpg, still_middle.jpg, still_end.jpg, and video.mp4 when ffmpeg is on
this computer. In the distrobox container (no ffmpeg) scripts/record_host.sh operates this module
and encodes the video on the host.

--ssp: ssp settings (dotted keys) that replace or add to the run's, e.g. {"tilt.enabled": true}: the
run is then not a repeat of the sweep's run. The default name gets the suffix of the keys
(desktop_rec_<run>_tilt1).

--src-worlds: the folder of the source world of a new recording world (default worlds/). Use a folder
with a collision-only world (collision_world.py, make_worlds.sh with VISUAL=0) when the world of
the run has a large visual mesh: the recording world copies the source world's files, and Gazebo
renders its mesh.

--gui also opens a Gazebo window on the run, and after the run draws the driven path and saves
an overview screenshot of the route (gui/*.png).
"""

from __future__ import annotations

import argparse
import json
import os
import queue
import shutil
import signal
import subprocess
import threading
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from lattice_loop.maps import ROOT, load_config

from .sweep import RUN_LOOP, launch_args
from .worlds import mu_tag

OUT = ROOT / 'results' / 'recordings'
FPS = 25


def gz_service(service: str, reqtype: str, req: str, reptype: str = 'gz.msgs.Boolean', timeout_ms: int = 3000,
               env=None) -> str:
    r = subprocess.run(['gz', 'service', '-s', service, '--reqtype', reqtype, '--reptype', reptype,
                        '--timeout', str(timeout_ms), '--req', req], env=env, capture_output=True, text=True)
    return (r.stdout + r.stderr).strip()


def wait_for(cond, timeout_s: float, step: float = 0.5) -> bool:
    t = time.time()
    while time.time() - t < timeout_s:
        if cond():
            return True
        time.sleep(step)
    return False


def font(size: int):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/TTF/DejaVuSans.ttf'):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def caption_text(sr: dict) -> str:
    p = sr['params']

    def onoff(v):
        return 'on' if v else 'off'

    parts = [sr['route'], f"μ {p.get('mu', 0.7)}"]
    if 'costfield.risk_lambda' in p:
        parts.append(f"λ {p['costfield.risk_lambda']}")
    if 'costfield.geometric_check' in p:
        parts.append(f"geometric check {onoff(p['costfield.geometric_check'])}")
    if 'costfield.dynamic_check' in p:
        parts.append(f"dynamic check {onoff(p['costfield.dynamic_check'])}")
    if 'vehicle.speed_kmh' in p:
        parts.append(f"{p['vehicle.speed_kmh']} km/h")
    if 'planner.allow_reverse' in p:
        parts.append(f"reverse {onoff(p['planner.allow_reverse'])}")
    if 'window_m' in p:
        parts.append(f"window {p['window_m']} m")
    if p.get('tilt.enabled'):
        parts.append(f"tilt check on (λt {p.get('tilt.risk_lambda', 0.5)})")
    elif 'tilt.enabled' in p:
        parts.append("tilt check off")
    return '  ·  '.join(str(x) for x in parts)


class FrameWriter:
    """Receives gz.msgs.Image on /chase_cam and writes captioned JPEG frames in a worker thread."""

    def __init__(self, out: Path, caption: str):
        self.dir = out / 'frames'
        self.dir.mkdir(parents=True, exist_ok=True)
        self.caption = caption
        self.q: queue.Queue = queue.Queue(maxsize=400)
        self.n = 0
        self.last = None
        self.t0 = None
        self.last_t = None
        self.stamps: list[float] = []          # sim time of each frame (frames.json), for overlay.py
        self.dropped = 0
        self.f_big, self.f_small = font(30), font(22)
        self.worker = threading.Thread(target=self.run, daemon=True)
        self.worker.start()

    def on_image(self, msg) -> None:
        t = msg.header.stamp.sec + msg.header.stamp.nsec * 1e-9
        if self.last_t is not None and t <= self.last_t:     # Gazebo paused: the same sim time again
            return
        self.last_t = t
        try:
            self.q.put((t, msg.width, msg.height, bytes(msg.data)), timeout=5.0)
        except queue.Full:
            self.dropped += 1

    def draw(self, img: Image.Image, t: float | None, banner: str | None = None) -> Image.Image:
        d = ImageDraw.Draw(img, 'RGBA')
        w, h = img.size
        d.rectangle([0, 0, w, 44], fill=(15, 22, 26, 170))
        d.text((14, 9), self.caption, font=self.f_small, fill=(235, 240, 242, 255))
        if t is not None:
            d.rectangle([w - 170, h - 52, w, h], fill=(15, 22, 26, 170))
            d.text((w - 158, h - 44), f't = {t:5.1f} s', font=self.f_big, fill=(235, 240, 242, 255))
        if banner:
            d.rectangle([0, h // 2 - 50, w, h // 2 + 50], fill=(15, 22, 26, 190))
            tw = d.textlength(banner, font=self.f_big)
            d.text(((w - tw) / 2, h // 2 - 18), banner, font=self.f_big, fill=(255, 255, 255, 255))
        return img

    def run(self) -> None:
        while True:
            item = self.q.get()
            if item is None:
                return
            t, w, h, data = item
            if self.t0 is None:
                self.t0 = t
            img = Image.frombuffer('RGB', (w, h), data, 'raw', 'RGB', 0, 1).copy()
            self.last = (img.copy(), t - self.t0)
            self.draw(img, t - self.t0).save(self.dir / f'{self.n:06d}.jpg', quality=90)
            self.stamps.append(round(t, 4))
            self.n += 1

    def close(self, banner: str | None) -> None:
        self.q.put(None)
        self.worker.join(timeout=300)
        (self.dir.parent / 'frames.json').write_text(json.dumps({'fps': FPS, 'stamps': self.stamps}))
        if self.last is not None and banner:
            img, t = self.last
            end = self.draw(img, t, banner)
            for _ in range(3 * FPS):
                end.save(self.dir / f'{self.n:06d}.jpg', quality=90)
                self.n += 1


def encode(frames: Path, video: Path) -> bool:
    if not shutil.which('ffmpeg'):
        return False
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', str(frames / '%06d.jpg'),
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', str(video)])
    return video.exists()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('run_dir', type=Path)
    ap.add_argument('--worlds-dir', type=Path, default=None)
    ap.add_argument('--name', default=None)
    ap.add_argument('--color', choices=['terrain', 'rho', 'tilt'], default='terrain', help='visual of a new recording world')
    ap.add_argument('--ssp', default=None, help='ssp settings as JSON with dotted keys, added to the run\'s')
    ap.add_argument('--gui', action='store_true', help='also open a Gazebo window; overview screenshot after the run')
    ap.add_argument('--src-worlds', type=Path, default=ROOT / 'worlds', help='folder of the source world (default worlds/)')
    a = ap.parse_args(argv)
    sr = json.loads((a.run_dir / 'sweep_run.json').read_text())
    name = a.name or ('desktop_rec_' + a.run_dir.name.removeprefix('desktop_'))
    if a.ssp:
        extra = json.loads(a.ssp)
        sr['params'] = {**sr['params'], **extra}
        if not a.name:
            from .sweep import tag
            name += '_' + tag(extra, sorted(extra))
    out = OUT / name
    mu, rocks, args, _ = launch_args(sr['params'])
    sc = load_config(sr['scenario'], mu)['scenario']
    world = f"{sc['map']['dataset']}{'' if rocks else '_norocks'}_mu{mu_tag(mu)}"
    if a.worlds_dir is None:
        a.worlds_dir = ROOT / 'worlds_vis' / a.run_dir.name
    wdir = a.worlds_dir.resolve() / world
    if not (wdir / f'{world}.sdf').exists():
        from . import visual_world
        d0 = np.load(a.run_dir / 'run.npz')
        c0 = [str(c) for c in d0['columns']]
        xs = np.r_[d0['ticks'][:, c0.index('x')], sc['start']['x_m'], sc['goal']['x_m']]
        ys = np.r_[d0['ticks'][:, c0.index('y')], sc['start']['y_m'], sc['goal']['y_m']]
        visual_world.build(a.src_worlds.resolve() / world, a.worlds_dir.resolve(),
                           (xs.min() - 30, ys.min() - 30, xs.max() + 30, ys.max() + 30), 0.2, a.color,
                           sr['scenario'], (1280, 720))
    env = {k: v for k, v in os.environ.items() if k != 'NO_PLOT'}
    env.update(RUNS_DIR=str(OUT), WALL_TIMEOUT=str(int(4 * float(sr['params']['max_sim_time_s']) + 300)),
               RUN_DOMAIN='99', GZ_IP=os.environ.get('GZ_IP', '127.0.0.1'))
    partition = f'loop_{name}'
    gz_env = {**env, 'GZ_PARTITION': partition, 'GZ_SIM_RESOURCE_PATH': str(wdir)}
    if out.exists():                       # an old launch.log would pass the wait below at once
        shutil.rmtree(out)
    # the run; its folder is results/recordings/<name>/ (run_loop.sh makes it)
    run = subprocess.Popen(['bash', str(RUN_LOOP), name, sr['scenario'], str(mu), 'true' if rocks else 'false',
                            *args, f'worlds_dir:={a.worlds_dir.resolve()}', 'chase_camera:=true'],
                           env=env, start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    log = out / 'launch.log'
    gui = None
    writer = None
    try:
        if not wait_for(lambda: log.exists() and 'Entity creation successful' in log.read_text(errors='ignore'), 300):
            raise SystemExit('the vehicle did not appear')
        os.environ['GZ_PARTITION'], os.environ['GZ_IP'] = partition, env['GZ_IP']
        from gz.msgs10.image_pb2 import Image as GzImage
        from gz.transport13 import Node
        writer = FrameWriter(out, caption_text(sr))
        node = Node()
        if not node.subscribe(GzImage, '/chase_cam', writer.on_image):
            raise SystemExit('cannot subscribe to /chase_cam')
        if a.gui:
            gui = subprocess.Popen(['gz', 'sim', '-g', '--gui-config', str(wdir / 'gui.config')], env=gz_env,
                                   start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        while run.poll() is None:
            time.sleep(0.5)
        m = json.loads((out / 'metrics.json').read_text()) if (out / 'metrics.json').exists() else {}
        writer.close(f"{m.get('outcome', '?')}  ·  {m.get('driven_m') or 0:.0f} m driven" if m else None)
        if a.gui and gui is not None and gui.poll() is None:
            d = np.load(out / 'run.npz')
            cols = [str(c) for c in d['columns']]
            T = d['ticks']
            xy, z = T[:, [cols.index('x'), cols.index('y')]][::5], T[:, cols.index('z')][::5] + 0.3
            pts = ' '.join(f'point {{ x: {x:.2f} y: {y:.2f} z: {zz:.2f} }}' for (x, y), zz in zip(xy, z))
            red = 'r: 1 g: 0.1 b: 0.1 a: 1'
            gz_service('/marker', 'gz.msgs.Marker', f'action: ADD_MODIFY ns: "driven" id: 1 type: LINE_STRIP '
                       f'material {{ ambient {{ {red} }} diffuse {{ {red} }} emissive {{ {red} }} }} {pts}',
                       reptype='gz.msgs.Empty', env=gz_env)
            time.sleep(2.0)
            shots = out / 'gui'
            shots.mkdir(exist_ok=True)
            gz_service('/gui/screenshot', 'gz.msgs.StringMsg', f'data: "{shots}"', env=gz_env)
            time.sleep(2.0)
    finally:
        for p in (gui, run):
            if p is not None and p.poll() is None:
                try:
                    os.killpg(p.pid, signal.SIGINT)
                    p.wait(timeout=20)
                except Exception:
                    try:
                        os.killpg(p.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
    frames = sorted((out / 'frames').glob('*.jpg'))
    if frames:
        n = len(frames) - 3 * FPS
        for label, i in (('start', 0), ('middle', max(0, n // 2)), ('end', len(frames) - 1)):
            shutil.copy(frames[i], out / f'still_{label}.jpg')
    video = encode(out / 'frames', out / 'video.mp4') if frames else False
    m = json.loads((out / 'metrics.json').read_text()) if (out / 'metrics.json').exists() else {}
    print(json.dumps({'out': str(out), 'outcome': m.get('outcome'), 'driven_m': m.get('driven_m'),
                      'frames': len(frames), 'dropped': writer.dropped if writer else None, 'video_seconds': round(len(frames) / FPS, 1),
                      'video': str(out / 'video.mp4') if video else 'no ffmpeg here: encode frames/ on the host'}))


if __name__ == '__main__':
    main()
