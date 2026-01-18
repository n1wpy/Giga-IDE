from flask import Flask, render_template_string, request, jsonify
import requests
import uuid
import urllib3

# Отключаем предупреждения об отсутствии SSL-сертификатов (если не установлены сертификаты Минцифры)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = Flask(__name__)

# ТВОИ ДАННЫЕ
AUTH_KEY = "MDE5YWRmZmItM2Q1ZS03NTI1LTllODktYTg1ODQyYjU2Yzg1OmFkMzVjMmIzLThlYTktNDI3OS1hNWNiLTk1NmIwYThhNmJkNA=="

def get_giga_token():
    url = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
    payload = 'scope=GIGACHAT_API_PERS'
    headers = {
        'Content-Type': 'application/x-www-form-urlencoded',
        'Accept': 'application/json',
        'RqUID': str(uuid.uuid4()),
        'Authorization': f'Bearer {AUTH_KEY}'
    }
    # verify=False игнорирует ошибки сертификатов
    response = requests.post(url, headers=headers, data=payload, verify=False)
    return response.json()['access_token']

@app.route('/')
def index():
    return render_template_string('''
<!DOCTYPE html>
<html>
<head>
    <title>GigaIDE Python Edition</title>
    <style>
        body { margin: 0; background: #1e1e1e; color: white; font-family: sans-serif; }
        .toolbar { padding: 10px; background: #333; display: flex; gap: 10px; }
        #editor { height: calc(100vh - 100px); width: 100%; }
        button { background: #0078d4; color: white; border: none; padding: 10px 20px; cursor: pointer; border-radius: 4px; }
        button:disabled { background: #555; }
        #status { font-size: 12px; color: #aaa; margin-left: 10px; align-self: center; }
    </style>
</head>
<body>
    <div class="toolbar">
        <button id="askBtn" onclick="askGiga()">Спросить GigaChat</button>
        <div id="status">Готов к работе</div>
    </div>
    <div id="editor"></div>

    <script src="https://cdnjs.cloudflare.com/ajax/libs/monaco-editor/0.36.1/min/vs/loader.min.js"></script>
    <script>
        let editor;
        require.config({ paths: { 'vs': 'https://cdnjs.cloudflare.com/ajax/libs/monaco-editor/0.36.1/min/vs' }});
        require(['vs/editor/editor.main'], function() {
            editor = monaco.editor.create(document.getElementById('editor'), {
                value: "def fix_me():\\n    print('Забыл закрыть скобку'",
                language: 'python',
                theme: 'vs-dark',
                automaticLayout: true
            });
        });

        async function askGiga() {
            const btn = document.getElementById('askBtn');
            const status = document.getElementById('status');
            const code = editor.getValue();

            btn.disabled = true;
            status.innerText = "GigaChat думает...";

            try {
                const response = await fetch('/ai', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ code: code })
                });
                const data = await response.json();
                
                if (data.error) throw new Error(data.error);

                // Выводим ответ в алерте или можно добавить панель
                alert("GigaChat: " + data.answer);
            } catch (e) {
                alert("Ошибка: " + e.message);
            } finally {
                btn.disabled = false;
                status.innerText = "Готов";
            }
        }
    </script>
</body>
</html>
''')

@app.route('/ai', method=['POST'])
def ai_proxy():
    try:
        user_code = request.json.get('code')
        token = get_giga_token()
        
        url = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"
        payload = {
            "model": "GigaChat",
            "messages": [
                {"role": "user", "content": f"Исправь или улучши этот код:\n{user_code}"}
            ]
        }
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {token}'
        }
        
        response = requests.post(url, headers=headers, json=payload, verify=False)
        result = response.json()
        return jsonify({"answer": result['choices'][0]['message']['content']})
    except Exception as e:
        return jsonify({"error": str(e)})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
