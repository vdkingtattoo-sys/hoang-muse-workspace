# Thiết kế workflow n8n: Nhận form → Google Sheets → Telegram

## 1. Mục tiêu

- Nhận dữ liệu từ form ngay khi người dùng gửi.
- Chuẩn hóa và kiểm tra dữ liệu trước khi lưu.
- Ghi mỗi lượt gửi thành một dòng trong Google Sheets.
- Gửi thông báo sau khi ghi thành công.
- Không ghi trùng khi form hoặc webhook gửi lại cùng một sự kiện.
- Có workflow lỗi riêng để cảnh báo khi Google Sheets hoặc kênh thông báo gặp sự cố.

## 2. Giả định ban đầu

- Nguồn form: form tạo bằng n8n, dùng node **Form Trigger**.
- Bộ trường đã chốt: họ tên, email, số điện thoại, nhu cầu/nội dung, nguồn biết đến.
- Múi giờ xử lý: `Asia/Ho_Chi_Minh`.
- Kênh thông báo: Telegram, qua một bot riêng.
- Đích nhận: chat Telegram cá nhân của Hoang.
- Môi trường chạy: n8n tự lưu trữ.
- Bot Telegram: đã tạo mới bằng BotFather, Hoang đã gửi `/start`, đã tạo Telegram credential trong n8n, đã lấy `chat_id` và gửi thành công tin nhắn kiểm thử vào chat cá nhân ngày 18/12/2026; username, token và giá trị `chat_id` không được chia sẻ trong chat.
- Google Sheets: Hoang đã tạo credential và bảng `Submissions` ngày 18/12/2026; Client Secret và thông tin đăng nhập không được chia sẻ trong chat.
- Chưa kết nối n8n, Google Sheets hay Telegram trong bản thiết kế này.

## 3. Kiến trúc workflow chính

```text
n8n Form Trigger
        ↓
Edit Fields / Set: chuẩn hóa dữ liệu
        ↓
Code: kiểm tra dữ liệu + tạo submission_id
        ↓
IF: dữ liệu hợp lệ?
   ├─ Không → ghi log lỗi / trả thông báo lỗi
   └─ Có
        ↓
Google Sheets: tra submission_id để chống trùng
        ↓
IF: đã tồn tại?
   ├─ Có → kết thúc, không ghi và không thông báo lại
   └─ Không
        ↓
Google Sheets: Append row
        ↓
Execute Workflow: gửi thông báo
        ↓
Cập nhật notification_status = sent
```

### Cấu hình Form Trigger

- Dùng node **Form Trigger** của n8n làm điểm bắt đầu duy nhất của workflow chính.
- Đặt tiêu đề form, mô tả ngắn và nhãn nút gửi bằng tiếng Việt.
- Khai báo trường bắt buộc ngay trên form, nhưng vẫn kiểm tra lại dữ liệu ở node phía sau; không tin hoàn toàn dữ liệu từ trình duyệt.
- Dùng tên trường ổn định, không dấu, để ánh xạ sang cấu trúc dữ liệu chuẩn: `full_name`, `email`, `phone`, `message`, `source`.

| Nhãn hiển thị | Tên trường | Kiểu nhập | Bắt buộc | Kiểm tra phía workflow |
|---|---|---|---:|---|
| Họ và tên | `full_name` | Text | Có | 2–100 ký tự sau khi cắt khoảng trắng |
| Email | `email` | Email | Có | Định dạng email hợp lệ, tối đa 254 ký tự, chuyển chữ thường |
| Số điện thoại | `phone` | Text | Không | Tối đa 20 ký tự; giữ dạng text và số 0 đầu |
| Nhu cầu/nội dung | `message` | Textarea | Có | 5–2.000 ký tự, loại bỏ ký tự điều khiển |
| Bạn biết đến chúng tôi qua đâu? | `source` | Dropdown | Không | Chỉ nhận `website`, `facebook`, `referral`, `other` hoặc để trống |
- Sau khi gửi thành công, hiển thị thông báo xác nhận ngắn; không hiển thị `submission_id`, liên kết Google Sheets hay thông tin nội bộ cho người gửi.
- Chỉ kích hoạt workflow khi form, Google Sheets, Telegram và workflow lỗi đã kiểm thử xong. Khi workflow chưa kích hoạt, đường dẫn form production chưa sẵn sàng để chia sẻ.

