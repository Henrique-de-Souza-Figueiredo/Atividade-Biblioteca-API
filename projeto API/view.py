from flask import Flask, jsonify, request
from main import app,con

@app.route("/listar_livros",methods=['GET'])
def listar_livros():
    try:
        cur = con.cursor()
        cur.execute('SELECT id, titulo, autor, ano FROM livros')
        livros = cur.fetchall()
        livros_lista= []
        for livro in livros:
            livros_lista.append({
                'id': livro[0],
                'titulo': livro[1],
                'autor': livro[2],
                'ano': livro[3]
            })

        return jsonify(mensagem='Lista de livros', livros=livros_lista)

    except Exception as e:
        return jsonify({"message":"Erro ao consultar o banco de dados: {e}"})
    finally:
        cur.close()


@app.route('/criar_livro',methods=['POST'])
def criar_livro():
    try:
        dados = request.get_json()

        titulo= dados.get('titulo')
        autor= dados.get('autor')
        ano= dados.get('ano')

        cur = con.cursor()
        cur.execute('select 1 from livros where titulo = ?',(titulo,))
        if cur.fetchone():
            return jsonify({"message":"Livro ja cadastrado"}), 400

        cur.execute("""INSERT INTO livros (titulo, autor, ano)
                        values(?,?,?)""",(titulo,autor, ano))

        con.commit()
        return jsonify({
            "message":"Livro cadastrado com sucesso",
            'livro':{
            "titulo":titulo,
            "autor":autor,
            "ano":ano
        }
        }), 201

    except Exception as e:
        return jsonify({"message":"Erro ao cadastrar livro"}), 500
    finally:
        cur.close()

@app.route('/editar_livro/<int:id>', methods=['PUT'])
def editar_livro(id):
    cur = con.cursor()
    cur.execute("""select id, titulo, autor, ano
                    from livros
                    where id = ?""",(id,))
    tem_livro = cur.fetchone()

    if not tem_livro:
        cur.close()
        return jsonify({"error":"Livro não encontrado"}), 404

    dados = request.get_json()
    titulo = dados.get('titulo')
    autor = dados.get('autor')
    ano = dados.get('ano')

    cur.execute("""UPDATE livros SET titulo =?, autor =?, ano =? WHERE id = ?"""
                ,(titulo,autor,ano, id))
    con.commit()
    cur.close()
    return jsonify({"message":"Livro atualizado com sucesso",
                    "livro":{
                    "id": id,
                    "titulo": titulo,
                    "autor": autor,
                    "ano": ano
                    }
                })

@app.route('/deletar_livros/<int:id>', methods=['DELETE'])
def deletar_livros(id):
    cur = con.cursor()
    cur.execute('select 1 from livros where id = ?',(id,))
    if not cur.fetchone():
        cur.close()
        return jsonify({"error":"livro não encontrado"}),404

    cur.execute('delete from livros where id = ?', (id,))
    con.commit()
    cur.close()
    return jsonify({"message":"Livro deletado com sucesso",'id_livro':id})

