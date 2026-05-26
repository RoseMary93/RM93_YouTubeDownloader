from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from kivy.graphics import Color, Rectangle, Line
from kivy.core.window import Window
from kivy.clock import Clock
import difflib
import re
import yt_dlp as youtube_dl
import logging
import os
import time
import subprocess
from threading import Thread
import sys
from tkinter import Tk, filedialog
import ffmpeg

Window.clearcolor = (0.678, 0.847, 0.902, 1)
Window.size = (600, 800)

class YouTubeDownloader(BoxLayout):
    def __init__(self, **kwargs):
        super(YouTubeDownloader, self).__init__(**kwargs)
        
        self.orientation = 'vertical'
        self.padding = [20, 20, 20, 20]  # 調整左右邊界留白
        self.spacing = 10  # 增加上下物件之間的間距
        
        font_path = os.path.join(os.path.dirname(__file__), 'fonts', 'NotoSansTC-Medium.ttf')

        self.add_widget(Label(text="YouTube URL:", color=(0, 0, 0, 1), bold=True, size_hint_y=None, height=40, pos_hint={'top': 1}, font_size='16sp'))
        self.url_input = TextInput(multiline=False, size_hint_y=None, height=44, pos_hint={'top': 0.95}, padding=[5, (44 - 20) / 2, 0, 0])
        self.add_widget(self.url_input)
        
        outer_layout = BoxLayout(orientation='vertical', padding=[0, 30], spacing=20, size_hint_y=None, height=64, pos_hint={'center_x': 0.5})
        format_layout = BoxLayout(orientation='horizontal', spacing=10)
        format_label = Label(text="Choose Format:", color=(0, 0, 0, 1), bold=True, size_hint_x=None, width=150, valign='middle', pos_hint={'center_y': 0.5})
        self.format_spinner = Spinner(
            text='mp3-vol',
            values=('mp3-vol', 'mp3', 'mp3-HQ', 'mp4', 'jpg'),
            size_hint=(None, None),
            size=(100, 44),
            pos_hint={'center_y': 0.5},
            background_color=(0.7, 0.7, 0.85, 0.6),
        )
        format_layout.add_widget(format_label)
        format_layout.add_widget(self.format_spinner)
        outer_layout.add_widget(format_layout)
        self.add_widget(outer_layout)

        self.download_button = Button(text="Download", on_press=self.start_download_thread, color=(1, 1, 1, 1),
                                      background_color=(0.5, 0.5, 0.5, 1), size_hint=(None, None), size=(200, 44), bold=True, pos_hint={'center_x': 0.5})
        self.add_widget(self.download_button)

        self.download_next_button = Button(text="Download Next", on_press=self.clear_url_input, color=(1, 1, 1, 1),
                                           background_color=(0.5, 0.5, 0.5, 1), size_hint=(None, None), size=(200, 44), bold=True, pos_hint={'center_x': 0.5})
        self.add_widget(self.download_next_button)
        
        self.status_label = Label(
            text="",
            color=(0, 0, 0.5, 1),
            size_hint_y=None,
            height=150,
            halign='center',
            valign='middle',
            text_size=(Window.width - 40, None),
            font_name=font_path,   
        )
        with self.status_label.canvas.before:
            Color(1, 1, 1, 1)
            self.rect = Rectangle(size=self.status_label.size, pos=self.status_label.pos)

        self.status_label.bind(size=self.update_rect, pos=self.update_rect, width=self.update_text_size)

        self.add_widget(self.status_label)

        self.open_folder_button = Button(text="Open Download Folder", on_press=self.open_download_folder, color=(1, 1, 1, 1),
                                         background_color=(0.5, 0.5, 0.5, 1), size_hint=(None, None), size=(300, 44), bold=True, pos_hint={'center_x': 0.5})
        self.add_widget(self.open_folder_button)
        
        self.download_directory = os.path.normpath(os.path.expanduser("~/Downloads/RM93_Music"))
        if not os.path.exists(self.download_directory):
            os.makedirs(self.download_directory)

        self.dot_count = 1
        self.is_downloading = False
        self.output_path2 = None

        self.layout_blank2 = BoxLayout(orientation='horizontal', size_hint_y=None, height=20)
        self.add_widget(self.layout_blank2)
        
        self.add_widget(Label(text="_"*int(Window.width), color=(0, 0, 0.5, 0.5), bold=True, size_hint_y=None, pos_hint={'top': 1}, font_size='16sp'))


        self.select_button = Button(text="Choose File", on_press=self.open_file_chooser, 
                                    color=(1, 1, 1, 1), background_color=(0.5, 0.5, 0.5, 0.5),
                                    size_hint=(None, None), size=(250, 44), bold=True, pos_hint={'center_x': 0.5}
                                    )
        self.add_widget(self.select_button)
        self.spacing = 10  # 下層物件間隔
        
        self.button_small = Button(text="Quiet (-15 dBFS)", 
                                    on_press=lambda x: (
                                       x.__setattr__('background_color', (0.3, 0.3, 0.8, 1)), 
                                       # self.adjust_volume(-15)
                                       Clock.schedule_once(lambda dt: (
                                            # x.__setattr__('background_color', (0.5, 0.5, 0.5, 1)),
                                            self.adjust_volume(-15)
                                        ), 1)
                                       ), 
                                    size=(200, 44), color=(1, 1, 1, 1), background_color=(0.5, 0.5, 0.5, 1), size_hint=(None, None), pos_hint={'center_x': 0.5})
        self.button_medium = Button(text="Medium (-10 dBFS)", 
                                    on_press=lambda x: (
                                       x.__setattr__('background_color', (0.3, 0.3, 0.8, 1)), 
                                       Clock.schedule_once(lambda dt: (
                                            self.adjust_volume(-10)
                                        ), 1)
                                       ), 
                                    # on_press=lambda x: self.adjust_volume(-10), 
                                    size=(200, 44), color=(1, 1, 1, 1), background_color=(0.5, 0.5, 0.5, 1), size_hint=(None, None), pos_hint={'center_x': 0.5})
        self.button_large = Button(text="Loud (-5 dBFS)", 
                                    on_press=lambda x: (
                                       x.__setattr__('background_color', (0.3, 0.3, 0.8, 1)), 
                                       Clock.schedule_once(lambda dt: (
                                            self.adjust_volume(-5)
                                        ), 1)
                                       ), 
                                    # on_press=lambda x: self.adjust_volume(-5), 
                                    size=(200, 44), color=(1, 1, 1, 1), background_color=(0.5, 0.5, 0.5, 1), size_hint=(None, None), pos_hint={'center_x': 0.5})
        
        self.add_widget(self.button_small)
        self.add_widget(self.button_medium)
        self.add_widget(self.button_large)

        self.label = Label(text="Select an MP3 file to check or adjust the volume", font_name=font_path, color=(0, 0, 1, 1), text_size=(860, None), size_hint_y=None, height=150, halign='center', valign='middle')
        self.add_widget(self.label)

        self.loudness_label = Label(text="Average Loudness: N/A", font_name=font_path, color=(0, 0, 0, 1), bold=True, valign='middle')
        self.add_widget(self.loudness_label)

