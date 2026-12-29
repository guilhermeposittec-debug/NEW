import os
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Permite que o seu site envie dados para cá

PASTA_FOTOS = 'fotos_recebidas'
os.makedirs(PASTA_FOTOS, exist_ok=True)

@app.route('/salvar-do-drive', methods=['POST'])
def salvar_do_drive():
    dados = request.json
    access_token = dados.get('access_token')
    arquivos = dados.get('arquivos', [])

    if not access_token or not arquivos:
        return jsonify({'erro': 'Token ou lista de arquivos ausente'}), 400

    headers = {'Authorization': f'Bearer {access_token}'}
    salvos = []

    for arq in arquivos:
        file_id = arq.get('id')
        nome_original = arq.get('name', f'{file_id}.jpg')

        # Usa o ID no início do nome para não sobrescrever arquivos com o mesmo nome
        nome_seguro = f"{file_id}_{nome_original}"
        caminho_destino = os.path.join(PASTA_FOTOS, nome_seguro)

        # Se já baixamos essa foto antes, pula para economizar tempo
        if os.path.exists(caminho_destino):
            continue

        # URL oficial da API do Google Drive para baixar o arquivo real (?alt=media)
        url_download = f'https://www.googleapis.com/drive/v3/files/{file_id}?alt=media'
        resposta = requests.get(url_download, headers=headers)

        if resposta.status_code == 200:
            with open(caminho_destino, 'wb') as f:
                f.write(resposta.content)
            salvos.append(nome_seguro)

    return jsonify({
        'mensagem': 'Arquivos sincronizados com sucesso!',
        'novos_salvos': len(salvos),
        'total_recebido': len(arquivos)
    })

if __name__ == '__main__':
    print("Servidor rodando em http://localhost:5000")
    app.run(port=5000, debug=True)
