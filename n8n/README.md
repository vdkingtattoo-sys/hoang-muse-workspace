# n8n

Nơi lưu workflow n8n tự host của Hoang.

## Đưa vào đây

- File JSON workflow xuất từ n8n, đặt tên theo chức năng và phiên bản, ví dụ `form-to-sheets-notify-v1.json`.
- README hướng dẫn nhập workflow: credential cần chọn lại, bảng tính/chat cần cấu hình, cách kiểm tra bằng Test URL trước khi kích hoạt.
- Ghi chú phiên bản n8n đã kiểm tra và lỗi đã gặp.

## Không đưa vào đây

- Token, client secret, `chat_id`, mật khẩu hoặc file `.env`.
- Khi xuất workflow, kiểm tra lại JSON để chắc chắn không còn credential thật; dùng placeholder dạng `THAY_CHAT_ID_CUA_BAN`.

## Trạng thái

Ghi rõ từng workflow ở mức nào: mới thiết kế, đã kiểm tra tĩnh, đã nhập vào n8n, đã chạy thử, hay đang vận hành.
