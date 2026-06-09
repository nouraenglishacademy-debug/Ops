import os
import zipfile
import uuid
from flask import Flask, request, render_template_string, send_from_directory, jsonify

app = Flask(__name__)
UPLOAD_FOLDER = 'hosted_sites'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

SITE_DATA = {}

# واجهة الرفع الرئيسية (HTML)
INDEX_HTML = '''
<!doctype html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>TinyHost Clone - الاستضافة الذكية</title>
    <style>
        :root { --main-pink: #ff66a3; --light-pink: #fff0f5; --dark-pink: #e04d8b; --white: #ffffff; --gray: #f8f9fa; }
        body { font-family: 'Segoe UI', Tahoma, sans-serif; background-color: var(--gray); margin: 0; padding: 0; display: flex; flex-direction: column; align-items: center; min-height: 100vh; padding-top: 80px; box-sizing: border-box; }
        .marquee-container { width: 100%; background-color: var(--main-pink); color: var(--white); padding: 10px 0; font-weight: bold; font-size: 1.1rem; position: fixed; top: 0; left:0; z-index: 1000; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .card { background-color: var(--white); border-radius: 20px; box-shadow: 0 10px 30px rgba(255, 102, 163, 0.1); padding: 40px; width: 90%; max-width: 500px; text-align: center; border: 2px solid var(--light-pink); margin-bottom: 20px; box-sizing: border-box; }
        h2 { color: var(--dark-pink); margin-bottom: 10px; font-size: 1.8rem; }
        p.subtitle { color: #777; font-size: 0.9rem; margin-bottom: 30px; }
        .file-drop-area { border: 2px dashed var(--main-pink); background-color: var(--light-pink); padding: 30px 20px; border-radius: 15px; cursor: pointer; transition: 0.3s; margin-bottom: 20px; }
        .file-drop-area:hover { background-color: #ffe4ee; }
        .file-input { width: 100%; outline: none; }
        .btn-upload { background-color: var(--main-pink); color: var(--white); border: none; padding: 12px 30px; font-size: 1rem; font-weight: bold; border-radius: 25px; cursor: pointer; width: 100%; transition: 0.3s; box-shadow: 0 5px 15px rgba(255, 102, 163, 0.3); }
        .btn-upload:hover { background-color: var(--dark-pink); transform: translateY(-2px); }
        
        #editor-container { display: none; width: 90%; max-width: 700px; background: white; padding: 25px; border-radius: 20px; border: 2px solid var(--light-pink); box-shadow: 0 10px 30px rgba(0,0,0,0.05); margin-bottom: 30px; box-sizing: border-box; }
        textarea { width: 100%; height: 250px; font-family: 'Courier New', monospace; direction: ltr; text-align: left; padding: 15px; border-radius: 10px; border: 1px solid #ccc; font-size: 14px; box-sizing: border-box; resize: vertical; }
        .input-code { width: 100%; padding: 12px; margin: 15px 0; border: 1px solid var(--main-pink); border-radius: 10px; box-sizing: border-box; font-size: 1rem; text-align: center; }
        
        .success-card { display: none; background-color: var(--white); border-radius: 20px; padding: 40px; width: 90%; max-width: 500px; text-align: center; border: 2px solid #28a745; box-shadow: 0 10px 30px rgba(0,0,0,0.05); box-sizing: border-box; }
        .link-box { background: #f0fcf4; border: 1px dashed #28a745; padding: 15px; border-radius: 10px; margin: 15px 0; font-weight: bold; word-break: break-all; }
        .admin-box { background: #fff0f5; border: 1px dashed var(--main-pink); padding: 15px; border-radius: 10px; margin: 15px 0; font-weight: bold; word-break: break-all; }
    </style>
</head>
<body>
    <div class="marquee-container">
        <marquee behavior="scroll" direction="right" scrollamount="8">
            ✨ نورة تمر من هنا... أهلاً بك في منصة TinyHost الاستضافة الفورية والمفتوحة للعالم! ✨
        </marquee>
    </div>

    <div class="card" id="upload-card">
        <h2>تيني هوست المطور 🌸</h2>
        <p class="subtitle">ارفع ملف موقعك، عَدِّله، وانشره فوراً برابط مباشر لكل الناس</p>
        <form id="upload-form" onsubmit="handleUpload(event)">
            <div class="file-drop-area">
                <input class="file-input" type="file" id="fileInput" accept=".html,.htm,.zip" required>
            </div>
            <button type="submit" class="btn-upload">المعاينة والتعديل قبل النشر</button>
        </form>
    </div>

    <div id="editor-container">
        <h3 style="color: var(--dark-pink); text-align: right;">📝 تعديل الأكواد قبل النشر:</h3>
        <textarea id="codeEditor"></textarea>
        
        <h3 style="color: var(--dark-pink); text-align: right; margin-top: 20px;">🔒 اختر كود سري لإدارة الموقع (PIN):</h3>
        <input type="text" id="sitePin" class="input-code" placeholder="أدخل كود PIN جديد وفريد (مثال: 8844)" required>
        
        <input type="hidden" id="uploadedFilename">
        <button class="btn-upload" onclick="saveAndPublish()">حفظ ونشر الموقع فوراً 🚀</button>
    </div>

    <div class="success-card" id="success-card">
        <h2 style="color: #28a745;">🎉 تم نشر موقعك بنجاح!</h2>
        <p style="color: #555; text-align: right;">موقعك الآن حي على الإنترنت وجاهز للاستخدام:</p>
        
        <div style="text-align: right; font-weight: bold; color: #333;">🌐 رابط الموقع المباشر (شارك هذا مع الناس):</div>
        <div class="link-box"><a id="public-link" href="#" target="_blank">🔗 جاري التوليد...</a></div>
        
        <div style="text-align: right; font-weight: bold; color: var(--dark-pink); margin-top: 20px;">🔐 رابط لوحة إدارة موقعك (سري وخاص بك):</div>
        <div class="admin-box"><a id="admin-link" href="#" target="_blank">⚙️ جاري التوليد...</a></div>
        
        <button class="btn-upload" style="background-color: #333; margin-top: 20px;" onclick="location.reload()">رفع موقع جديد</button>
    </div>

    <script>
        function handleUpload(e) {
            e.preventDefault();
            const fileInput = document.getElementById('fileInput');
            const file = fileInput.files[0];
            if (!file) return;

            const formData = new FormData();
            formData.append('file', file);

            fetch('/process-preview', { method: 'POST', body: formData })
            .then(res => res.json())
            .then(data => {
                if(data.success) {
                    document.getElementById('upload-card').style.display = 'none';
                    document.getElementById('editor-container').style.display = 'block';
                    document.getElementById('codeEditor').value = data.content;
                    document.getElementById('uploadedFilename').value = data.filename;
                } else { alert("خطأ: " + data.message); }
            });
        }

        function saveAndPublish() {
            const content = document.getElementById('codeEditor').value;
            const pin = document.getElementById('sitePin').value;
            const filename = document.getElementById('uploadedFilename').value;

            if(!pin) { alert("رجاءً حدد كود سري للموقع!"); return; }

            fetch('/publish-site', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ content: content, pin: pin, filename: filename })
            })
            .then(res => res.json())
            .then(data => {
                if(data.success) {
                    document.getElementById('editor-container').style.display = 'none';
                    document.getElementById('success-card').style.display = 'block';
                    
                    const baseUrl = window.location.origin;
                    document.getElementById('public-link').href = baseUrl + data.public_url;
                    document.getElementById('public-link').innerText = baseUrl + data.public_url;
                    
                    document.getElementById('admin-link').href = baseUrl + data.admin_url;
                    document.getElementById('admin-link').innerText = baseUrl + data.admin_url;
                } else {
                    alert(data.message);
                }
            });
        }
    </script>
</body>
</html>
'''

