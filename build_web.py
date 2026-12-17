"""Python と GLB を埋め込み、GitHub Pages 用の HTML を生成する。"""
import base64
import io
import os
import zipfile

os.chdir(os.path.dirname(os.path.abspath(__file__)))
buffer = io.BytesIO()
with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
    archive.write("mobile/christmas.py")
    for name in sorted(os.listdir("mobile/assets")):
        if name.endswith(".glb"):
            archive.write("mobile/assets/" + name)
    archive.writestr("mobile/.pyxapp_startup_script", "christmas.py")

with open("tools/template.htm", encoding="utf-8") as source:
    template = source.read()
data = base64.b64encode(buffer.getvalue()).decode("ascii")
os.makedirs("docs", exist_ok=True)
with open("docs/index.html", "w", encoding="utf-8") as output:
    output.write(template.replace("PAYLOAD", data))
print("docs/index.html を作成しました。")
