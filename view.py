import os
import pygal
from flask import Flask, jsonify, request, send_file, Response, make_response
from main import app,con
from funcao import *
from fpdf import FPDF
import jwt

if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])


@app.route("/listar_livros",methods=['GET'])
def listar_livros():
    token= request.cookies.get('acess_token')

    print(token)
    if not token:
        return jsonify({'mensagem': 'token de autorização necessário'}), 401
    try:
        payload = jwt.decode(token,senha_secreta,algorithms='HS256')
    except jwt.ExpiredSignatureError:
            return jsonify({'mensagem' : 'Token expirado'}),401
    except jwt.InvalidTokenError:
            return jsonify({'mensagem' : 'Token invalido'}),401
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

        titulo= request.form.get('titulo')
        autor= request.form.get('autor')
        ano= request.form.get('ano')
        imagem = request.files.get("imagem")

        cur = con.cursor()
        cur.execute('select 1 from livros where titulo = ?',(titulo,))
        if cur.fetchone():
            return jsonify({"message":"Livro ja cadastrado"}), 400

        cur.execute("""INSERT INTO livros (titulo, autor, ano)
                        values(?,?,?) RETURNING ID""",(titulo,autor, ano))

        codigo_livro = cur.fetchone()[0]

        con.commit()

        caminho_imagem= None

        if imagem:
            nome_imagem = f"{codigo_livro}.jpg"
            caminho_imagem_destino = os.path.join(app.config['UPLOAD_FOLDER'], "Livros")
            os.makedirs(caminho_imagem_destino, exist_ok=True)
            caminho_imagem = os.path.join(caminho_imagem_destino, nome_imagem)
            imagem.save(caminho_imagem)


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
                }), 200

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
    return jsonify({"message":"Livro deletado com sucesso",'id_livro':id}) ,200


@app.route('/cadastrar_usuario', methods=['POST'])
def cadastrar_usuario():
    try:
        dados = request.get_json()
        nome = dados.get('nome')
        email = dados.get('email')
        senha = dados.get('senha')

        senha_certa = senha_forte(senha)

        if senha_certa == False:
            return jsonify({'error':'Senha incorreta. A senha deve conter no minimo 8 caracteres, maiuscula, minuscula, numero e caracteres especiais'})
        else:
            senha_criptografada = senha_certa
            cur = con.cursor()
            cur.execute('SELECT 1 FROM USUARIOS WHERE EMAIL = ?', (email,))
            if cur.fetchone():
                return jsonify({'error':'email ja cadastrado'}), 400
            else:
                cur.execute("""INSERT INTO USUARIOS (Nome, Email, Senha) values (?, ?, ?)""", (nome,email,senha_criptografada))
                con.commit()
                return jsonify({'message':'Usuario cadastrado com susexo',
                                'usuario':{
                                'nome': nome,
                                'email': email
                                }
                            }), 201

    except Exception as e:
        return jsonify({'message': f'Erro ao cadastrar {e}'}),500
    finally:
        con.close()

@app.route('/login', methods=['POST'])
def login():
    try:
        dados = request.get_json()
        email = dados.get('email')
        senha = dados.get('senha')
        print(senha)
        print(email)
        cur = con.cursor()

        cur.execute('SELECT 1 FROM USUARIOS WHERE Email = ?', (email,))
        if cur.fetchone():
            cur.execute('SELECT SENHA, ID_USUARIO FROM USUARIOS WHERE Email = ?', (email,))
            infos = cur.fetchone()
            senha_guardada = infos[0]
            id = infos[1]
            if check_password_hash(senha_guardada, senha):
                token = gerar_token(id)
                print(token)
                resp = make_response(jsonify({'message': 'Login bem-sucedido'}), 200)
                resp.set_cookie('acess_token', token,
                                httponly=True,
                                secure=False,
                                samesite='Lax',
                                path='/',
                                max_age=3600)
                return resp
            else:
                return jsonify({'error':'Email ou senha incorretos'})
        else:
            return jsonify({'error':'Usuario não encontrado'})
    except Exception as e:
        return jsonify({'message':f'Erro ao realizar o login {e}'})
    finally:
        cur.close()

@app.route('/deletar_usuario/<int:id>', methods=['DELETE'])
def deletar_usuario(id):
    cur = con.cursor()
    cur.execute('select 1 from USUARIOS where id_usuario = ?', (id,))
    if not cur.fetchone():
        cur.close()
        return jsonify({"error": "Usuario não encontrado"}), 404

    cur.execute('delete from USUARIOS where id_usuario = ?', (id,))
    con.commit()
    cur.close()
    return jsonify({"message": "Usuario deletado com sucesso"}), 200


@app.route('/gerar_pdf_lista_livros', methods=['GET'])
def gerar_pdf_lista_livros():
    cur = con.cursor()
    cur.execute("SELECT id, titulo, autor, ano FROM livros")
    livros = cur.fetchall()
    cur.close()

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Arial", style='B', size=16)
    pdf.cell(200, 10, "Relatorio de Livros", ln=True, align='C')
    pdf.ln(5)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(5)
    pdf.set_font("Arial", size=12)
    for livro in livros:
        pdf.cell(200, 10, f"| ID: {livro[0]} | Titulo: {livro[1]} | Autor: {livro[2]} | Ano: {livro[3]} |", ln=True)

    contador_livros = len(livros)
    pdf.ln(10)  # Espaço antes do contador
    pdf.set_font("Arial", style='B', size=12)
    pdf.cell(200, 10, f"Total de livros cadastrados: {contador_livros}", ln=True, align='C')
    pdf_path = "relatorio_livros.pdf"
    pdf.output(pdf_path)
    return send_file(pdf_path, as_attachment=True, mimetype='application/pdf')

@app.route('/grafico')
def grafico():
    cur = con.cursor()
    try:
        cur.execute("""SELECT ano, count(*) from livros
                     group by ano
                      order by ano
                      """)
        resultado = cur.fetchall()
        cur.close
        grafico = pygal.Bar()
        grafico.title = 'quantidade de livros por ano de publicação'

        for i in resultado:
            grafico.add(str(i[0]), i[1])
        return Response(grafico.render(), mimetype='image/svg+xml')
    except Exception as e:
        return jsonify({"message": "erradao"})
    finally:
        cur.close()

@app.route('/enviar_email', methods=['POST'])
def enviar_email():
    dados = request.get_json()
    assunto = dados.get('assunto')
    mensagem = dados.get('mensagem')
    destinatario = dados.get('destinatario')

    thread = threading.Thread(target=enviando_email(), args=(destinatario, assunto, mensagem))

    thread.start()
    return jsonify({"mensagem": "enviado com sucesso"}), 200
