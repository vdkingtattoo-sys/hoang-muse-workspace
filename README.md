# hoang-muse-workspace

Không gian làm việc riêng của Hoang với Muse: workflow, prompt, script và dự án.

## Cấu trúc

| Thư mục | Nội dung |
|---|---|
| `n8n/` | Workflow n8n đã xuất ra JSON, hướng dẫn nhập và ghi chú vận hành |
| `prompts/` | Prompt cho VEO3, video ngắn, nội dung và các công cụ AI |
| `scripts/` | Script tự động hóa và tiện ích nhỏ |
| `projects/` | Mỗi dự án một thư mục con, kèm README riêng |
| `product-video-automation/` | Pipeline nghiên cứu sản phẩm, kịch bản, storyboard, duyệt và render preview |

## Quy ước

- Tên file và thư mục: chữ thường, không dấu, dùng dấu gạch nối; ghi phiên bản khi cần, ví dụ `form-to-sheets-notify-v1.json`.
- Không đưa vào repository: mật khẩu, token, API key, client secret, `chat_id`, file `.env` hoặc dữ liệu khách hàng.
- Credential giữ trong n8n hoặc Secure Vault. File mẫu dùng placeholder dạng `THAY_TEN_BIEN`.
- Mỗi workflow và dự án có README riêng gồm: mục đích, cách dùng, trạng thái kiểm tra và việc còn lại.
- Ghi rõ kết quả đã kiểm tra thật hay mới kiểm tra tĩnh, tránh coi bản nháp là đã chạy thành công.
