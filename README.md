# Send Your Video Any Where

**ضغط الفيديو محلياً على الكمبيوتر** · Arabic desktop video compressor by Baha Khalil

اسحب الفيديو، اختَر واتساب أو ديسكورد أو البريد أو أدخل الحجم بالميغابايت، ثم اضغط الفيديو ونزّل النسخة الناتجة. الأرقام مقترحات قابلة للتعديل وقد تختلف حدود التطبيقات. إذا كان الفيديو أصغر من الحد يمكنك إرساله مباشرة.

## تشغيل سريع بدون تثبيت

نزّل **Send-Your-Video.html** وافتح الملف على الكمبيوتر في Chrome أو Edge. اترك التبويب مفتوحاً في المقدمة. تعتمد هذه النسخة على تسجيل المتصفح وتستغرق مدة الفيديو تقريباً لكل محاولة. قد يكون الناتج WebM إذا لم يدعم المتصفح تسجيل MP4. للضغط بتمريرين استخدم نسخة الكمبيوتر أدناه.

## Windows

1. Install Python 3.10+ and a current FFmpeg build with ffprobe and libx264. With winget:

   ```powershell
   winget install -e --id Python.Python.3.12
   winget install -e --id Gyan.FFmpeg
   ```

2. Restart your terminal. Download **Code → Download ZIP**, extract and double-click **Start.bat**.
3. Keep the terminal open during compression. Close it to stop the local server.

## macOS / Linux

Install Python 3 and FFmpeg with libx264, then run `python3 shrink.py` in the extracted folder. Open the printed loopback address if the browser doesn't launch. Opening index.html directly won't work.

## How it works

The browser sends one file to a temporary directory on your own computer over loopback. FFmpeg performs two-pass H.264 encoding, optionally keeps the first audio track as stereo AAC and checks the MP4 byte count before download. It can retry twice. Smaller targets reduce detail. No cloud, tracking, account or Python packages.

- 1 MB = 1,000,000 bytes. Input up to 8 GiB. Target 0.1–2000 MB.
- Up to 30 fps and 1920 px on the long edge. Best for ordinary SDR clips. Subtitles and extra tracks are omitted. Preview depends on browser codecs.
- Use trusted local videos, keep FFmpeg updated and allow temporary disk space and browser memory for the result. This version requires a computer.
