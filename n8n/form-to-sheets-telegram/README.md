# Nhập workflow n8n: Form → Google Sheets → Telegram


## Trạng thái

- Đưa vào repository ngày 24/12/2026 từ gói workflow đã tạo ngày 22/12/2026.
- Đã kiểm tra tĩnh: cú pháp JSON, node, kết nối, placeholder và không chứa token/secret/`chat_id` thật.
- Instance thật là n8n Cloud `vietkevinpro.app.n8n.cloud`, không phải bản tự host trên máy Windows. Workflow `form_to_sheets_notify_v1` trên đó là form đặt hàng thật (Form đặt hàng → Chuẩn hóa đơn → Lưu vào Google Sheets → kiểm tra/chốt SĐT → kiểm tra đơn trùng → Báo Telegram → Cập nhật trạng thái báo → Cảm ơn khách), đã Published từ trước với credential Google Sheets/Telegram và Chat ID thật; mẫu JSON trong thư mục này là bản thiết kế gốc, không nhập trùng lên instance.
- Ngày 24/12/2026: đã nhập `error-handler.json` thành `error_handler`, chọn credential `Telegram - Hoang Form Notify`, điền Chat ID thật, Publish, và gắn làm Error Workflow cho `form_to_sheets_notify_v1`; workflow chính vẫn Published, không node nào khác bị thay đổi.
- Đã kiểm thử một lần qua Test URL `/form-test/dat-hang` bằng đơn kiểm thử ghi rõ không phải đơn thật: execution thành công, ghi một dòng vào Google Sheets và gửi một tin Telegram, không lỗi.

## File

- `form-to-sheets-notify-v1.json` — workflow chính.
- `error-handler.json` — workflow báo lỗi qua Telegram.
- `thiet-ke.md` — tài liệu thiết kế gốc của workflow.

Hai file không chứa bot token, Client Secret, credential ID, Google Sheets document ID hay `chat_id` thật.

## Thứ tự nhập và cấu hình

1. Trong n8n, tạo workflow mới rồi dùng **Import from File** để nhập `error-handler.json`.
2. Mở node **Send Telegram Error**:
   - Chọn Telegram credential đã tạo.
   - Thay `THAY_CHAT_ID_CUA_BAN` bằng `chat_id` thật.
   - Lưu và kích hoạt `error_handler`.
3. Tạo workflow mới khác và nhập `form-to-sheets-notify-v1.json`.
4. Mở lần lượt 3 node Google Sheets (**Find Existing Submission**, **Append Submission**, **Mark Notification Sent**):
   - Chọn credential **Google Sheets - Hoang Form**.
   - Chọn Document **Form Submissions** (JSON đang để trống có chủ đích).
   - Kiểm tra Sheet là **Submissions**; nếu giao diện yêu cầu chọn lại, chọn đúng sheet này.
   - Không đổi tên node, tên cột hay biểu thức.
5. Mở **Send Telegram Notification**:
   - Chọn Telegram credential đã tạo.
   - Thay `THAY_CHAT_ID_CUA_BAN` bằng `chat_id` thật.
6. Trong workflow chính, vào **Settings → Error Workflow** và chọn `error_handler`.
7. Lưu workflow chính nhưng **chưa bật Active/Published**.

## Kiểm tra trước khi test

- Sheet `Submissions` có đúng hàng tiêu đề: `submission_id`, `submitted_at`, `full_name`, `email`, `phone`, `message`, `source`, `status`, `notification_status`, `notification_sent_at`.
- Node **Find Existing Submission** vẫn bật **Always Output Data** trong tab Settings.
- Node **Append Submission** và **Mark Notification Sent** dùng **Cell Format: RAW**.
- Telegram dùng **Parse Mode: HTML**; biểu thức đã escape `&`, `<`, `>` trong dữ liệu người dùng để tránh lỗi `can't parse entities`. Không đổi sang để trống vì node Telegram có thể hiểu văn bản theo Markdown legacy.
- Form có 5 trường `full_name`, `email`, `phone`, `message`, `source`; dropdown `source` gồm `website`, `facebook`, `referral`, `other`.

## Kiểm thử bằng Test URL

Mở node **On form submission**, bấm **Execute workflow**/**Listen for test event**, mở **Test URL** và thử:

| # | Trường hợp | Kết quả đúng |
|---|---|---|
| 1 | Dữ liệu hợp lệ, điện thoại `0912345678`, nguồn `website` | Ghi 1 dòng, giữ số `0` đầu, gửi 1 tin Telegram, `notification_status = sent` |
| 2 | Gửi lại đúng nguyên văn trường hợp 1 | Không ghi dòng mới, không gửi Telegram lại |
| 3 | Nội dung dưới 5 ký tự | Không ghi, không gửi |
| 4 | Nội dung chứa `<`, `>`, `&`, `_`, `*` | Ghi và gửi được; Telegram hiển thị đúng ký tự |

Chỉ bật **Active/Published** và dùng Production URL sau khi các trường hợp trên đúng. Production URL cần n8n truy cập được qua HTTPS công khai.

## Giới hạn

Hướng dẫn nhập ở trên áp dụng cho một instance mới dùng mẫu JSON gốc. Instance n8n Cloud hiện tại đã chạy bản form đặt hàng phát triển tiếp từ thiết kế này và đã được kiểm thử thành công ngày 24/12/2026 như mục Trạng thái; không nhập mẫu JSON chính đè lên bản đang Published. Nếu n8n báo node hoặc tham số không tương thích khi nhập ở nơi khác, chụp ảnh thông báo lỗi và node liên quan (che tên miền/email; không gửi token, Client Secret hay `chat_id`) để sửa đúng schema của instance đó.
