from pathlib import Path
from mutagen import File
from mutagen.id3 import ID3, APIC
import os
import base64

def get_audio_info(file_path):
    """
    极简音频信息读取函数
    返回字典包含所有需要的字段
    """
    # 初始化默认信息
    info = {
        'title': Path(file_path).stem,
        'artist': '未知歌手',
        'album': '未知专辑',
        'duration': '00:00',
        'format': Path(file_path).suffix[1:].upper(),
        'bit_depth': '未知',
        'channels': '未知',
        'sample_rate': '未知',
        'bitrate': '未知',
        'year': '未知',
        'file_size': '未知',
        'quality': '未知',
        'location': file_path,
        'cover': None
    }
    
    try:
        audio = File(file_path)
        if audio is None:
            return info
        
        # 读取技术信息
        if hasattr(audio, 'info'):
            info_obj = audio.info
            
            if hasattr(info_obj, 'length'):
                length = int(info_obj.length)
                info['duration'] = f"{length//60:02d}:{length%60:02d}"
            
            if hasattr(info_obj, 'sample_rate'):
                sr = info_obj.sample_rate
                info['sample_rate'] = f"{sr//1000} kHz" if sr >= 1000 else f"{sr} Hz"
            
            if hasattr(info_obj, 'channels'):
                ch_map = {1: '单声道', 2: '立体声', 6: '5.1声道', 8: '7.1声道'}
                info['channels'] = ch_map.get(info_obj.channels, f'{info_obj.channels}声道')
            
            if hasattr(info_obj, 'bits_per_sample'):
                info['bit_depth'] = f"{info_obj.bits_per_sample} bit"
            
            if hasattr(info_obj, 'bitrate') and info_obj.bitrate:
                info['bitrate'] = f"{info_obj.bitrate // 1000} kbps"
        
        # 读取标签
        if hasattr(audio, 'tags'):
            tags = audio.tags
            tag_map = {
                'title': ['title', 'TIT2'],
                'artist': ['artist', 'TPE1'],
                'album': ['album', 'TALB'],
                'year': ['date', 'year', 'TYER', 'TDRC']
            }
            for key, tag_names in tag_map.items():
                for tag_name in tag_names:
                    if tag_name in tags:
                        val = tags[tag_name]
                        if isinstance(val, list):
                            val = val[0] if val else ''
                        if val:
                            info[key] = str(val).strip()
                            break
        
        # MP3特殊处理
        if file_path.lower().endswith('.mp3'):
            try:
                # ★★★ 局部导入，只在使用时加载 ★★★
                from mutagen.easyid3 import EasyID3
                easy = EasyID3(file_path)
                if 'title' in easy:
                    info['title'] = str(easy['title'][0])
                if 'artist' in easy:
                    info['artist'] = str(easy['artist'][0])
                if 'album' in easy:
                    info['album'] = str(easy['album'][0])
                if 'date' in easy:
                    info['year'] = str(easy['date'][0])[:4]
            except:
                pass
        
        # 获取封面并转为Base64
        cover_bytes = get_album_cover(file_path)
        if cover_bytes:
            info['cover'] = base64.b64encode(cover_bytes).decode('utf-8')
        
        # 文件大小
        size = os.path.getsize(file_path)
        info['file_size'] = f"{size/1024:.1f} KB" if size < 1024*1024 else f"{size/(1024*1024):.1f} MB"
        
        # 音质分级
        bitrate_val = 0
        sample_rate_val = 0
        bit_depth_val = 0
        
        if info['bitrate'] != '未知':
            try:
                bitrate_val = int(info['bitrate'].split()[0])
            except:
                pass
        
        if info['sample_rate'] != '未知':
            try:
                if 'kHz' in info['sample_rate']:
                    sample_rate_val = int(float(info['sample_rate'].split()[0]) * 1000)
                elif 'Hz' in info['sample_rate']:
                    sample_rate_val = int(info['sample_rate'].split()[0])
            except:
                pass
        
        if info['bit_depth'] != '未知':
            try:
                bit_depth_val = int(info['bit_depth'].split()[0])
            except:
                pass
        
        # 判断音质
        if sample_rate_val >= 96000 and bit_depth_val >= 24:
            info['quality'] = 'Hi-Res'
        elif sample_rate_val >= 48000 and bit_depth_val >= 24:
            info['quality'] = 'SQ'
        elif (sample_rate_val >= 44100 and bit_depth_val >= 16) or bitrate_val >= 320:
            info['quality'] = 'HQ'
        elif sample_rate_val >= 44100 and bit_depth_val >= 16:
            info['quality'] = '标准品质'
        elif sample_rate_val > 0 or bit_depth_val > 0:
            info['quality'] = '普通品质'
        else:
            info['quality'] = '未知品质'
    
    except:
        pass
    
    return info


def get_album_cover(file_path):
    """获取封面二进制数据"""
    try:
        if file_path.lower().endswith('.mp3'):
            try:
                from mutagen.mp3 import MP3
                audio = MP3(file_path, ID3=ID3)
                if hasattr(audio, 'tags'):
                    for tag in audio.tags.values():
                        if isinstance(tag, APIC):
                            return tag.data
            except:
                pass
        
        elif file_path.lower().endswith('.flac'):
            try:
                from mutagen.flac import FLAC
                audio = FLAC(file_path)
                if audio.pictures:
                    return audio.pictures[0].data
            except:
                pass
        
        elif file_path.lower().endswith('.ogg'):
            try:
                from mutagen.oggvorbis import OggVorbis
                audio = OggVorbis(file_path)
                if 'metadata_block_picture' in audio:
                    from mutagen.flac import Picture
                    picture_data = base64.b64decode(audio['metadata_block_picture'][0])
                    pic = Picture(picture_data)
                    return pic.data
            except:
                pass
        
        audio = File(file_path)
        if audio and hasattr(audio, 'tags'):
            tags = audio.tags
            for key in ['cover', 'picture', 'artwork', 'APIC', 'metadata_block_picture']:
                if key in tags:
                    val = tags[key]
                    if isinstance(val, list):
                        val = val[0] if val else None
                    if val:
                        if hasattr(val, 'data'):
                            return val.data
                        elif isinstance(val, bytes):
                            return val
                        elif isinstance(val, str):
                            try:
                                return base64.b64decode(val)
                            except:
                                pass
                    break
    except:
        pass
    return None