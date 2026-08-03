import os, sys, zipfile, tempfile, ctypes, winreg, struct, asyncio
from pathlib import Path
from typing import Optional, Dict, Any

import flet as ft
import flet_audio as fta
from info.info_reader import get_audio_info

# ============================================================================
#  加载 flet_client
# ============================================================================

def get_flet_client_path():
    d = os.path.dirname(os.path.abspath(__file__))
    lp = os.path.join(d, 'flet_client')
    if os.path.exists(lp) and os.path.isdir(lp):
        return lp
    zp = os.path.join(d, 'flet_client.zip')
    with zipfile.ZipFile(zp, 'r') as zf:
        zf.extractall(d)
    os.remove(zp)
    return lp

flet_client_path = get_flet_client_path()
os.environ['FLET_VIEW_PATH'] = flet_client_path
sys.path.insert(0, flet_client_path)

# ============================================================================
#  常量
# ============================================================================

APP_NAME, PROG_ID = "Melux", "Melux.File"
SUPPORTED_EXTS = ['.mp3', '.wav', '.flac', '.ogg', '.m4a', '.wma']
UNSUPPORTED_EXTS = ['.dsf', '.dff', '.dsd', '.sacd', '.iso']
ALL_AUDIO_EXTS = SUPPORTED_EXTS + UNSUPPORTED_EXTS
QUALITY_COLORS = {'Hi-Res': 'yellow', 'SQ': 'purple', 'HQ': 'green'}
INACTIVE_COLOR_DARK, INACTIVE_COLOR_LIGHT = '#3B4858', '#D7E3F7'

# ============================================================================
#  工具函数
# ============================================================================

def rp(p): return str(Path(sys._MEIPASS) / p) if getattr(sys, 'frozen', False) else str(Path(__file__).parent / p)
def ap(): return os.path.abspath(sys.argv[0])

def get_accent():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows\DWM') as k:
            c = winreg.QueryValueEx(k, 'AccentColor')[0]
            if isinstance(c, int):
                h = hex(c)[2:].zfill(8)
                return f'#{h[6:8]}{h[4:6]}{h[2:4]}'
            return c
    except: return '#0078d4'

def get_theme():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows\CurrentVersion\Themes\Personalize') as k:
            return 'dark' if winreg.QueryValueEx(k, 'AppsUseLightTheme')[0] == 0 else 'light'
    except: return 'light'

def get_inactive(): return INACTIVE_COLOR_DARK if get_theme() == 'dark' else INACTIVE_COLOR_LIGHT

def check_assoc():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Classes\.mp3') as k:
            if winreg.QueryValue(k, '') != PROG_ID: return False
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, f'Software\\Classes\\{PROG_ID}\\shell\\open\\command') as k:
            return ap() in winreg.QueryValue(k, '')
    except: return False

def reg_assoc():
    app = ap()
    try:
        for ext in SUPPORTED_EXTS:
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, f'Software\\Classes\\{ext}') as k:
                winreg.SetValue(k, '', winreg.REG_SZ, PROG_ID)
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, f'Software\\Classes\\{PROG_ID}') as k:
                winreg.SetValue(k, '', winreg.REG_SZ, f'{APP_NAME} 音乐文件')
                with winreg.CreateKey(k, 'shell\\open\\command') as ck:
                    winreg.SetValue(ck, '', winreg.REG_SZ, f'"{app}" "%1"')
        ctypes.windll.shell32.SHChangeNotify(0x08000000, 0x0000, None, None)
        return True
    except: return False

def is_audio(f): return any(f.lower().endswith(e) for e in ALL_AUDIO_EXTS)

def extract_zip(p):
    try:
        with zipfile.ZipFile(p, 'r') as zf:
            files = [f for f in zf.namelist() if is_audio(f)]
            if not files: return None
            tf = Path(tempfile.gettempdir()) / Path(files[0]).name
            with zf.open(files[0]) as src, open(tf, 'wb') as dst:
                dst.write(src.read())
            return str(tf)
    except: return None

def parse_dur(s):
    if not s: return 0
    parts = s.split(':')
    return sum(int(x) * 60 ** i for i, x in enumerate(reversed(parts)))

