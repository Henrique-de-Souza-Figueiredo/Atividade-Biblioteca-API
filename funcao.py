import threading
import smtplib
from email.mime.text import MIMEText
from main import app
import datetime
import jwt
senha_secreta = app.config['SECRET_KEY']

from flask_bcrypt import generate_password_hash, check_password_hash
from flask import Flask, jsonify

def gerar_token(id_usuario):
    payload = {
        'id_usuario': id_usuario,
        'timestamp': datetime.datetime.utcnow().isoformat()
    }
    print('nao gerei token')
    token = jwt.encode(payload, senha_secreta, algorithm='HS256')
    print("gerei")

    return token

def remove_bearer(token):
    if token.startswith('Bearer '):
        return token[len('Bearer '):]
    else:
        return token



def senha_forte(senha):
    numeroCaracteres = False
    letraMaiusculas = False
    letraMinusculas = False
    caracteresEspecial= False
    numero= False

    if len(senha) >= 8:
        numeroCaracteres= True

    for a in senha:
        if a.isupper():
            letraMaiusculas= True
        elif a.islower():
            letraMinusculas= True
        elif a.isdigit():
            numero=True
        elif not a.isalnum():
            caracteresEspecial= True

    if caracteresEspecial and numeroCaracteres and letraMaiusculas and numero and letraMinusculas:
        senha_criptografada = generate_password_hash(senha).decode('utf-8')
        return senha_criptografada
    else:
        return False

def enviando_email(destinatario, assunto, mensagem):
    user = "laisrscurso@gmail.com"
    senha = "fkvh zoyg pujv zpdp"

    msg = MIMEText(mensagem)
    msg['subject'] = assunto
    msg['from'] = user
    msg['to'] = destinatario


    server = smtplib.SMTP('smtp.gmail', port=587 )
    server.starttls()
    server.login(user, senha)
    server.send_message(msg)
    server.quit()