## 4. Cấu trúc dữ liệu chuẩn

| Trường | Kiểu | Bắt buộc | Quy tắc |
|---|---|---:|---|
| `submission_id` | string | Có | ID duy nhất từ nguồn; nếu nguồn không có, tạo từ thời gian + email/số điện thoại + nội dung đã băm |
| `submitted_at` | datetime | Có | ISO 8601, múi giờ `Asia/Ho_Chi_Minh` |
| `full_name` | string | Có | Cắt khoảng trắng đầu/cuối, 2–100 ký tự |
| `email` | string | Có | Chuyển chữ thường, kiểm tra định dạng, tối đa 254 ký tự |
| `phone` | string | Không | Tối đa 20 ký tự, giữ dạng text để không mất số 0 đầu |
| `message` | string | Có | 5–2.000 ký tự, loại bỏ ký tự điều khiển |
| `source` | string | Không | Chỉ nhận `website`, `facebook`, `referral`, `other` hoặc để trống |
| `status` | string | Có | Mặc định `new` |
| `notification_status` | string | Có | `pending`, `sent` hoặc `failed` |
| `notification_sent_at` | datetime | Không | Chỉ điền sau khi gửi thông báo thành công |

## 5. Google Sheets

### Sheet `Submissions`

```text
submission_id | submitted_at | full_name | email | phone | message | source | status | notification_status | notification_sent_at
```

### Quy tắc vận hành

- Hàng đầu tiên là tiêu đề; không đổi tên cột sau khi workflow đã chạy.
- Cột `phone` và `submission_id` định dạng text.
- Không sửa thủ công các cột do workflow quản lý: `submission_id`, `submitted_at`, `notification_status`, `notification_sent_at`.
- Khi lượng dữ liệu lớn, chuyển cơ sở dữ liệu chính sang PostgreSQL/Airtable/CRM và giữ Sheets làm báo cáo; tra cứu chống trùng trong Sheets sẽ chậm dần theo số dòng.

## 6. Chuẩn hóa và kiểm tra

Node **Edit Fields/Set** tạo cấu trúc dữ liệu thống nhất. Node **Code** chỉ dùng cho logic mà node tích hợp không xử lý gọn:

- Cắt khoảng trắng.
- Chuẩn hóa email thành chữ thường.
- Chuẩn hóa số điện thoại nhưng vẫn giữ dạng text.
- Kiểm tra trường bắt buộc và định dạng email.
- Tạo `submission_id` ổn định để chống ghi trùng.
- Trả `is_valid` và `validation_errors` cho node IF.

Không đặt API key, mật khẩu hoặc token trong Code node.

## 7. Thông báo Telegram

Tách phần gửi thông báo thành sub-workflow `notify_new_submission_telegram` để dùng lại cho các form khác. Sub-workflow dùng node **Telegram → Send Message** với Telegram credential và `chat_id` đích.

### Đầu vào của sub-workflow

```json
{
  "submission_id": "...",
  "submitted_at": "...",
  "full_name": "...",
  "email": "...",
  "phone": "...",
  "message": "...",
  "source": "...",
  "sheet_url": "..."
}
```

### Mẫu nội dung

```text
Có lượt gửi form mới

Họ tên: {{full_name}}
Email: {{email}}
Điện thoại: {{phone}}
Nguồn: {{source}}
Thời gian: {{submitted_at}}

Nội dung:
{{message}}

Mã lượt gửi: {{submission_id}}
```

Chỉ gửi thông tin cần thiết cho người nhận. Nếu form chứa dữ liệu nhạy cảm, thông báo chỉ nên chứa mã lượt gửi và liên kết tới nơi có quyền truy cập phù hợp.