VERIFY_PIN_HTML = '''
<!doctype html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <title>لوحة إدارة الموقع</title>
    <style>
        body { font-family: sans-serif; background: #fff0f5; display: flex; align-items: center; justify-content: center; height: 100vh; margin:0; }
        .box { background: white; padding: 40px; border-radius: 20px; box-shadow: 0 10px 25px rgba(0,0,0,0.05); text-align: center; border: 2px solid #ff66a3; width: 90%; max-width: 450px; }
        input { padding: 12px; font-size: 1.1rem; text-align: center; border-radius: 10px; border: 1px solid #ff66a3; width: 80%; margin-bottom: 20px; }
        button { background: #ff66a3; color: white; border: none; padding: 10px 25px; font-size: 1rem; border-radius: 20px; cursor: pointer; font-weight: bold; width: 100%; margin-bottom: 10px; }
        textarea { width: 100%; height: 200px; font-family: monospace; direction: ltr; text-align: left; margin-bottom: 15px; border-radius: 8px; padding: 10px;}
    </style>
</head>
<body>
    <div class="box">
        <h2 style="color: #e04d8b;">⚙️ لوحة التحكم السرية بالموقع</h2>
        
        {% if not authorized %}
            <p style="color: #666;">أدخل كود الـ PIN لتتمكن من التعديل أو قفل الموقع:</p>
            <form method="POST">
                <input type="password" name="entered_pin" placeholder="أدخل كود PIN الإداري" required><br>
                <button type="submit">دخول لوحة التحكم</button>
            </form>
            {% if error %}<p style="color: red; font-weight: bold;">كود الخصوصية خاطئ!</p>{% endif %}
        
        {% else %}
            <p style="color: green; font-weight: bold;">✅ مرحباً بك في لوحة التعديل. حالة الموقع الحالية: ({{ status }})</p>
            <hr>
            
            <form method="POST" action="edit">
                <h3 style="text-align: right; color: #555;">📝 تعديل كود الـ HTML المباشر:</h3>
                <textarea name="new_content">{{ current_code }}</textarea>
                <button type="submit">تحديث وحفظ التعديلات فورا</button>
            </form>
            
            <form method="POST" action="toggle" style="margin-top: 15px;">
                {% if status == 'active' %}
                    <button type="submit" style="background-color: #d9534f;">🛑 إيقاف وقفل الموقع عن العامة</button>
                {% else %}
                    <button type="submit" style="background-color: #007bff;">▶️ إعادة تفعيل الموقع للزوار</button>
                {% endif %}
            </form>
            <br>
            <a href="../" target="_blank" style="color: #e04d8b; font-weight:bold; text-decoration:none;">🌐 استعراض النسخة الحية للموقع للمشاهدين ←</a>
        {% endif %}
    </div>
</body>
</html>
'''

