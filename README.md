# Nguồn truyện của app Ngôn Nù

App đọc danh sách nguồn từ `plugin.json` ở gốc:

```
https://raw.githubusercontent.com/putpin/ngon_nu_extensions/main/plugin.json
```

Mỗi nguồn là một folder:

| File | Dùng để |
|---|---|
| `plugin.zip` | Gói app tải về và chạy |
| `icon.png` | Logo hiện trong app |
| `plugin.json`, `src/` | Nội dung bên trong `plugin.zip`, để xem và sửa. Nguồn có `"encrypt": true` thì `src/` đã bị mã hóa |

## Danh sách

| Tên | Folder | Phiên bản | Tác giả | Bản gốc |
|---|---|---|---|---|
| [APP] Wikidich | `wikidich-app` | 11 | vBook | [Darkrai9x/vbook-extensions](https://github.com/Darkrai9x/vbook-extensions/tree/master/wikidich-app) |
| Gấu Mèo Team | `gaumeoteam` | 1 | QuocBao | [BaoBao666888/ext-vbook-w](https://github.com/BaoBao666888/ext-vbook-w/tree/main/gaumeoteam) |
| TruyenDich.AI | `truyendich-ai` | 5 | hieu05 | [yae-miko-313/ext-vbook](https://github.com/yae-miko-313/ext-vbook/tree/main/extensions/novel/truyendich.ai) |
| Kho Truyện Chữ | `khotruyenchu` | 8 | B | [dat-bi/ext-vbook](https://github.com/dat-bi/ext-vbook/tree/main/extensions/khotruyenchu) |

## Cập nhật một nguồn

1. Thay `plugin.json`, `src/`, `icon.png` rồi nén lại thành `plugin.zip` (`plugin.json` phải nằm ngay ở gốc file ZIP):

   ```bash
   cd <folder> && rm plugin.zip && zip -r plugin.zip plugin.json icon.png src
   ```

2. Tăng `version` ở cả `<folder>/plugin.json` lẫn `plugin.json` ở gốc. App chỉ tải bản mới khi `version` ở gốc tăng.

Không đổi tên folder: app nhận diện nguồn bằng link `plugin.zip`, đổi link thì truyện đã lưu của nguồn đó không mở được nữa.
