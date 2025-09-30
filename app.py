from flask import Flask, request, send_file, render_template_string
from rembg import remove
from PIL import Image
import io, zipfile, os

app = Flask(__name__)

@app.route('/')
def index():
    return render_template_string('''
    <!DOCTYPE html>
    <html>
    <head><title>批量在线抠图</title></head>
    <body>
        <h2>上传图片（可多选），批量去背景</h2>
        <form action="/upload" method="post" enctype="multipart/form-data">
            <input type="file" name="files" multiple>
            <input type="submit" value="上传">
        </form>
    </body>
    </html>
    ''')

@app.route('/upload', methods=['POST'])
def upload():
    files = request.files.getlist("files")
    if not files:
        return "没有上传文件"

    # 创建内存中的 zip
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
        for file in files:
            try:
                input_image = Image.open(file.stream).convert("RGBA")
                output_image = remove(input_image)

                img_bytes = io.BytesIO()
                output_image.save(img_bytes, format='PNG')
                img_bytes.seek(0)

                filename = os.path.splitext(file.filename)[0] + "_nobg.png"
                zip_file.writestr(filename, img_bytes.read())
            except Exception as e:
                print(f"处理 {file.filename} 出错: {e}")

    zip_buffer.seek(0)
    return send_file(zip_buffer, mimetype='application/zip',
                     as_attachment=True, download_name="results.zip")

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000)
