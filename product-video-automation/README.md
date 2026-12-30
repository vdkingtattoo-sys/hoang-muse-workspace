# Product Video Automation

Quy trình tự động:

```text
Brief
  -> thu thập nguồn sản phẩm/đối thủ
  -> phân tích USP, pain point và proof point
  -> tạo 3 concept và chọn concept
  -> viết script/storyboard/caption
  -> chạy guardrail claim
  -> con người duyệt
  -> render preview FFmpeg
```

## Trạng thái

- Đã triển khai: API, CLI, ingest URL, fallback heuristic, tích hợp LLM OpenAI-compatible, script/storyboard, guardrail, file SRT, render preview FFmpeg.
- Chưa triển khai: human review UI, voiceover AI, asset tự động, publish social và analytics.
- Mới kiểm tra tĩnh/pipeline unit test; chưa chạy với n8n thật hoặc FFmpeg trên máy host.

## Chạy nhanh

Yêu cầu Python 3.11+.

```bash
cd product-video-automation
python3 -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"
pytest -q
product-video run data/sample-brief.json
```

Sau khi tạo dự án:

```bash
product-video approve loai-bo-mo-ban-kho-tay
product-video render loai-bo-mo-ban-kho-tay
```

Nếu chạy trong Docker:

```bash
cp config.example.txt .env
touch .env
docker compose up --build -d
curl http://localhost:8000/health
```

## API

| Method | Endpoint | Mô tả |
|---|---|---|
| GET | `/health` | Kiểm tra dịch vụ |
| POST | `/v1/projects` | Tạo brief và chạy phân tích |
| POST | `/v1/projects/{project_id}/approve` | Duyệt thủ công |
| POST | `/v1/projects/{project_id}/render` | Render preview sau duyệt |

Ví dụ:

```bash
curl -X POST http://localhost:8000/v1/projects \
  -H 'Content-Type: application/json' \
  -d @data/sample-brief.json
```

Mỗi dự án nằm trong `output/<project-id>/`:

- `brief.json`: brief đã chuẩn hóa
- `research.json`: nguồn và dữ liệu thu thập
- `script.json`: concepts và kịch bản
- `storyboard.json`: beat và khung thời gian
- `captions.srt`: phụ đề
- `manifest.json`: trạng thái và audit trail
- `preview.mp4`: video preview sau duyệt

## Kết nối LLM

Pipeline hoạt động ngay bằng heuristic khi chưa cấu hình LLM. Để dùng LLM OpenAI-compatible, cấu hình:

```dotenv
LLM_API_URL=https://api.example.com/v1/chat/completions
LLM_MODEL=gpt-4o-mini
```

Truyen `LLM_API_KEY` qua secret cua moi truong hoac dich vu chay. Khong luu khoa vao file template, README, hoac commit. Khi API khong cau hinh hoac goi that bai, pipeline tu dung fallback va ghi `_llm_error`.
Truyền khóa của bạn qua `LLM_API_KEY` trong biến môi trường hoặc secrets của môi trường triển khai; không commit khóa thật. Khi API không cấu hình hoặc gọi thất bại, pipeline tự dùng fallback và ghi `_llm_error`.

## Quy tắc an toàn

- Không render khi manifest chưa ở trạng thái `approved`.
- Claim trong `disallowed_claims` làm dự án bị rejected.
- Mọi số liệu ngoài brief cần có nguồn trong `research.sources`.
- Mẫu render là text preview, không tự động tạo claim hoặc voiceover.
- Asset, logo, stock footage và voice cần xác minh quyền sử dụng trước khi xuất bản.
- Không tự đăng quảng cáo; pipeline dừng ở preview và manifest chờ người duyệt.

## n8n

Import `n8n/product-video-pipeline.json`. Workflow mẫu nhận `POST /webhook/product-video-brief`, gọi API, và trả `project_id`, `status`, `directory`, các cảnh báo review.

Sau khi import:

1. Đặt `PRODUCT_VIDEO_API_URL` trong environment n8n hoặc để URL Docker mặc định.
2. Kích hoạt workflow để lấy Production URL.
3. Gửi brief bằng JSON POST.
4. Dùng endpoint `/approve` sau khi người duyệt xác nhận.
5. Gọi `/render` rồi lấy `preview.mp4` trong thư mục volume.