def is_float_wav(p):
    try:
        with open(p, 'rb') as f:
            if f.read(4) != b'RIFF': return False
            f.read(4)
            if f.read(4) != b'WAVE': return False
            while True:
                cid = f.read(4)
                if len(cid) < 4: break
                cs = struct.unpack('<I', f.read(4))[0]
                if cid == b'fmt ':
                    return struct.unpack('<H', f.read(2))[0] == 3
                f.seek(cs, 1)
            return False
    except: return False

def qcolor(q): return QUALITY_COLORS.get(q, 'white')
def qlabel(q): return {'Hi-Res':'Hi-Res 高解析度','SQ':'SQ 无损品质','HQ':'HQ 高品质'}.get(q, q)
def fmt_time(s): return f"{s // 60}:{s % 60:02d}"

if not check_assoc(): reg_assoc()

# ============================================================================
#  解析参数
# ============================================================================

file_path = sys.argv[1].strip('"').strip() if len(sys.argv) > 1 else ""
if file_path and file_path.lower().endswith('.zip'):
    extracted = extract_zip(file_path)
    file_path = extracted or ""

info = get_audio_info(file_path) if file_path else {}
total_sec = parse_dur(info.get('duration', '')) if file_path else 0

is_unplayable = False
reason = ""
if file_path:
    if any(file_path.lower().endswith(e) for e in UNSUPPORTED_EXTS):
        is_unplayable, reason = True, "⚠️ 不支持的音频格式"
    elif file_path.lower().endswith('.wav') and is_float_wav(file_path):
        is_unplayable, reason = True, "⚠️ 不支持的 Float 编码"
if is_unplayable: total_sec = 0

# ============================================================================
#  主界面
# ============================================================================

