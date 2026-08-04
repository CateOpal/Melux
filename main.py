import os, sys, zipfile, tempfile, ctypes, winreg, struct, asyncio
from pathlib import Path
from collections import Counter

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
INACTIVE_COLOR_DARK, INACTIVE_COLOR_LIGHT = '#3B4858', '#D7E3F7'

QUALITY_COLORS_BASE = {
    'Hi-Res': '#FFD700',
    'SQ': '#9B59B6',
    'HQ': '#2ECC71'
}

def get_quality_color(q, is_dark_theme):
    if q == 'Hi-Res':
        return '#FFD700' if is_dark_theme else '#B8860B'
    return QUALITY_COLORS_BASE.get(q, 'white')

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

def qlabel(q):
    return {'Hi-Res':'Hi-Res 高解析度','SQ':'SQ 无损品质','HQ':'HQ 高品质'}.get(q, q)

# ============================================================================
#  颜色提取功能（使用 PIL，但优化使用）
# ============================================================================

try:
    from PIL import Image
    import io
    import base64
    import colorsys
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

def rgb_to_hsv(r, g, b):
    return colorsys.rgb_to_hsv(r/255.0, g/255.0, b/255.0)

def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

def rgb_to_hex(rgb):
    return f'#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}'

def extract_dominant_color_from_image(image_data, is_dark_theme):
    try:
        img = Image.open(io.BytesIO(image_data))
        img.thumbnail((100, 100))  # 缩略图减小到100x100加速
        img = img.convert('RGB')
        
        try:
            pixels = list(img.get_flattened_data())
        except AttributeError:
            pixels = list(img.getdata())
        
        color_count = Counter(pixels)
        top_colors = color_count.most_common(50)
        
        suitable_colors = []
        total_pixels = len(pixels)
        
        for (r, g, b), count in top_colors:
            h, s, v = rgb_to_hsv(r, g, b)
            
            if s < 0.05 or v < 0.15 or v > 0.95:
                continue
            
            if is_dark_theme and v > 0.4:
                score = v * 10 + s * 3 + (count / total_pixels) * 100
                suitable_colors.append(((r, g, b), score))
            elif not is_dark_theme and v < 0.75:
                score = (1 - v) * 10 + s * 3 + (count / total_pixels) * 100
                suitable_colors.append(((r, g, b), score))
        
        if not suitable_colors:
            for (r, g, b), count in top_colors:
                h, s, v = rgb_to_hsv(r, g, b)
                if s > 0.02 and v > 0.1 and v < 0.95:
                    if is_dark_theme:
                        score = v * 10 + count / total_pixels * 100
                    else:
                        score = (1 - v) * 10 + count / total_pixels * 100
                    suitable_colors.append(((r, g, b), score))
        
        if not suitable_colors:
            brightest = max(top_colors[:20], key=lambda x: rgb_to_hsv(x[0][0], x[0][1], x[0][2])[2])
            return rgb_to_hex(brightest[0])
        
        suitable_colors.sort(key=lambda x: x[1], reverse=True)
        top_suitable = suitable_colors[:5]
        
        total_score = sum(score for _, score in top_suitable)
        weighted_r = weighted_g = weighted_b = 0
        for (r, g, b), score in top_suitable:
            weight = score / total_score
            weighted_r += r * weight
            weighted_g += g * weight
            weighted_b += b * weight
        
        return rgb_to_hex((int(weighted_r), int(weighted_g), int(weighted_b)))
    except:
        return None

def adjust_color_for_theme(hex_color, is_dark_theme):
    r, g, b = hex_to_rgb(hex_color)
    h, s, v = rgb_to_hsv(r, g, b)
    
    if is_dark_theme:
        if v < 0.5:
            v = 0.6
        elif v < 0.6:
            v = v * 1.3
    else:
        if v > 0.7:
            v = 0.6
        elif v > 0.6:
            v = v * 0.8
    
    r, g, b = [int(x * 255) for x in colorsys.hsv_to_rgb(h, s, v)]
    return rgb_to_hex((r, g, b))

