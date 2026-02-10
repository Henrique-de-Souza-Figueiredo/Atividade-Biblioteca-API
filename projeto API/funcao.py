from flask_bcrypt import generate_password_hash, check_password_hash
from flask import Flask, jsonify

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