async def main(p: ft.Page):
    p.title = "Melux"
    p.window.width = p.window.height = 480
    p.padding = 15
    p.window.resizable = p.window.maximizable = False
    p.update()
    ip = rp("assets/icon.ico")
    if os.path.exists(ip): p.window.icon = ip
    await p.window.center()

    if not file_path:
        p.add(ft.Row([
            ft.Container(expand=True),
            ft.Column(horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=0, controls=[
                ft.Container(height=50),
                ft.Icon(ft.Icons.MUSIC_NOTE, size=80, color=ft.Colors.GREY_400),
                ft.Container(height=20),
                ft.Text("拖拽音乐文件到程序", size=20, weight=ft.FontWeight.BOLD),
                ft.Container(height=10),
                ft.Text("或双击已关联的音乐文件", size=14, color=ft.Colors.GREY_600),
                ft.Container(height=10),
                ft.Text("首次运行已自动注册文件关联", size=12, color=ft.Colors.GREY_500),
            ]),
            ft.Container(expand=True)
        ]))
        p.update()
        return

    accent = get_accent()
    inactive = get_inactive()

    def build_info_rows(data):
        fields = [("标题",'title'),("歌手",'artist'),("专辑",'album'),("时长",'duration'),
                  ("格式",'format'),("位深",'bit_depth'),("声道",'channels'),("位置",'location'),
                  ("采样率",'sample_rate'),("比特率",'bitrate'),("发行年份",'year'),
                  ("文件大小",'file_size'),("音质分级",'quality')]
        rows = []
        for label, key in fields:
            v = data.get(key, '')
            c = qcolor(v) if key == 'quality' else None
            dv = qlabel(v) if key == 'quality' else v
            rows.append(ft.Row([
                ft.Text(label, size=15, weight=ft.FontWeight.BOLD),
                ft.Container(expand=True),
                ft.Text(dv, size=15, weight=ft.FontWeight.BOLD, color=c,
                       width=200, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS, text_align=ft.TextAlign.RIGHT)
            ]))
        return rows

    def build_cover():
        cover = ft.Image(src=info.get('cover'), fit=ft.BoxFit.FILL) if info.get('cover') else ft.Icon(ft.Icons.MUSIC_NOTE, size=80, color=ft.Colors.GREY_400)
        qt = reason if is_unplayable else info.get('quality', '')
        qc = ft.Colors.RED_400 if is_unplayable else qcolor(info.get('quality', ''))
        return [
            ft.Container(height=15),
            ft.Container(expand=True, height=220, width=220, border_radius=15, content=cover),
            ft.Container(height=10),
            ft.Text(f"{info.get('title', '')} - {info.get('artist', '')}", width=300, max_lines=1,
                   overflow=ft.TextOverflow.ELLIPSIS, text_align=ft.TextAlign.CENTER, size=18, weight=ft.FontWeight.BOLD),
            ft.Container(height=5),
            ft.Text(f"{info.get('sample_rate', '')}  {info.get('bit_depth', '')}  {info.get('bitrate', '')}",
                   size=13, weight=ft.FontWeight.BOLD),
            ft.Container(height=5),
            ft.Text(qt, size=13, weight=ft.FontWeight.BOLD, color=qc, text_align=ft.TextAlign.CENTER),
        ]

    cover_text, info_text = ft.Text("封面", color=accent), ft.Text("信息", color=accent)

    def change_label(e):
        home.controls[:] = [ft.CupertinoSlidingSegmentedButton(selected_index=e.control.selected_index, controls=[cover_text, info_text], on_change=change_label)]
        home.controls.extend(build_cover() if e.control.selected_index == 0 else [
            ft.ListView(width=400, expand=True, padding=15, height=320, spacing=10, controls=build_info_rows(info))
        ])
        home.update()

    # === 滑块 ===
    is_dragging = False
    play_state, is_paused = 1, False
    th, sh = 20, 30
    lm, rm = 0, 20

    slider_stack = ft.Stack(expand=True, height=sh, clip_behavior=ft.ClipBehavior.NONE, controls=[])

    def get_cw():
        return slider_stack.width if hasattr(slider_stack, 'width') and slider_stack.width else 400

    track_bg = ft.Container(top=sh//2 - th//2, left=lm, width=get_cw() - lm - rm, height=th,
                            border_radius=th//2, bgcolor=inactive)

    slider_stack.controls = [
        track_bg,
        track_active := ft.Container(top=sh//2 - th//2, left=lm, height=th, border_radius=th//2, bgcolor=accent, width=0),
        thumb := ft.Container(width=th, height=th, border_radius=th//2, bgcolor=accent, left=lm, top=sh//2 - th//2,
                             shadow=ft.BoxShadow(spread_radius=1, blur_radius=3, color=ft.Colors.BLACK26)),
        ft.GestureDetector(content=ft.Container(expand=True, height=sh, bgcolor=ft.Colors.TRANSPARENT),
                          on_pan_start=lambda e: on_pan_start(e), on_pan_update=lambda e: on_pan_update(e),
                          on_pan_end=lambda e: on_pan_end(e), on_tap_down=lambda e: on_tap_down(e)),
    ]

    cur_theme = get_theme()
    async def check_theme():
        nonlocal cur_theme
        while True:
            await asyncio.sleep(1)
            try:
                nt = get_theme()
                if nt != cur_theme:
                    cur_theme = nt
                    track_bg.bgcolor = get_inactive()
                    try: track_bg.update()
                    except RuntimeError: pass
            except: pass
    asyncio.create_task(check_theme())

    def get_uw(): return max(0, get_cw() - lm - rm)
    def get_val(x):
        uw = get_uw()
        return max(0.0, min(1.0, (x - lm) / uw)) if uw > 0 else 0

    def update_slider(v):
        v = max(0.0, min(1.0, v))
        uw = get_uw()
        if uw <= 0: return
        track_active.width = v * uw
        try: track_active.update()
        except RuntimeError: pass
        max_l = lm + uw - th
        pos = v * (uw - th) + lm + th/2
        thumb.left = min(pos - th/2, max_l)
        try: thumb.update()
        except RuntimeError: pass

    def on_pan_start(e):
        nonlocal is_dragging
        is_dragging = True
        if hasattr(e, 'local_position'): update_slider(get_val(e.local_position.x))

    def on_pan_update(e):
        if is_dragging and hasattr(e, 'local_delta'):
            update_slider(get_val(thumb.left + th/2 + e.local_delta.x))

    def on_pan_end(e):
        nonlocal is_dragging, is_paused, play_state
        is_dragging = False
        if total_sec > 0 and not is_unplayable:
            v = get_val(thumb.left + th/2)
            asyncio.create_task(audio.seek(int(v * total_sec * 1000)))
            if is_paused:
                asyncio.create_task(audio.resume())
                is_paused, play_state = False, 1
                playbutton.icon, playbutton.icon_color = ft.Icons.PAUSE, accent
                playbutton.update()
            elif play_state == 0 and not is_paused:
                asyncio.create_task(audio.play())
                play_state = 1
                playbutton.icon, playbutton.icon_color = ft.Icons.PAUSE, accent
                playbutton.update()

    def on_tap_down(e):
        nonlocal is_paused, play_state
        if hasattr(e, 'local_position'):
            v = get_val(e.local_position.x)
            update_slider(v)
            if total_sec > 0 and not is_unplayable:
                asyncio.create_task(audio.seek(int(v * total_sec * 1000)))
                if is_paused:
                    asyncio.create_task(audio.resume())
                    is_paused, play_state = False, 1
                    playbutton.icon, playbutton.icon_color = ft.Icons.PAUSE, accent
                    playbutton.update()
                elif play_state == 0 and not is_paused:
                    asyncio.create_task(audio.play())
                    play_state = 1
                    playbutton.icon, playbutton.icon_color = ft.Icons.PAUSE, accent
                    playbutton.update()

    def update_bar(e):
        if total_sec > 0 and not is_dragging:
            prog = min(1.0, e.position / (total_sec * 1000))
            uw = get_uw()
            if uw <= 0: return
            try:
                track_active.width = prog * uw
                track_active.update()
                max_l = lm + uw - th
                pos = prog * (uw - th) + lm + th/2
                thumb.left = min(pos - th/2, max_l)
                thumb.update()
            except RuntimeError: pass

    # === 播放控制 ===
    async def play(e):
        nonlocal play_state, is_paused
        if is_unplayable: return
        if playbutton.icon == ft.Icons.PLAY_ARROW:
            playbutton.icon, playbutton.icon_color = ft.Icons.PAUSE, accent
            playbutton.update()
            if play_state == 0 and not is_paused:
                await audio.play(); play_state = 1
            else:
                await audio.resume(); play_state, is_paused = 1, False
        else:
            playbutton.icon, playbutton.icon_color = ft.Icons.PLAY_ARROW, accent
            playbutton.update()
            await audio.pause(); is_paused = True

    async def state_change(e):
        nonlocal play_state, is_paused
        if e.state == fta.AudioState.COMPLETED:
            play_state, is_paused = 0, False
            try:
                track_active.width, thumb.left = 0, lm
                track_active.update(), thumb.update()
            except RuntimeError: pass
            playbutton.icon, playbutton.icon_color = ft.Icons.PLAY_ARROW, accent
            playbutton.update()
        elif e.state == fta.AudioState.PLAYING:
            play_state, is_paused = 1, False
        elif e.state == fta.AudioState.PAUSED:
            is_paused = True

    audio = fta.Audio(src=file_path, on_position_change=update_bar, autoplay=not is_unplayable, on_state_change=state_change)
    p.services.append(audio)

    playbutton = ft.IconButton(icon=ft.Icons.PAUSE if not is_unplayable else ft.Icons.PLAY_ARROW,
                              icon_size=23, on_click=play, icon_color=accent)

    p.bottom_appbar = ft.BottomAppBar(bgcolor=p.bgcolor, height=60, padding=10,
        content=ft.Row(spacing=10, controls=[playbutton, slider_stack, ft.Container(width=10)]))

    home = ft.Column(horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=0,
        controls=[ft.CupertinoSlidingSegmentedButton(selected_index=0, controls=[cover_text, info_text], on_change=change_label)] + build_cover())

    p.add(ft.Row([ft.Container(expand=True), home, ft.Container(expand=True)]))
    p.update()

ft.run(main)