def get_accent_color_from_info(info, is_dark_theme):
    if not info or not PIL_AVAILABLE:
        return get_accent()
    
    cover = info.get('cover')
    if not cover:
        return get_accent()
    
    try:
        if isinstance(cover, str):
            if cover.startswith('data:image'):
                cover = cover.split(',')[1]
            image_data = base64.b64decode(cover)
        elif isinstance(cover, bytes):
            image_data = cover
        else:
            return get_accent()
    except:
        return get_accent()
    
    dominant_color = extract_dominant_color_from_image(image_data, is_dark_theme)
    if dominant_color:
        return adjust_color_for_theme(dominant_color, is_dark_theme)
    
    return get_accent()

# ============================================================================
#  解析参数
# ============================================================================

if not check_assoc(): reg_assoc()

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

    is_dark_theme = get_theme() == 'dark'
    current_accent = get_accent_color_from_info(info, is_dark_theme)
    current_inactive = get_inactive()

    def get_quality_color_by_theme(q):
        return get_quality_color(q, is_dark_theme)

    def build_info_rows(data):
        fields = [("标题",'title'),("歌手",'artist'),("专辑",'album'),("时长",'duration'),
                  ("格式",'format'),("位深",'bit_depth'),("声道",'channels'),("位置",'location'),
                  ("采样率",'sample_rate'),("比特率",'bitrate'),("发行年份",'year'),
                  ("文件大小",'file_size'),("音质分级",'quality')]
        rows = []
        for label, key in fields:
            v = data.get(key, '')
            c = get_quality_color_by_theme(v) if key == 'quality' else None
            dv = qlabel(v) if key == 'quality' else v
            rows.append(ft.Row([
                ft.Text(label, size=15, weight=ft.FontWeight.BOLD),
                ft.Container(expand=True),
                ft.Text(dv, size=15, weight=ft.FontWeight.BOLD, color=c,
                       width=200, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS, text_align=ft.TextAlign.RIGHT)
            ]))
        return rows

    def build_cover():
        cover_data = info.get('cover')
        if cover_data:
            if isinstance(cover_data, str) and not cover_data.startswith('data:image'):
                cover_data = f"data:image/jpeg;base64,{cover_data}"
            cover = ft.Image(src=cover_data, fit=ft.BoxFit.FILL)
        else:
            cover = ft.Icon(ft.Icons.MUSIC_NOTE, size=80, color=ft.Colors.GREY_400)
        
        qt = reason if is_unplayable else info.get('quality', '')
        qc = ft.Colors.RED_400 if is_unplayable else get_quality_color_by_theme(qt)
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

    cover_text, info_text = ft.Text("封面", color=current_accent), ft.Text("信息", color=current_accent)

    def change_label(e):
        home.controls[:] = [ft.CupertinoSlidingSegmentedButton(selected_index=e.control.selected_index, controls=[cover_text, info_text], on_change=change_label)]
        home.controls.extend(build_cover() if e.control.selected_index == 0 else [
            ft.ListView(width=400, expand=True, padding=15, height=320, spacing=10, controls=build_info_rows(info))
        ])
        home.update()

    # === 进度条 ===
    play_state, is_paused = 1, False
    th, sh = 20, 30
    lm, rm = 10, 0

    slider_stack = ft.Stack(expand=True, height=sh, clip_behavior=ft.ClipBehavior.NONE, controls=[])

    def get_cw():
        return slider_stack.width if hasattr(slider_stack, 'width') and slider_stack.width else 400

    track_bg = ft.Container(top=sh//2 - th//2, left=lm, width=get_cw() - lm - rm, height=th,
                            border_radius=th//2, bgcolor=current_inactive)

    slider_stack.controls = [
        track_bg,
        track_active := ft.Container(top=sh//2 - th//2, left=lm, height=th, border_radius=th//2, bgcolor=current_accent, width=0),
        ft.GestureDetector(content=ft.Container(expand=True, height=sh, bgcolor=ft.Colors.TRANSPARENT),
                          on_tap_down=lambda e: on_tap_down(e)),
    ]

    def update_ui_colors(new_accent, new_inactive):
        nonlocal current_accent, current_inactive, is_dark_theme
        current_accent = new_accent
        current_inactive = new_inactive
        
        # 更新播放按钮
        playbutton.icon_color = new_accent
        try: playbutton.update()
        except: pass
        
        # 更新标签
        cover_text.color = new_accent
        info_text.color = new_accent
        try:
            cover_text.update()
            info_text.update()
        except: pass
        
        # 更新进度条 - 关键修复
        track_bg.bgcolor = new_inactive
        track_active.bgcolor = new_accent
        try:
            track_bg.update()
            track_active.update()
        except: pass
        
        # 更新主题状态
        is_dark_theme = get_theme() == 'dark'
        
        # 更新封面页的 Hi-Res 标签
        try:
            if len(home.controls) > 1:
                selected = home.controls[0].selected_index if hasattr(home.controls[0], 'selected_index') else 0
                home.controls[:] = [home.controls[0]]
                home.controls.extend(build_cover() if selected == 0 else [
                    ft.ListView(width=400, expand=True, padding=15, height=320, spacing=10, controls=build_info_rows(info))
                ])
                home.update()
        except:
            pass

    # 主题监控 - 用单独的线程检查主题变化
    cur_theme = get_theme()
    async def check_theme():
        nonlocal cur_theme
        while True:
            await asyncio.sleep(1)
            try:
                nt = get_theme()
                if nt != cur_theme:
                    cur_theme = nt
                    is_dark = nt == 'dark'
                    new_accent = get_accent_color_from_info(info, is_dark)
                    update_ui_colors(new_accent, get_inactive())
            except:
                pass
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
        except: pass

    def on_tap_down(e):
        nonlocal is_paused, play_state
        if hasattr(e, 'local_position') and total_sec > 0 and not is_unplayable:
            x = e.local_position.x
            v = get_val(x)
            update_slider(v)
            
            target_ms = int(v * total_sec * 1000)
            asyncio.create_task(audio.seek(target_ms))
            
            if is_paused:
                asyncio.create_task(audio.resume())
                is_paused, play_state = False, 1
                playbutton.icon, playbutton.icon_color = ft.Icons.PAUSE, current_accent
                playbutton.update()
            elif play_state == 0 and not is_paused:
                asyncio.create_task(audio.play())
                play_state = 1
                playbutton.icon, playbutton.icon_color = ft.Icons.PAUSE, current_accent
                playbutton.update()

    def update_bar(e):
        if total_sec > 0:
            prog = min(1.0, e.position / (total_sec * 1000))
            uw = get_uw()
            if uw <= 0: return
            try:
                track_active.width = prog * uw
                track_active.update()
            except: pass

    # === 播放控制 ===
    async def play(e):
        nonlocal play_state, is_paused
        if is_unplayable: return
        if playbutton.icon == ft.Icons.PLAY_ARROW:
            playbutton.icon, playbutton.icon_color = ft.Icons.PAUSE, current_accent
            playbutton.update()
            if play_state == 0 and not is_paused:
                await audio.play(); play_state = 1
            else:
                await audio.resume(); play_state, is_paused = 1, False
        else:
            playbutton.icon, playbutton.icon_color = ft.Icons.PLAY_ARROW, current_accent
            playbutton.update()
            await audio.pause(); is_paused = True

    async def state_change(e):
        nonlocal play_state, is_paused
        if e.state == fta.AudioState.COMPLETED:
            play_state, is_paused = 0, False
            try:
                track_active.width = 0
                track_active.update()
            except: pass
            playbutton.icon, playbutton.icon_color = ft.Icons.PLAY_ARROW, current_accent
            playbutton.update()
        elif e.state == fta.AudioState.PLAYING:
            play_state, is_paused = 1, False
        elif e.state == fta.AudioState.PAUSED:
            is_paused = True

    audio = fta.Audio(src=file_path, on_position_change=update_bar, autoplay=not is_unplayable, on_state_change=state_change)
    p.services.append(audio)

    playbutton = ft.IconButton(icon=ft.Icons.PAUSE if not is_unplayable else ft.Icons.PLAY_ARROW,
                              icon_size=23, on_click=play, icon_color=current_accent)

    p.bottom_appbar = ft.BottomAppBar(bgcolor=p.bgcolor, height=60, padding=5,
        content=ft.Row(spacing=0, controls=[playbutton, slider_stack, ft.Container(width=0)]))

    home = ft.Column(horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=0,
        controls=[ft.CupertinoSlidingSegmentedButton(selected_index=0, controls=[cover_text, info_text], on_change=change_label)] + build_cover())

    p.add(ft.Row([ft.Container(expand=True), home, ft.Container(expand=True)]))
    p.update()

ft.run(main)