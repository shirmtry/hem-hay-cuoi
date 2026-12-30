"""Dialogue and timing for Hẻm Hay Cười, episode 1. All times in seconds."""
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / 'build'
VOICES = BUILD / 'voices'
WEB = ROOT / 'docs'
VIDEO = ROOT / 'video'
SLUG = 'tap-01-mat-khau-wifi'
FPS = 24
SR = 48000

class Line(NamedTuple):
    key: str
    actor: str
    words: str
    gap: float
    speed: int = 0
    pitch: int = 0
    spoken: str = ''

# Mít, the cat, and Mơ, the duck. Each gap belongs to the action AFTER a line.
LINES = [
    Line('ask', 'mit', 'Chị Mơ ơi, cho em xin mật khẩu Wi-Fi|để đặt xe về với!', .33, 5, 14,
         'Chị Mơ ơi! Cho em xin mật khẩu oai phai để đặt xe về với.'),
    Line('order', 'mo', 'Uống gì đi em.', .48, -4, -5),
    Line('milk', 'mit', 'À… Dạ, cho em ly cà phê sữa đá.', 2.15, 1, 11, 'À. Dạ, cho em ly cà phê sữa đá.'),
    Line('again', 'mit', 'Rồi! Mật khẩu là gì chị?', .28, 4, 17),
    Line('order2', 'mo', 'Uống gì đi em.', .60, -2, -7),
    Line('confused', 'mit', 'Ủa, một ly chưa đủ hả chị?', .76, 4, 16, 'Ủa? Một ly chưa đủ hả chị?'),
    Line('black', 'mit', 'Thôi, cho em thêm ly đen đá.', 1.90, 9, 13),
    Line('now', 'mit', 'Bây giờ thì…', .05, 1, 19, 'Bây giờ thì...'),
    Line('order3', 'mo', 'Uống gì…', .01, -7, -5, 'Uống gì?'),
    Line('double', 'mit', 'Biết rồi! Đen đá, gấp đôi!', 3.05, 14, 26, 'Biết rồi! Đen đá! Gấp đôi!'),
    Line('yellow', 'mit', 'Chị ơi… sao em nghe được|màu vàng vậy chị?', .80, 5, 23,
         'Chị ơi. Sao em nghe được màu vàng vậy chị?'),
    Line('beg', 'mit', 'Đọc mật khẩu cho em đi mà!', .34, 13, 27),
    Line('told', 'mo', 'Thì nãy giờ chị đọc đó!', .35, 3, 1),
    Line('pw', 'mo', '“Uống gì đi em”.', .31, -18, -3, 'Uống gì đi em.'),
    Line('spell', 'mo', 'Viết liền, không dấu.', 1.30, -5, -4),
    Line('connected', 'mit', 'Ủa… vô được rồi nè!', .47, 10, 19),
    Line('ride', 'mo', 'Rồi, đặt xe đi em.', .56, 0, -6),
    Line('no', 'mit', 'Dạ thôi.', .33, -5, 11),
    Line('walk', 'mit', 'Em đi bộ.', 1.97, -8, 7),
    Line('pay', 'mo', 'Mít! Chưa trả tiền!', 1.28, 11, 11, 'Mít! Chưa trả tiền!'),
    Line('price', 'mit', 'Dạ, hết nhiêu chị?', .70, 11, 17),
    Line('soap', 'mo', 'Ủa? Sao đầu em toàn bọt vậy?', .41, 2, 2),
    Line('bath', 'mit', 'Thì lúc chị gọi,|em đang gội đầu mà.', .69, 1, 14),
    Line('near', 'mo', 'Nhà em sát đây hả?', .51, 0, -2),
    Line('distance', 'mit', 'Dạ, mười hai cây.', .92, -2, 8),
    Line('both', 'mo', 'Cả đi cả về?', .56, -1, 5),
    Line('oneway', 'mit', 'Dạ không. Một chiều.', 1.86, -6, 9),
]
CAST = {'mit': ('Mít', 'vi-VN-NamMinhNeural'), 'mo': ('Mơ', 'vi-VN-HoaiMyNeural')}
INTRO = 2.66
OUTRO = 3.50
