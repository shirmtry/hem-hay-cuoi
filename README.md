# Hẻm Hay Cười

[**Xem phim trên GitHub Pages**](https://shirmtry.github.io/hem-hay-cuoi/) · [Kho MP4](https://huggingface.co/datasets/SHIRMTRY/hem-hay-cuoi/tree/main/videos) · [Danh sách tập và đường dẫn video](docs/episodes.json)

[![Tập 01 – Mật khẩu Wi-Fi](docs/assets/poster.webp)](https://shirmtry.github.io/hem-hay-cuoi/#tap-01)

Phim hài hoạt hình tiếng Việt về mèo Mít và cô Mơ. Mã dựng phim vẽ nhân vật, cảnh vật và đạo cụ theo từng khung hình. Âm thanh có giọng tổng hợp Nam Minh và Hoài My, hiệu ứng và nhạc nền tự soạn. Phim đã có phụ đề trong hình. Bản WebVTT tải riêng ở từng tập.

Trang tĩnh nằm trong `docs/`, đọc danh sách từ `episodes.json` và phát video trực tiếp từ bộ dữ liệu công khai trên Hugging Face. Trình duyệt tự tải từng phần để tua. Video gốc được giữ ngoài Git.

## Xem trang ở máy cá nhân

```sh
python -m http.server 8080 --directory docs
```

Mở http://localhost:8080/ và chọn một tập. Tiến độ xem nằm trong trình duyệt của bạn.

## Dựng tập 01

Cần Python 3.11, FFmpeg có libx264 và kết nối mạng để tạo giọng lần đầu. Chạy ở thư mục gốc.

```sh
python -m pip install -r requirements.txt
python studio/voices.py
python studio/audio.py
python studio/film.py
```

Bản xuất nằm trong `video/`. Dữ liệu tạm và các câu thoại được lưu trong `build/`. Xem giấy phép phông chữ đi kèm trong `studio/fonts/`.
