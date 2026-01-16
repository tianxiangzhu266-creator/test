# 同事文件共享小程序

这是一个轻量级的文件共享小程序，支持同事之间上传、下载和删除共享文件。

## 功能
- 上传常见办公或图片格式的文件
- 列表展示已共享文件
- 一键下载或删除文件

## 本地运行
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

启动后访问：`http://localhost:5000`

## 说明
- 默认上传目录为 `uploads/`
- 单个文件最大 25MB，可在 `app.py` 中调整
- 建议生产环境中配置专用密钥 `FILESHARE_SECRET`
