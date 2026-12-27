# Nguồn truyện của app Ngôn Nù

App đọc danh sách nguồn từ `plugin.json` ở gốc:

```
https://raw.githubusercontent.com/cuongpc97/pc_extensions/main/plugin.json
```

Mỗi nguồn là một folder:

| File | Dùng để |
|---|---|
| `plugin.zip` | Gói app tải về và chạy |
| `icon.png` | Logo của bản gốc |
| `icon-app.png` | Logo riêng của app, nếu có thì `icon` trong `plugin.json` ở gốc trỏ tới file này |
| `plugin.json`, `src/` | Nội dung bên trong `plugin.zip`, để xem và sửa. Nguồn có `"encrypt": true` thì `src/` đã bị mã hóa |

## Danh sách

| Tên | Folder | Phiên bản | Tác giả | Bản gốc |
|---|---|---|---|---|
| Wikicv | `wikidich-app` | 11 | vBook | [Darkrai9x/vbook-extensions](https://github.com/Darkrai9x/vbook-extensions/tree/master/wikidich-app) |
| Truyện Dịch AI | `truyendich-ai` | 5 | hieu05 | [yae-miko-313/ext-vbook](https://github.com/yae-miko-313/ext-vbook/tree/main/extensions/novel/truyendich.ai) |
| Kho Truyện Chữ | `khotruyenchu` | 8 | B | [dat-bi/ext-vbook](https://github.com/dat-bi/ext-vbook/tree/main/extensions/khotruyenchu) |
| SángTácViệt | `sangtacviet` | 9 | QuocBao | [BaoBao666888/ext-vbook-w](https://github.com/BaoBao666888/ext-vbook-w/tree/main/stvapp) |

## Tên hiển thị

App hiện `name` trong `plugin.json` ở gốc, không dùng tên trong `plugin.zip`. Muốn đổi tên thì chỉ sửa ở đó và giữ nguyên `plugin.zip` của bản gốc.

## Cập nhật một nguồn theo bản gốc

Dùng Claude Code: mở repo này rồi gõ `/update-extensions`. Claude liệt kê các nguồn và chỉ nâng cấp khi bạn đồng ý.

Làm bằng tay:

1. Tải `plugin.zip` mới từ link "Bản gốc" ở bảng trên, chép đè vào folder của nguồn.
2. Giải nén để cập nhật `plugin.json`, `icon.png` và `src/` của folder đó:

   ```bash
   cd <folder> && rm -r src && unzip -o plugin.zip && chmod -R u=rwX,go=rX . && find . -type f -exec chmod 644 {} +
   ```

3. Trong `plugin.json` **ở gốc**, chỉ sửa `version` cho bằng `version` trong `<folder>/plugin.json`. Giữ nguyên `name`, `path` và `icon`. App chỉ tải bản mới khi `version` này tăng.
4. Sửa phiên bản ở bảng trên, xem lại bằng `git diff` rồi mới push.

Không chép đè cả mục từ danh sách của vBook vào `plugin.json` ở gốc, vì sẽ mất tên đã đổi.

Không đổi tên folder: app nhận diện nguồn bằng link `plugin.zip`, đổi link thì truyện đã lưu của nguồn đó không mở được nữa.
