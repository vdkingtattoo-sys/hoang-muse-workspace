# Scripts

Nơi lưu script tự động hóa và tiện ích nhỏ.

## Mỗi script cần có

- Mục đích và cách chạy, ghi ở đầu file hoặc trong README cùng thư mục.
- Yêu cầu môi trường: phiên bản Python/Node và thư viện cần cài.
- Ví dụ lệnh chạy và kết quả mong đợi.
- Chế độ chạy thử (`--dry-run`) nếu script ghi dữ liệu, gửi tin nhắn hoặc tốn chi phí.

## Lưu ý

- Đọc khóa và mật khẩu từ biến môi trường hoặc Secure Vault, không ghi thẳng vào code.
- Không commit file `.env`, token hay dữ liệu đầu ra chứa thông tin cá nhân.