####^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    
    def start_download_thread(self, instance):
        download_thread = Thread(target=self.download)
        download_thread.start()
        self.is_downloading = True
        Clock.schedule_interval(self.update_status_label, 0.5)
    
    def get_ffmpeg_path(self):
        if getattr(sys, 'frozen', False):
            base_path = sys._MEIPASS
        else:
            base_path = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(base_path, 'ffmpeg_bin', 'ffmpeg.exe')
    
    def download(self):
        def clean_filename(title):
            # 定義不合法的字元 (Windows)
            illegal_chars = r'[\/:*?"<>|]'
            # 把不合法字元全部替換成 "_"
            return re.sub(illegal_chars, "_", title)

        url = self.url_input.text
        format = self.format_spinner.text
        
        ffmpeg_path = self.get_ffmpeg_path()
        
        ydl_opts = {
            'logger': logging.getLogger('yt_dlp'),
            'progress_hooks': [self.ydl_hook],
            'ffmpeg_location': ffmpeg_path,
            'outtmpl': os.path.join(self.download_directory, '%(title)s.%(ext)s'),
            'writethumbnail': True,  # 下載縮圖(但還不會加上去)
            'addmetadata': True,     # 獲取歌曲資訊(但還不會加上去)
        }
        
        if format in ['mp3', 'mp3-vol']:
            ydl_opts.update({
                'format': 'bestaudio/best',
                'postprocessors': [
                    {
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192', 
                    },
                    {'key': 'FFmpegMetadata'}, # 添加歌曲資訊
                    {'key': 'EmbedThumbnail', 'already_have_thumbnail': False}, # 添加縮圖
                ],
            })
        elif format == 'mp3-HQ':
            ydl_opts.update({
                'format': 'bestaudio/best',
                'postprocessors': [
                    {
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '320', # 192改320
                    },
                    {'key': 'FFmpegMetadata'}, # 添加歌曲資訊
                    {'key': 'EmbedThumbnail', 'already_have_thumbnail': False}, # 添加縮圖
                ],
            })
        elif format == 'mp4':
            ydl_opts.update({
                'format': 'bestvideo+bestaudio/best',
                'postprocessors': [
                    {
                    'key': 'FFmpegVideoConvertor',
                    'preferedformat': 'mp4',
                    },
                    {'key': 'FFmpegMetadata'}, # 添加歌曲資訊
                    {'key': 'EmbedThumbnail', 'already_have_thumbnail': False}, # 添加縮圖
                ],
            })
        elif format == 'jpg':
            ydl_opts.update({
                'skip_download': True,
                'writethumbnail': True,
                'postprocessors': [
                    {
                        'key': 'FFmpegThumbnailsConvertor',
                        'format': 'jpg',
                        'when': 'before_dl',
                    }
                ],
            })
        try:
            with youtube_dl.YoutubeDL(ydl_opts) as ydl:
                info_dict = ydl.extract_info(url, download=True) # 下載
                video_title = info_dict.get('title', 'Unknown title')
                if format == 'mp3' or format == "mp3-HQ" or format == "mp3-vol":
                    file_extension = 'mp3'
                    file_path = os.path.join(self.download_directory, f"{video_title}.{file_extension}")
                elif format == 'jpg':
                    file_extension = 'jpg'
                    file_path = os.path.join(self.download_directory, f"{video_title}.{file_extension}")
                else:
                    file_extension = 'mp4'
                    file_path = os.path.join(self.download_directory, f"{video_title}.{file_extension}")
                    original_file = os.path.join(self.download_directory, f"{video_title}.mp4")
                    new_file = os.path.join(self.download_directory, f"{video_title}_video.mp4")
                    if os.path.exists(original_file):
                        os.rename(original_file, new_file)
                        file_path = new_file
                    else:
                        try:
                            downloaded_files = os.listdir(self.download_directory)
                            closest_match = difflib.get_close_matches(video_title, downloaded_files, n=2)
                            filtered_matches = [match for match in closest_match if match.endswith(".mp4")] 
                            if closest_match and filtered_matches:
                                ori_path = os.path.join(self.download_directory, filtered_matches[0])
                                new_file = new_file.replace("/", "-")
                                os.rename(ori_path, new_file)
                                file_path = new_file
                        except:
                            pass

                try:    
                    current_time = time.time() 
                    os.utime(file_path, (current_time, current_time))
                except:
                    try:
                        try:
                            os.utime(file_path, (current_time, current_time))
                        except:
                            downloaded_files = os.listdir(self.download_directory)
                            closest_match = difflib.get_close_matches(video_title, downloaded_files, n=2)
                            filtered_matches = [match for match in closest_match if match.endswith(file_extension)] 
                            if closest_match:
                                file_path = os.path.join(self.download_directory, filtered_matches[0])
                            os.utime(file_path, (current_time, current_time))
                    except:
                        pass
                if format == 'mp3-vol':
                    self.open_file_chooser2(file_path)
                    otpath = self.adjust_volume2(-8)
                    self.open_file_chooser2(otpath)
                elif format == 'jpg':
                    pass
                else:
                    self.open_file_chooser2(file_path)
                self.is_downloading = False
                self.status_label.text = f"{video_title} {file_extension.upper()} Download Complete!"
        except Exception as e:
            self.is_downloading = False
            self.status_label.text = f"Error: {str(e)}"
    
    def ydl_hook(self, d):
        pass
    
    def update_status_label(self, dt):
        if self.is_downloading:
            dots = '.' * self.dot_count
            self.status_label.text = f"Downloading{dots}"
            self.dot_count = (self.dot_count % 6) + 1
        else:
            Clock.unschedule(self.update_status_label)

    def update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size
        self.status_label.canvas.before.remove_group('border')
        with self.status_label.canvas.before:
            Color(0, 0, 0, 1)
            Line(rectangle=(instance.x, instance.y, instance.width, instance.height), width=1, group='border')
    
    def update_text_size(self, *args):
        self.status_label.text_size = (self.status_label.width, None)
    
    def clear_url_input(self, instance):
        self.url_input.text = ""

    def open_download_folder(self, instance):
        if os.path.exists(self.download_directory):
            subprocess.Popen(['explorer', os.path.realpath(self.download_directory)])
        else:
            self.status_label.text = "Download folder does not exist yet."
    def open_file_chooser(self, instance):
        self.select_button.background_color = (0.6, 0.8, 0.8, 0.8) 
        file_path_choose = filedialog.askopenfilename(filetypes=[("MP3 Files", "*.mp3")])
        if file_path_choose:
            self.file_path = file_path_choose
            self.label.text = f"Selected: {os.path.basename(self.file_path)}\n Please choose the volume and wait after pressing the button"
            avg_loudness = self.get_audio_loudness(self.file_path)
            if avg_loudness is not None:
                self.loudness_label.text = f"Average Loudness: {avg_loudness:.2f} dBFS"
            else:
                self.loudness_label.text = "Average Loudness: Unable to detect"
    
    def open_file_chooser2(self, mp3_path):
        file_path = mp3_path
        if file_path:
            self.file_path = file_path
            self.label.text = f"Selected: {os.path.basename(self.file_path)}"
            avg_loudness = self.get_audio_loudness2(self.file_path)
            if avg_loudness is not None:
                self.loudness_label.text = f"Average Loudness: {avg_loudness:.2f} dBFS"
            else:
                self.loudness_label.text = "Average Loudness: Unable to detect"
 
    def get_audio_loudness(self, file_path):
        result = subprocess.run(
            ["ffmpeg", "-i", file_path, "-af", "volumedetect", "-f", "null", "-"],
            stderr=subprocess.PIPE, stdout=subprocess.DEVNULL, 
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        stderr_output = result.stderr.decode(errors="ignore")
        match = re.search(r"mean_volume: (-?\d+\.?\d*) dB", stderr_output)
        return float(match.group(1)) if match else None

    def get_audio_loudness2(self, file_path):
        result = subprocess.run(
            ["ffmpeg", "-i", file_path, "-af", "volumedetect", "-f", "null", "-"],
            stderr=subprocess.PIPE, stdout=subprocess.DEVNULL, 
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        stderr_output = result.stderr.decode(errors="ignore")
        match = re.search(r"mean_volume: (-?\d+\.?\d*) dB", stderr_output)
        return float(match.group(1)) if match else None

    def adjust_volume(self, target_dbfs):
        def get_bitrate(file_path):
            """取得 MP3 檔案的位元速率"""
            cmd = ["ffmpeg", "-i", file_path]
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW)
            output = result.stderr.decode(errors="ignore")
            match = re.search(r"Audio: mp3.* (\d+) kb/s", output)
            if match:
                return f"{match.group(1)}k"
            return "192k"
        if hasattr(self, 'file_path'):
            cover_path = os.path.join(self.download_directory, "cover.jpg")
            current_dbfs = self.get_audio_loudness(self.file_path)
            if current_dbfs is None:
                self.label.text = "Unable to detect audio volume"
                return
            self.label.text = f"Original Volume: {current_dbfs:.2f} dBFS"
            change_db = target_dbfs - current_dbfs
            output_path = self.file_path.replace(".mp3", "_.mp3")
            output_path2 = output_path.replace(".mp3", f"normalized_{target_dbfs}dBFS.mp3")
            bitrate = get_bitrate(self.file_path)
            
            subprocess.run([
                "ffmpeg", "-i", self.file_path,
                "-an", "-vcodec", "copy", "-y", cover_path
            ], creationflags=subprocess.CREATE_NO_WINDOW, encoding='utf-8-sig')

            self.label.text = "Adjusting volume . . . "
            subprocess.run([
                "ffmpeg", "-i", self.file_path,
                "-af", f"volume={change_db}dB",
                "-map_metadata", "0",
                "-map", "0",
                "-c:a", "libmp3lame",
                '-b:a', bitrate,
                "-y", output_path
            ], encoding='utf-8', creationflags=subprocess.CREATE_NO_WINDOW)

            self.label.text = "Adjusting volume . . . . . ."
            subprocess.run([
                "ffmpeg", 
                "-i", output_path, 
                "-i", cover_path, 
                "-map", "0", 
                "-map", "1", 
                "-c", "copy", 
                "-id3v2_version", "3", 
                "-metadata:s:v", "title=Album cover", 
                "-metadata:s:v", "comment=Cover Image", 
                "-y", output_path2
            ], encoding='utf-8', creationflags=subprocess.CREATE_NO_WINDOW) 

            if os.path.exists(output_path2):
                os.remove(output_path)
                os.remove(self.file_path)
            if os.path.exists(cover_path):
                os.remove(cover_path)
            
            self.label.text = f"\nExported: {output_path2}"
        else:
            self.label.text = "Please select an MP3 file first!"

    def adjust_volume2(self, target_dbfs):
        def get_bitrate(file_path):
            """取得 MP3 檔案的位元速率"""
            cmd = ["ffmpeg", "-i", file_path]
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW)
            output = result.stderr.decode(errors="ignore")
            match = re.search(r"Audio: mp3.* (\d+) kb/s", output)
            if match:
                return f"{match.group(1)}k"
            return "192k"
        if hasattr(self, 'file_path'):
            cover_path = os.path.join(self.download_directory, "cover.jpg")
            current_dbfs = self.get_audio_loudness(self.file_path)
            if current_dbfs is None:
                self.label.text = "Unable to detect audio volume"
                return
            
            self.label.text = f"Original Volume: {current_dbfs:.2f} dBFS"
            change_db = target_dbfs - current_dbfs
            output_path = self.file_path.replace(".mp3", "_.mp3")
            output_path2 = output_path.replace("_.mp3", ".mp3")
            bitrate = get_bitrate(self.file_path)
            
            subprocess.run([
                "ffmpeg", "-i", self.file_path,
                "-an", "-vcodec", "copy", "-y", cover_path
            ], encoding='utf-8-sig', creationflags=subprocess.CREATE_NO_WINDOW)
            
            self.label.text = "Adjusting volume . . . "
            subprocess.run([
                "ffmpeg", "-i", self.file_path,
                "-af", f"volume={change_db}dB",
                "-map_metadata", "0",
                "-map", "0",
                "-c:a", "libmp3lame",
                '-b:a', bitrate,
                "-y", output_path
            ], encoding='utf-8', creationflags=subprocess.CREATE_NO_WINDOW)
            
            if os.path.exists(output_path):
                os.remove(self.file_path)
            
            self.label.text = "Adjusting volume . . . . . ."
            subprocess.run([
                "ffmpeg", 
                "-i", output_path, 
                "-i", cover_path, 
                "-map", "0", 
                "-map", "1", 
                "-c", "copy", 
                "-id3v2_version", "3", 
                "-metadata:s:v", "title=Album cover", 
                "-metadata:s:v", "comment=Cover Image", 
                "-y", output_path2
            ], encoding='utf-8', creationflags=subprocess.CREATE_NO_WINDOW) 

            if os.path.exists(output_path2):
                os.remove(output_path)
                if os.path.exists(cover_path):
                    os.remove(cover_path)
                return output_path2
            
            if os.path.exists(cover_path):
                os.remove(cover_path)
            self.label.text = f"\nExported: {output_path2}"
        else:
            self.label.text = "Please select an MP3 file first!"

class YouTubeDownloaderApp(App):
    def build(self):
        return YouTubeDownloader()

if __name__ == '__main__':
    YouTubeDownloaderApp().run()