from flask import Flask, jsonify, request
import mysql.connector

app = Flask(__name__)

# ---------------------------------------------------------
# 1. Configurações do Banco de Dados
# ---------------------------------------------------------
db_config = {
    'host': 'localhost',       
    'user': 'root',            
    'password': '',            # Senha vazia para o root padrão
    'database': 'db_tarefas', 
    'port': 3307
}

# Função para abrir a conexão com o banco
def conectar_banco():
    return mysql.connector.connect(**db_config)

# ---------------------------------------------------------
# GET: Listar TODAS as tarefas
# ---------------------------------------------------------
@app.route('/tarefas', methods=['GET'])
def listar_tarefas():
    conn = conectar_banco()
    cursor = conn.cursor(dictionary=True) # dictionary=True converte as linhas em dicionários
    
    cursor.execute('SELECT * FROM tarefas')
    tarefas = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return jsonify(tarefas), 200

# ---------------------------------------------------------
# GET: Buscar UMA tarefa específica por ID
# ---------------------------------------------------------
@app.route('/tarefas/<int:id>', methods=['GET'])
def obter_tarefa(id):
    conn = conectar_banco()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute('SELECT * FROM tarefas WHERE id = %s', (id,))
    tarefa = cursor.fetchone() # Traz apenas o primeiro resultado
    
    cursor.close()
    conn.close()
    
    if tarefa:
        return jsonify(tarefa), 200
    
    # Se tarefa for None (não encontrou no banco)
    return jsonify({"erro": "Tarefa não encontrada"}), 404

# ---------------------------------------------------------
# POST: Criar uma nova tarefa
# ---------------------------------------------------------
@app.route('/tarefas', methods=['POST'])
def criar_tarefa():
    dados = request.get_json()
    titulo = dados.get('titulo', 'Sem título')
    # Permite passar o status na criação, ou assume False como padrão
    concluida = dados.get('concluida', False) 
    
    conn = conectar_banco()
    cursor = conn.cursor()
    
    comando_sql = 'INSERT INTO tarefas (titulo, concluida) VALUES (%s, %s)'
    cursor.execute(comando_sql, (titulo, concluida))
    conn.commit() 
    
    novo_id = cursor.lastrowid # Pega o ID gerado automaticamente pelo AUTO_INCREMENT
    
    cursor.close()
    conn.close()
    
    return jsonify({"id": novo_id, "titulo": titulo, "concluida": concluida}), 201

# ---------------------------------------------------------
# PUT: Atualizar uma tarefa existente
# ---------------------------------------------------------
@app.route('/tarefas/<int:id>', methods=['PUT'])
def atualizar_tarefa(id):
    dados = request.get_json()
    
    conn = conectar_banco()
    cursor = conn.cursor(dictionary=True)
    
    # Primeiro, verificamos se a tarefa existe e pegamos os dados atuais dela
    cursor.execute('SELECT * FROM tarefas WHERE id = %s', (id,))
    tarefa_atual = cursor.fetchone()
    
    if not tarefa_atual:
        cursor.close()
        conn.close()
        return jsonify({"erro": "Tarefa não encontrada"}), 404
        
    # Se o usuário não enviou o título ou concluida na requisição, mantemos o que já estava no banco
    novo_titulo = dados.get('titulo', tarefa_atual['titulo'])
    nova_conclusao = dados.get('concluida', tarefa_atual['concluida'])
    
    # Executa a atualização
    comando_update = 'UPDATE tarefas SET titulo = %s, concluida = %s WHERE id = %s'
    cursor.execute(comando_update, (novo_titulo, nova_conclusao, id))
    conn.commit()
    
    cursor.close()
    conn.close()
    
    return jsonify({"id": id, "titulo": novo_titulo, "concluida": nova_conclusao}), 200

# ---------------------------------------------------------
# DELETE: Deletar uma tarefa
# ---------------------------------------------------------
@app.route('/tarefas/<int:id>', methods=['DELETE'])
def deletar_tarefa(id):
    conn = conectar_banco()
    cursor = conn.cursor()
    
    cursor.execute('DELETE FROM tarefas WHERE id = %s', (id,))
    conn.commit()
    
    # Verifica quantas linhas foram afetadas pelo DELETE
    linhas_afetadas = cursor.rowcount 
    
    cursor.close()
    conn.close()
    
    # Se o banco não apagou nenhuma linha, é porque o ID não existia
    if linhas_afetadas == 0:
        return jsonify({"erro": "Tarefa não encontrada"}), 404
        
    return '', 204

# ---------------------------------------------------------
# Executar a aplicação
# ---------------------------------------------------------
if __name__ == '__main__':
    app.run(debug=True)