AD_HEADER_HTML = '''
<div id="tinyhost-ad-bar" style="
    width: 100%; background-color: #ff66a3; color: white; text-align: center; 
    padding: 12px 0; font-family: 'Segoe UI', sans-serif; font-size: 14px; font-weight: bold;
    box-shadow: 0 4px 10px rgba(0,0,0,0.15); position: relative; z-index: 999999;
    display: flex; justify-content: space-between; align-items: center;
    box-sizing: border-box; padding-left: 20px; padding-right: 20px; direction: rtl;
">
    <div>🌸 مستضاف مجاناً بواسطة <strong>TinyHost Advanced</strong></div>
    <div>✨ شريط نورة المتميز ✨</div>
    <div><a href="./_admin/" style="color: white; background: rgba(255,255,255,0.2); padding: 5px 15px; border-radius: 15px; text-decoration: none; font-size: 12px;">لوحة تحكم الموقع 🛠️</a></div>
</div>
'''

@app.route('/', methods=['GET'])
def index():
    return render_template_string(INDEX_HTML)

@app.route('/process-preview', methods=['POST'])
def process_preview():
    file = request.files.get('file')
    if not file or file.filename == '':
        return jsonify({"success": False, "message": "لا يوجد ملف"})
    
    filename = file.filename
    unique_id = str(uuid.uuid4())[:8]
    site_name = filename.rsplit('.', 1)[0] + "_" + unique_id + "_site"
    site_path = os.path.join(UPLOAD_FOLDER, site_name)
    os.makedirs(site_path, exist_ok=True)
    
    content = ""
    target_html_name = "index.html"
    
    if filename.lower().endswith(('.html', '.htm')):
        target_html_name = filename
        file.save(os.path.join(site_path, filename))
        with open(os.path.join(site_path, filename), 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            
    elif filename.lower().endswith('.zip'):
        zip_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(zip_path)
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(site_path)
            for name in zip_ref.namelist():
                if name.lower().endswith(('.html', '.htm')) and not name.startswith('__MACOSX'):
                    target_html_name = name
                    break
        os.remove(zip_path)
        with open(os.path.join(site_path, target_html_name), 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()

    return jsonify({"success": True, "content": content, "filename": f"{site_name}/{target_html_name}"})

@app.route('/publish-site', methods=['POST'])
def publish_site():
    data = request.get_json()
    content = data.get('content')
    pin = str(data.get('pin')).strip()
    filename = data.get('filename')
    
    for s_folder, s_info in SITE_DATA.items():
        if s_info.get("pin") == pin:
            return jsonify({"success": False, "message": "❌ عذراً، كلمة السر هذه مستخدمة من قبل! اختر كلمة سر أخرى."})
            
    file_full_path = os.path.join(UPLOAD_FOLDER, filename)
    with open(file_full_path, 'w', encoding='utf-8') as f:
        f.write(content)
        
    folder_name = filename.split('/')[0]
    html_file_name = filename.split('/')[1]
    
    SITE_DATA[folder_name] = {
        "pin": pin,
        "status": "active",
        "main_file": html_file_name
    }
    
    return jsonify({
        "success": True, 
        "public_url": f"/sites/{folder_name}/", 
        "admin_url": f"/sites/{folder_name}/_admin/"
    })

@app.route('/sites/<path:sitename>/')
def serve_public_site(sitename):
    site_info = SITE_DATA.get(sitename)
    if not site_info:
        return "الموقع غير مسجل حالياً!", 404
        
    if site_info['status'] != 'active':
        return "<h1 style='text-align:center; margin-top:100px; color:red;'>🛑 الموقع مغلق مؤقتاً!</h1>", 403
        
    file_full_path = os.path.join(UPLOAD_FOLDER, sitename, site_info['main_file'])
    with open(file_full_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    return AD_HEADER_HTML + content

@app.route('/sites/<path:sitename>/_admin/', methods=['GET', 'POST'])
def serve_admin_panel(sitename):
    site_info = SITE_DATA.get(sitename)
    if not site_info:
        return "الموقع غير موجود!", 404
        
    if request.method == 'POST':
        entered = str(request.form.get('entered_pin')).strip()
        if entered == site_info['pin']:
            return render_template_string(VERIFY_PIN_HTML, authorized=True, status=site_info['status'], current_code=get_code(sitename, site_info['main_file']))
        return render_template_string(VERIFY_PIN_HTML, authorized=False, error=True)
        
    return render_template_string(VERIFY_PIN_HTML, authorized=False, error=False)

@app.route('/sites/<path:sitename>/_admin/edit', methods=['POST'])
def admin_edit(sitename):
    site_info = SITE_DATA.get(sitename)
    new_code = request.form.get('new_content')
    file_full_path = os.path.join(UPLOAD_FOLDER, sitename, site_info['main_file'])
    with open(file_full_path, 'w', encoding='utf-8') as f:
        f.write(new_code)
    return render_template_string(VERIFY_PIN_HTML, authorized=True, status=site_info['status'], current_code=new_code)

@app.route('/sites/<path:sitename>/_admin/toggle', methods=['POST'])
def admin_toggle(sitename):
    site_info = SITE_DATA.get(sitename)
    site_info['status'] = 'suspended' if site_info['status'] == 'active' else 'active'
    return render_template_string(VERIFY_PIN_HTML, authorized=True, status=site_info['status'], current_code=get_code(sitename, site_info['main_file']))

@app.route('/sites/<path:sitename>/<path:filename>')
def serve_static_files(sitename, filename):
    site_info = SITE_DATA.get(sitename)
    if site_info and site_info['status'] != 'active':
        return "الموقع مغلق", 403
    return send_from_directory(os.path.join(UPLOAD_FOLDER, sitename), filename)

def get_code(sitename, main_file):
    with open(os.path.join(UPLOAD_FOLDER, sitename, main_file), 'r', encoding='utf-8', errors='ignore') as f:
        return f.read()

if __name__ == '__main__':
    # قراءة البورت الديناميكي الذي تحدده خوادم Render تلقائياً
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