### Thiết lập Telegram

1. Tạo bot mới bằng **BotFather**:
   - Mở `@BotFather` trong Telegram, gửi `/newbot`.
   - Đặt tên hiển thị, ví dụ `Hoang Form Notify`.
   - Đặt username duy nhất kết thúc bằng `bot`, ví dụ `hoang_form_notify_bot` nếu chưa có người dùng.
   - Lưu bot token BotFather cấp trực tiếp vào Telegram credential trong n8n. Không gửi token qua chat, không ghi vào Code node, sticky note hoặc Git.
2. Hoang đã mở bot và gửi `/start`, nên bot có thể nhắn vào chat cá nhân.
3. Trong n8n, tạo Telegram credential và dán bot token trực tiếp tại đó.
4. Lấy `chat_id` bằng một workflow tạm chỉ gồm **Telegram Trigger**:
   - Chọn Telegram credential vừa tạo và chạy **Listen for test event**.
   - Gửi một tin nhắn bất kỳ cho bot, ví dụ `ping`.
   - Trong dữ liệu trigger nhận được, lấy giá trị `message.chat.id`.
   - Dừng workflow tạm sau khi lấy xong; không để workflow tạm hoạt động lâu dài nếu bot chỉ dùng để gửi thông báo.
5. Dùng `chat_id` đó trong node **Telegram → Send Message** của sub-workflow thông báo và workflow lỗi.
6. Gửi tin nhắn kiểm thử từ n8n trước khi nối vào workflow chính.
7. Dùng văn bản thuần cho bản đầu tiên. Nếu dùng HTML/Markdown, phải thoát các ký tự đặc biệt trong dữ liệu form để tránh lỗi định dạng hoặc chèn định dạng ngoài ý muốn.
8. Giới hạn độ dài nội dung đưa vào Telegram; nội dung đầy đủ vẫn nằm trong Google Sheets. Tin nhắn quá dài cần cắt ngắn kèm mã lượt gửi.
9. Cảnh báo lỗi vận hành gửi vào cùng chat cá nhân, nhưng dùng tiêu đề phân biệt rõ, ví dụ `⚠️ Lỗi workflow form`, để không nhầm với lượt gửi mới.

## 8. Xử lý lỗi

Tạo workflow riêng `error_handler`:

```text
Error Trigger
    ↓
Edit Fields: lấy workflow, node, execution ID, thời gian, thông báo lỗi
    ↓
Gửi cảnh báo tới kênh vận hành
    ↓
Ghi log vào sheet Errors hoặc hệ thống log
```

### Quy tắc retry

- Lỗi tạm thời của Google Sheets/kênh thông báo: retry tối đa 3 lần với khoảng chờ tăng dần.
- Dữ liệu không hợp lệ: không retry; ghi log và trả lỗi rõ ràng.
- Ghi Sheets thành công nhưng gửi thông báo thất bại: giữ dòng dữ liệu, đặt `notification_status = failed`, không ghi lại dòng mới khi retry thông báo.
- Cảnh báo lỗi phải chứa tên workflow, node lỗi, thời gian và execution ID; không chứa toàn bộ dữ liệu form nếu dữ liệu nhạy cảm.

## 9. Credentials và bảo mật

- Google Sheets dùng OAuth2 credential trong n8n, cấp quyền tối thiểu cho đúng bảng tính.
- Bot token Telegram lưu trong hệ thống credentials của n8n, không gửi qua chat và không ghi vào Code node, sticky note hoặc Git.
- Đường dẫn form production là công khai với người có liên kết; giới hạn độ dài từng trường và kiểm tra lại dữ liệu phía workflow.
- Nếu form được chia sẻ rộng rãi, cần bổ sung chống spam bằng CAPTCHA, honeypot, giới hạn tần suất ở tầng gateway/reverse proxy hoặc kiểm tra bổ sung trong workflow, tùy môi trường n8n đang dùng.
- Không chia sẻ workflow JSON đã xuất nếu trong đó có thông tin nhạy cảm; kiểm tra trước khi đưa vào Git.

