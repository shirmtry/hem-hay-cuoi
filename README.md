# Hẻm Hay Cười — 380 tập từ 21 đến 400

[**Xem website**](https://shirmtry.github.io/hem-hay-cuoi/) · [**Kho Hugging Face**](https://huggingface.co/datasets/SHIRMTRY/hem-hay-cuoi) · [Tập 400](https://shirmtry.github.io/hem-hay-cuoi/#tap-400) · [Danh mục](docs/episodes.json) · [Danh sách phát online](docs/HEM-HAY-CUOI.m3u8)

380 tập riêng của mèo Mít và cô Mơ, giữ số **21–400**. Đã gỡ tập **1–20** khỏi danh mục, trình xem, danh sách phát, tệp video/ảnh bìa/phụ đề đang phát hành và nhánh hiện tại của kho Hugging Face. Giữ nguyên 180 video từ 21–200; thêm **200 tập mới từ 201–400**, mỗi tập có tám lượt thoại riêng, tình huống riêng, ảnh bìa và phụ đề WebVTT.

Video H.264 **1920 × 1080, 24 fps**, tiếng Việt AAC stereo 48 kHz. Hai giọng tổng hợp Nam Minh và Hoài My; nhạc và hiệu ứng gốc được tạo bằng mã trong dự án. Các nhóm chuyện mới trải từ xưởng sửa đồ, việc chung trong hẻm, khám phá nhỏ, chuyến đi, gian bếp, trò chơi, tiệm nhỏ đến buổi diễn.

## Xem phim

Website dùng video công khai trên Hugging Face và ảnh bìa/phụ đề trong repo. Gõ số tập, mã `HHC201` hoặc tên không dấu để tìm. Trình phát hỗ trợ tua, tự chuyển tập và lưu tiến độ. Đường dẫn cũ tới tập 1–20 chuyển về tập 21.

Ở máy đã có video, nhấp đúp **[XEM-PHIM.html](XEM-PHIM.html)** để xem khi ngắt mạng. Hoặc mở máy chủ cục bộ có hỗ trợ tua qua byte range:

```sh
python studio/serve_library.py --port 8080
```

Truy cập `http://127.0.0.1:8080/`. Trường `video` trong danh mục là URL công khai; `localVideo` là tệp phát cục bộ trong `docs/`. Các video lớn được lưu trên Hugging Face, ngoài Git. `video/HEM-HAY-CUOI.m3u8` là danh sách phát tại máy; `docs/HEM-HAY-CUOI.m3u8` là danh sách phát online.

## Kịch bản và dựng phim

Tám tệp `scripts/season400-*.tsv` chứa 200 câu chuyện mới, với 1.600 lượt thoại. Tệp `.txt` đi kèm chứa chỉ dẫn biểu cảm, cử chỉ, góc máy và nhịp nghỉ. `studio/compile400.py` biên dịch TSV sang kịch bản diễn xuất. Các kịch bản còn giữ từ 21–200 nằm trong các tệp mùa trước.

```sh
python -m pip install -r requirements.txt -r requirements-local.txt huggingface_hub
python studio/compile400.py
python studio/batch_voices.py 201 400
python studio/produce400.py --workers 4
```

Bộ dựng lưu riêng từng câu thoại và có thể tiếp tục khi gián đoạn. Mỗi video được giải mã toàn bộ trước khi nhận vào kho: kiểm tra đủ khung hình, mẫu âm thanh, độ lớn tiếng, ảnh bìa, phụ đề và liên kết tới kịch bản đã dựng. GPU dùng cửa sổ OpenGL ẩn, có dự phòng bằng CPU. Phông chữ và giấy phép đi kèm trong `studio/fonts/` và `docs/fonts/`.

## Kiểm tra và phát hành

```sh
python -m unittest discover -s tests -p test_*.py -v
python studio/verify400.py
python tests/browser400.py
python tests/browser400.py --public
```

Hồ sơ phát hành trong **[evidence/season400](evidence/season400)** gồm:

- `content-audit.json`: so sánh kịch bản, các tình huống được thay sau khi rà nội dung.
- `production.json` và `episodes/`: nguồn, thời lượng, SHA-256 và kiểm tra hình/tiếng/phụ đề của 200 video mới.
- `retired-episodes.json`: danh sách tập đã gỡ và tệp đã xóa.
- `http-integrity.json`: 380 video được đối chiếu toàn bộ byte qua HTTP cục bộ, ảnh bìa/phụ đề và trình xem offline.
- `browser/local.json`, `browser/public.json`: phát thật trên trình duyệt máy tính/điện thoại, tua, tìm kiếm, tiếp tục và tự chuyển tập.
- `huggingface-upload.json`, `github-pages.json`: biên nhận xuất bản và kiểm tra website công khai.

`studio/publish400.py` tải các tệp đã kiểm tra lên dataset có sẵn, gỡ đúng tệp của tập 1–20 trong cùng lần cập nhật và kiểm tra SHA-256 cùng HTTP 206 của cả 380 video. `studio/github400.py` đẩy mã nguồn public và xác nhận GitHub Pages phục vụ đúng bản phát hành. Quyền truy cập dịch vụ lấy từ môi trường hoặc cơ chế đăng nhập có sẵn; không lưu khóa trong repo.
