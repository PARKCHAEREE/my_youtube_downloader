import os
import sys
import threading
import urllib.request
import io
import tkinter as tk
from tkinter import filedialog
import customtkinter as ctk
from PIL import Image, ImageTk
import yt_dlp

# CustomTkinter 기본 설정
ctk.set_appearance_mode("dark")  # 다크 모드 고정
ctk.set_default_color_theme("blue")  # 기본 테마 설정

class KTubeDownloader(ctk.CTk):
    def __init__(self):
        super().__init__()

        # 윈도우 크기 및 타이틀 설정
        self.title("K-Tube Downloader - 한국어 유튜브 다운로더")
        self.geometry("780x620")
        self.resizable(False, False)
        
        # 다운로드 경로 기본값 설정 (사용자의 다운로드 폴더)
        self.save_dir = os.path.join(os.path.expanduser("~"), "Downloads")
        if not os.path.exists(self.save_dir):
            self.save_dir = os.getcwd()
            
        # 메타데이터 보관 변수
        self.video_info = None
        self.video_url = ""

        # UI 컴포넌트 초기화
        self.setup_ui()

    def setup_ui(self):
        # 1. 헤더 영역 (Title & Subtitle)
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.pack(fill="x", padx=30, pady=(25, 15))
        
        self.title_label = ctk.CTkLabel(
            self.header_frame, 
            text="K-Tube Downloader", 
            font=ctk.CTkFont(family="Segoe UI", size=28, weight="bold"),
            text_color="#3b82f6"  # 프리미엄 네온 블루
        )
        self.title_label.pack(anchor="w")
        
        self.subtitle_label = ctk.CTkLabel(
            self.header_frame, 
            text="유튜브 동영상 및 오디오 추출을 위한 가장 쉽고 세련된 솔루션", 
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color="#9ca3af"
        )
        self.subtitle_label.pack(anchor="w", pady=(2, 0))

        # 2. URL 입력 영역
        self.url_frame = ctk.CTkFrame(self, fg_color="#262626", corner_radius=10, border_width=1, border_color="#3f3f46")
        self.url_frame.pack(fill="x", padx=30, pady=10)
        
        self.url_entry = ctk.CTkEntry(
            self.url_frame, 
            placeholder_text="여기에 유튜브 동영상 주소(URL)를 입력하세요...",
            width=560,
            height=40,
            font=ctk.CTkFont(family="Segoe UI", size=13),
            border_width=0,
            fg_color="transparent"
        )
        self.url_entry.pack(side="left", padx=(15, 10), pady=8)
        self.url_entry.bind("<Return>", lambda e: self.start_analysis())
        
        self.analyze_btn = ctk.CTkButton(
            self.url_frame, 
            text="주소 분석", 
            width=120,
            height=40,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            fg_color="#3b82f6",
            hover_color="#2563eb",
            command=self.start_analysis
        )
        self.analyze_btn.pack(side="right", padx=(0, 10), pady=8)

        # 3. 비디오 정보 표시 영역 (초기에는 비활성화/숨김처리 느낌의 가이드라인 표시)
        self.info_card = ctk.CTkFrame(self, fg_color="#1e1e1e", corner_radius=10, border_width=1, border_color="#2d2d2d")
        self.info_card.pack(fill="x", padx=30, pady=10, ipady=10)
        
        # 정보 가이드 라벨
        self.guide_label = ctk.CTkLabel(
            self.info_card,
            text="분석할 유튜브 동영상 링크를 위에 입력한 후 '주소 분석' 버튼을 눌러주세요.",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color="#71717a"
        )
        self.guide_label.pack(pady=40)
        
        # 실제 정보 표시 레이아웃 프레임 (처음엔 숨김)
        self.info_content = ctk.CTkFrame(self.info_card, fg_color="transparent")
        
        # 썸네일 표시용 라벨
        self.thumb_label = ctk.CTkLabel(self.info_content, text="")
        self.thumb_label.pack(side="left", padx=15, pady=10)
        
        # 동영상 정보 상세 텍스트 영역
        self.detail_frame = ctk.CTkFrame(self.info_content, fg_color="transparent")
        self.detail_frame.pack(side="left", fill="both", expand=True, padx=(10, 15), pady=10)
        
        self.v_title = ctk.CTkLabel(
            self.detail_frame, 
            text="동영상 제목", 
            font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"),
            anchor="w",
            justify="left",
            wraplength=380
        )
        self.v_title.pack(anchor="w", fill="x")
        
        self.v_channel = ctk.CTkLabel(
            self.detail_frame, 
            text="채널명", 
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color="#9ca3af",
            anchor="w"
        )
        self.v_channel.pack(anchor="w", pady=(4, 0))
        
        self.v_duration = ctk.CTkLabel(
            self.detail_frame, 
            text="길이: 00:00", 
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color="#9ca3af",
            anchor="w"
        )
        self.v_duration.pack(anchor="w", pady=(2, 0))

        # 4. 저장 폴더 설정 및 다운로드 설정 영역
        self.settings_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.settings_frame.pack(fill="x", padx=30, pady=10)
        
        # 저장 폴더 표시
        self.dir_label = ctk.CTkLabel(
            self.settings_frame, 
            text=f"저장 폴더: {self.save_dir}", 
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color="#a1a1aa",
            anchor="w"
        )
        self.dir_label.pack(side="left", fill="x", expand=True)
        
        self.dir_btn = ctk.CTkButton(
            self.settings_frame, 
            text="폴더 변경", 
            width=100,
            height=32,
            font=ctk.CTkFont(family="Segoe UI", size=12),
            fg_color="#3f3f46",
            hover_color="#52525b",
            command=self.select_directory
        )
        self.dir_btn.pack(side="right")

        # 5. 다운로드 세부 옵션 프레임 (다운로드 타입 및 화질 설정)
        self.option_frame = ctk.CTkFrame(self, fg_color="#18181b", corner_radius=8, border_width=1, border_color="#27272a")
        self.option_frame.pack(fill="x", padx=30, pady=10)
        
        self.type_label = ctk.CTkLabel(
            self.option_frame, 
            text="다운로드 형식:", 
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold")
        )
        self.type_label.pack(side="left", padx=(15, 10), pady=10)
        
        # 다운로드 종류 버튼 (비디오 / 오디오)
        self.format_segmented = ctk.CTkSegmentedButton(
            self.option_frame, 
            values=["비디오 (MP4)", "오디오 (음원)"],
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            command=self.on_format_change
        )
        self.format_segmented.set("비디오 (MP4)")
        self.format_segmented.pack(side="left", padx=10, pady=10)
        
        self.quality_label = ctk.CTkLabel(
            self.option_frame, 
            text="화질/음질:", 
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold")
        )
        self.quality_label.pack(side="left", padx=(25, 10), pady=10)
        
        # 화질/음질 선택 드롭다운
        self.quality_dropdown = ctk.CTkComboBox(
            self.option_frame,
            values=["720p (권장 - ffmpeg 불필요)", "최고 화질 (1080p+ - ffmpeg 필요)", "360p (낮은 화질)"],
            width=230,
            font=ctk.CTkFont(family="Segoe UI", size=12)
        )
        self.quality_dropdown.pack(side="left", padx=10, pady=10)

        # 6. 다운로드 진행 상태 영역
        self.progress_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.progress_frame.pack(fill="x", padx=30, pady=10)
        
        self.progress_bar = ctk.CTkProgressBar(self.progress_frame, width=720)
        self.progress_bar.set(0)
        self.progress_bar.pack(fill="x", pady=(5, 5))
        
        self.status_label = ctk.CTkLabel(
            self.progress_frame, 
            text="대기 중...", 
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color="#a1a1aa",
            anchor="w"
        )
        self.status_label.pack(side="left")
        
        self.speed_label = ctk.CTkLabel(
            self.progress_frame, 
            text="", 
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color="#3b82f6",
            anchor="e"
        )
        self.speed_label.pack(side="right")

        # 7. 실행 액션 버튼
        self.download_btn = ctk.CTkButton(
            self, 
            text="다운로드 시작", 
            height=46,
            font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"),
            fg_color="#8b5cf6",  # 프리미엄 네온 퍼플
            hover_color="#7c3aed",
            state="disabled",  # 정보 분석 완료 전까지는 비활성화
            command=self.start_download
        )
        self.download_btn.pack(fill="x", padx=30, pady=(15, 10))

    # ================== 이벤트 핸들러 및 동작 메서드 ==================

    def on_format_change(self, selected_format):
        """다운로드 형식에 따라 화질/음질 드롭다운 내용 변경"""
        if selected_format == "비디오 (MP4)":
            self.quality_dropdown.configure(
                values=["720p (권장 - ffmpeg 불필요)", "최고 화질 (1080p+ - ffmpeg 필요)", "360p (낮은 화질)"]
            )
            self.quality_dropdown.set("720p (권장 - ffmpeg 불필요)")
        else:
            self.quality_dropdown.configure(
                values=["원본 음원 (m4a/webm - 권장)", "MP3 변환 (ffmpeg 필요)"]
            )
            self.quality_dropdown.set("원본 음원 (m4a/webm - 권장)")

    def select_directory(self):
        """저장할 디렉토리를 변경하는 다이얼로그 호출"""
        selected = filedialog.askdirectory(initialdir=self.save_dir, title="저장 폴더 선택")
        if selected:
            self.save_dir = os.path.abspath(selected)
            self.dir_label.configure(text=f"저장 폴더: {self.save_dir}")

    def update_status(self, text, color="#a1a1aa"):
        """하단 상태 라벨 업데이트"""
        self.status_label.configure(text=text, text_color=color)

    def show_alert(self, title, message, icon="info"):
        """경고창 표시"""
        tk.messagebox.showinfo(title, message)

    def show_error_dialog(self, title, message):
        """오류 대화상자 표시"""
        tk.messagebox.showerror(title, message)

    # ------------------ 동영상 주소 분석 ------------------

    def start_analysis(self):
        """분석 시작 스레드 분리"""
        url = self.url_entry.get().strip()
        if not url:
            self.show_error_dialog("경고", "유튜브 URL 링크를 입력해 주세요.")
            return

        self.video_url = url
        self.analyze_btn.configure(state="disabled", text="분석 중...")
        self.download_btn.configure(state="disabled")
        self.update_status("동영상 메타데이터를 분석하는 중입니다...", "#3b82f6")
        
        # 스레드 생성 실행
        threading.Thread(target=self.analyze_thread, daemon=True).start()

    def analyze_thread(self):
        """백그라운드에서 동영상 정보 추출"""
        ydl_opts = {
            'skip_download': True,
            'noplaylist': True,
        }
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(self.video_url, download=False)
                
            self.video_info = info
            
            # 썸네일 이미지 로드
            thumbnail_url = info.get('thumbnail')
            pil_image = None
            if thumbnail_url:
                pil_image = self.load_thumbnail(thumbnail_url)
                
            # GUI 업데이트는 메인 스레드에서 처리
            self.after(0, lambda: self.on_analysis_success(info, pil_image))
            
        except Exception as e:
            error_msg = str(e)
            # 깔끔한 오류 요약
            short_err = error_msg.split('\n')[0]
            self.after(0, lambda: self.on_analysis_failure(f"동영상을 분석할 수 없습니다.\n올바른 주소인지 확인하세요.\n({short_err})"))

    def load_thumbnail(self, url):
        """웹에서 썸네일 이미지를 다운로드하여 PIL Image로 변환"""
        try:
            req = urllib.request.Request(
                url, 
                headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
            )
            with urllib.request.urlopen(req, timeout=5) as response:
                img_data = response.read()
            return Image.open(io.BytesIO(img_data))
        except Exception as e:
            print(f"썸네일 로드 실패: {e}")
            return None

    def on_analysis_success(self, info, pil_image):
        """정보 분석 성공 시 UI 업데이트"""
        self.analyze_btn.configure(state="normal", text="주소 분석")
        self.download_btn.configure(state="normal")
        self.update_status("분석 완료! 다운로드 설정을 확인한 후 시작 버튼을 누르세요.", "#10b981") # 초록색
        
        # 가이드 숨기고 콘텐츠 프레임 활성화
        self.guide_label.pack_forget()
        self.info_content.pack(fill="x", expand=True)

        # 타이틀, 채널, 재생시간 바인딩
        title = info.get('title', '제목 없음')
        uploader = info.get('uploader', '채널 정보 없음')
        duration = info.get('duration', 0)
        
        # 재생 시간 포맷팅 (HH:MM:SS 또는 MM:SS)
        if duration:
            hrs = duration // 3600
            mins = (duration % 3600) // 60
            secs = duration % 60
            duration_str = f"재생 시간: {hrs:02d}:{mins:02d}:{secs:02d}" if hrs > 0 else f"재생 시간: {mins:02d}:{secs:02d}"
        else:
            duration_str = "재생 시간: 알 수 없음"

        self.v_title.configure(text=title)
        self.v_channel.configure(text=f"채널: {uploader}")
        self.v_duration.configure(text=duration_str)

        # 썸네일 이미지 표시
        if pil_image:
            # 16:9 비율 유지하며 높이 112px로 조정 (가로 200px)
            pil_image = pil_image.resize((200, 112), Image.Resampling.LANCZOS)
            ctk_image = ctk.CTkImage(light_image=pil_image, dark_image=pil_image, size=(200, 112))
            self.thumb_label.configure(image=ctk_image)
            self.thumb_label.image = ctk_image # 참조 유지
        else:
            self.thumb_label.configure(image=None, text="[이미지 없음]")

    def on_analysis_failure(self, error_message):
        """정보 분석 실패 시 UI 초기화 및 경고"""
        self.analyze_btn.configure(state="normal", text="주소 분석")
        self.download_btn.configure(state="disabled")
        self.update_status("오류가 발생하여 대기 중입니다.", "#ef4444") # 빨간색
        
        # 카드 내부 가이드 원복
        self.info_content.pack_forget()
        self.guide_label.pack(pady=40)
        
        self.show_error_dialog("분석 오류", error_message)

    # ------------------ 다운로드 로직 ------------------

    def start_download(self):
        """다운로드 실행 및 스레드 실행"""
        if not self.video_info:
            return

        self.download_btn.configure(state="disabled", text="다운로드 중...")
        self.analyze_btn.configure(state="disabled")
        self.dir_btn.configure(state="disabled")
        self.format_segmented.configure(state="disabled")
        self.quality_dropdown.configure(state="disabled")
        self.progress_bar.set(0)
        self.speed_label.configure(text="")
        
        # 사용자 선택 옵션 수집
        format_type = "video" if self.format_segmented.get() == "비디오 (MP4)" else "audio"
        quality_choice = self.quality_dropdown.get()
        
        # 다운로드 백그라운드 스레드 가동
        threading.Thread(
            target=self.download_thread, 
            args=(self.video_url, format_type, quality_choice, self.save_dir), 
            daemon=True
        ).start()

    def download_thread(self, url, format_type, quality_choice, save_dir):
        """백그라운드 파일 다운로드 실체"""
        self.after(0, lambda: self.update_status("다운로드를 준비하는 중입니다...", "#3b82f6"))

        # 실시간 속도 및 진행바 연동 훅 함수 정의
        def progress_hook(d):
            if d['status'] == 'downloading':
                # 진행률 계산
                total = d.get('total_bytes') or d.get('total_bytes_estimate') or 0
                downloaded = d.get('downloaded_bytes', 0)
                pct = downloaded / total if total > 0 else 0.0

                # 다운로드 속도
                speed = d.get('speed', 0)
                if speed:
                    if speed > 1024 * 1024:
                        speed_str = f"{speed / (1024 * 1024):.1f} MB/s"
                    else:
                        speed_str = f"{speed / 1024:.1f} KB/s"
                else:
                    speed_str = "0 KB/s"

                # ETA(예상시간)
                eta = d.get('eta', 0)
                eta_str = f"남은 시간: {eta}초" if eta else "남은 시간: 계산 중..."

                # GUI 컴포넌트 실시간 동기화
                self.after(0, lambda: self.update_download_ui(pct, speed_str, eta_str))
                
            elif d['status'] == 'finished':
                self.after(0, lambda: self.update_status("다운로드 완료. 미디어 병합 및 변환 중...", "#eab308"))

        # yt-dlp 설정 구성
        ydl_opts = {
            'outtmpl': os.path.join(save_dir, '%(title)s.%(ext)s'),
            'progress_hooks': [progress_hook],
            'noplaylist': True,
        }

        # 옵션별 다운로드 포맷 조합 분기
        if format_type == "audio":
            if quality_choice == "MP3 변환 (ffmpeg 필요)":
                ydl_opts.update({
                    'format': 'bestaudio/best',
                    'postprocessors': [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': 'mp3',
                        'preferredquality': '192',
                    }],
                })
            else: # 원본 음원 다운로드
                ydl_opts.update({
                    'format': 'bestaudio/best',
                })
        else: # 비디오 다운로드
            if quality_choice == "최고 화질 (1080p+ - ffmpeg 필요)":
                ydl_opts.update({
                    'format': 'bestvideo+bestaudio/best',
                })
            elif quality_choice == "720p (권장 - ffmpeg 불필요)":
                ydl_opts.update({
                    'format': 'best[height<=720][ext=mp4]/best[height<=720]/best',
                })
            elif quality_choice == "360p (낮은 화질)":
                ydl_opts.update({
                    'format': 'best[height<=360][ext=mp4]/best[height<=360]/best',
                })
            else:
                ydl_opts.update({
                    'format': 'best[ext=mp4]/best',
                })

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            # 성공 마무리 호출
            self.after(0, self.on_download_success)
        except Exception as e:
            error_msg = str(e)
            # 만약 ffmpeg 에러일 경우, 자동 복구 처리
            if "ffmpeg" in error_msg.lower():
                self.after(0, lambda: self.handle_ffmpeg_error(url, format_type, save_dir, error_msg))
            else:
                self.after(0, lambda: self.on_download_failure(f"다운로드 중 오류가 발생했습니다.\n{error_msg}"))

    def update_download_ui(self, pct, speed_str, eta_str):
        """진행 상태 바 및 텍스트 갱신"""
        self.progress_bar.set(pct)
        self.update_status(f"다운로드 중... {pct*100:.1f}% ({eta_str})", "#3b82f6")
        self.speed_label.configure(text=speed_str)

    def handle_ffmpeg_error(self, url, format_type, save_dir, original_error):
        """ffmpeg 누락 에러 발생 시 사용자 동의 후 안전 모드로 재시도"""
        if format_type == "audio":
            msg = "시스템에 ffmpeg가 설치되어 있지 않아 MP3 변환에 실패했습니다.\n대신 원본 고음질 오디오(.m4a/.webm) 포맷으로 즉시 재시도할까요?"
            if tk.messagebox.askyesno("ffmpeg 필요", msg):
                # 안전한 기본 오디오 모드로 백그라운드 재시도
                threading.Thread(
                    target=self.download_thread,
                    args=(url, "audio", "원본 음원 (m4a/webm - 권장)", save_dir),
                    daemon=True
                ).start()
            else:
                self.on_download_failure("사용자가 작업을 취소했습니다 (ffmpeg 누락).")
        else:
            msg = "시스템에 ffmpeg가 없어 고화질 비디오/오디오 병합(1080p 이상)이 불가능합니다.\nffmpeg 변환 과정이 없는 '720p 권장 화질'로 낮춰 재시도할까요?"
            if tk.messagebox.askyesno("ffmpeg 필요", msg):
                # 720p 안전 모드로 백그라운드 재시도
                threading.Thread(
                    target=self.download_thread,
                    args=(url, "video", "720p (권장 - ffmpeg 불필요)", save_dir),
                    daemon=True
                ).start()
            else:
                self.on_download_failure("사용자가 작업을 취소했습니다 (ffmpeg 누락).")

    def on_download_success(self):
        """다운로드 성공 완료 처리"""
        self.progress_bar.set(1.0)
        self.speed_label.configure(text="")
        self.update_status("다운로드가 성공적으로 완료되었습니다!", "#10b981") # 완료 초록색
        
        # 컨트롤 UI 상태 원복
        self.download_btn.configure(state="normal", text="다운로드 시작")
        self.analyze_btn.configure(state="normal")
        self.dir_btn.configure(state="normal")
        self.format_segmented.configure(state="normal")
        self.quality_dropdown.configure(state="normal")
        
        # 알림 출력 및 저장 경로 폴더 열기 의사 확인
        if tk.messagebox.askyesno("완료", "다운로드가 성공적으로 완료되었습니다!\n저장된 폴더를 지금 열어 확인하시겠습니까?"):
            os.startfile(self.save_dir)

    def on_download_failure(self, error_message):
        """다운로드 실패 시 UI 복구"""
        self.progress_bar.set(0)
        self.speed_label.configure(text="")
        self.update_status("오류가 발생하여 다운로드가 중단되었습니다.", "#ef4444")
        
        self.download_btn.configure(state="normal", text="다운로드 시작")
        self.analyze_btn.configure(state="normal")
        self.dir_btn.configure(state="normal")
        self.format_segmented.configure(state="normal")
        self.quality_dropdown.configure(state="normal")
        
        self.show_error_dialog("다운로드 실패", error_message)


if __name__ == "__main__":
    app = KTubeDownloader()
    app.mainloop()