## 10. Kiểm thử trước khi kích hoạt

Ghim dữ liệu mẫu vào trigger và kiểm tra tối thiểu các trường hợp:

1. Lượt gửi hợp lệ: ghi đúng một dòng, gửi đúng một thông báo.
2. Thiếu họ tên/email/nội dung: không ghi Sheets, không gửi thông báo.
3. Email sai định dạng: bị chặn ở bước kiểm tra.
4. Gửi lại cùng `submission_id`: không tạo dòng trùng, không thông báo lại.
5. Số điện thoại bắt đầu bằng 0: Sheets giữ nguyên số 0.
6. Google Sheets lỗi tạm thời: retry và cảnh báo qua error workflow.
7. Ghi Sheets thành công nhưng thông báo lỗi: dòng vẫn tồn tại, trạng thái thông báo là `failed`.
8. Nội dung dài hoặc chứa ký tự đặc biệt: không làm hỏng cấu trúc dòng/thông báo.

## 11. Quản lý phiên bản

- Đặt tên workflow: `form_to_sheets_notify_v1`.
- Đặt tên sub-workflow: `notify_new_submission_telegram`.
- Đặt tên workflow lỗi: `error_handler`.
- Dùng sticky note ghi mục đích, đầu vào, đầu ra, chủ sở hữu và cách tạm dừng/retry.
- Xuất workflow JSON vào Git sau mỗi thay đổi đã kiểm thử, kèm README ngắn.
- Không sửa trực tiếp bản đang chạy cho thay đổi lớn; nhân bản, kiểm thử rồi thay thế.

## 12. Yêu cầu n8n tự lưu trữ

- Form production cần tên miền công khai qua **HTTPS** và reverse proxy; không chia sẻ form qua địa chỉ IP/HTTP hoặc cổng nội bộ của n8n.
- Cấu hình đúng host/protocol và URL webhook công khai của phiên bản n8n đang dùng (`N8N_WEBHOOK_URL` ở bản mới; một số bản cũ dùng `WEBHOOK_URL`) để đường dẫn form và OAuth callback không trỏ về `localhost`.
- Đặt `GENERIC_TIMEZONE=Asia/Ho_Chi_Minh` và `TZ=Asia/Ho_Chi_Minh`.
- Đặt `N8N_ENCRYPTION_KEY` cố định, lưu bản sao an toàn ngoài máy chủ. Mất khóa này thì credentials đã mã hóa trong cơ sở dữ liệu không khôi phục được.
- Sao lưu định kỳ cơ sở dữ liệu, volume dữ liệu n8n và cấu hình triển khai; kiểm tra khôi phục trên môi trường thử, không chỉ kiểm tra file sao lưu tồn tại.
- Chỉ mở cổng cần thiết ra Internet; giao diện quản trị n8n phải có tài khoản mạnh, xác thực hai lớp nếu phiên bản/hạ tầng hỗ trợ, và giới hạn truy cập khi có thể.
- Giới hạn tần suất gửi form và kích thước yêu cầu ở reverse proxy để giảm spam/lạm dụng.
- Theo dõi tình trạng dịch vụ, dung lượng đĩa, log lỗi và thời gian lưu execution data. Execution data có thể chứa dữ liệu form, nên đặt thời gian lưu ngắn phù hợp và hạn chế người xem.
- Ghim phiên bản n8n đang chạy, đọc ghi chú phát hành và sao lưu trước khi cập nhật; không tự cập nhật thẳng lên bản mới nhất trên môi trường thật.
- Google Sheets OAuth và Telegram bot token vẫn lưu trong credentials của n8n, không đặt trực tiếp trong workflow, sticky note hoặc Git.

## 13. Thông tin cần chốt để dựng bản thật

1. Dựng workflow chính, workflow thông báo Telegram và workflow lỗi theo hướng dẫn từng node.
2. Kiểm thử toàn bộ bằng Test URL trước khi kích hoạt.
