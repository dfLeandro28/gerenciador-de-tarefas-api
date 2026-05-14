from flask import Flask, jsonify, request
import mysql.connector

app = Flask(__name__)

db_config = {
    'host': '127.0.0.1',       # Geralmente localhost se estiver na sua máquina
    'user': 'root',            # Seu usuário do MySQL (ex: root)
    'password': '',            # Sua senha do MySQL
    'database': 'banco_apis'   # O nome do banco que você criou
    }

def conectar_banco():
    return mysql.connector.connect(**db_config)
#----------
#GET: listar todas as tarefas 
@app.route('/tarefas', methods=['GET'])
def listar_tarefas():
    conn = connectar_banco()
    cursor = conn.cursor(dictionary=True)

    cursor.execute('SELECT * FROM tarefas')
    tarefas = cursor.fetchall()

    cursor.close()
    conn.close()
    #tempo de estudo 1:29:00
    

    return jsonify(tarefas), 200 

#=======
# POST: Criar uma nova tarefa 
@app.route('/tarefas', methods=['POST'])
def criar_tarefa():
    dados = request.get_json()
    
    #gera um novo ID
    if tarefas:
        novo_id = max(tarefa['id'] for tarefa in tarefas) + 1
    else:
        novo_id = 1

    nova_tarefa = {
        "id": novo_id,
        "titulo": dados.get('titulo', 'sem titulo'),
        "concluido": False
    }

    tarefas.append(nova_tarefa)
    return jsonify(nova_tarefa), 201


#=======
#GET: Buscar uma tarefa especifica com ID
@app.route('/tarefas/<int:id>', methods=['GET'])
def obter_tarefa(id):
    #procurar tarefa na lista
    for tarefa in tarefas:
        if tarefa['id'] == id:
            return jsonify(tarefa), 200
        
    # Se o loop terminar e não encontrar nada:
    return jsonify({"erro": "Tarefa não encontrada"}), 404

# PUT: Atualizar uma tarefa existente
@app.route('/tarefas/<int:id>', methods=['PUT'])
def atualizar_tarefa(id):
    dados = request.get_json()

    for tarefa in tarefas:
        if tarefa['id']== id:

            # Atualiza os dados se eles foram enviados na requisição, 
            # senão mantém o valor atual
            if 'titulo' in dados:
                tarefa['titulo'] = dados['titulo']
            if 'concluida' in dados:
                tarefa['concluida'] = dados['concluida']

            return jsonify(tarefa), 200

    return jsonify({"erro": "Tarefa não encontrada"}), 404

# ---------------------------------------------------------
# DELETE: Deletar uma tarefa
@app.route('/tarefas/<int:id>', methods=['DELETE'])
def deletar_tarefa(id):
    global tarefas
    # Verifica se a tarefa existe antes de tentar deletar
    tarefa_existente = any(tarefa['id'] == id for tarefa in tarefas)

    if not tarefa_existente:
        return jsonify({"erro": "Tarefa não encontrada"}), 404
    
   # Recria a lista incluindo apenas as tarefas com ID diferente do solicitado
    tarefas = [tarefa for tarefa in tarefas if tarefa['id'] != id] 

    return '', 204

# ---------------------------------------------------------
# Executa a aplicação        

if __name__ == '__main__':
    app.run(debug=True)
