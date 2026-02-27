#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
📊 Script de Teste Técnico: Validação de Autenticação Oracle XE
Focado em Segurança e Integridade de Dados.
"""

import sys
import os
import asyncio

# Garante que o diretório base está no PATH para importar o módulo 'app'
sys.path.append(os.getcwd())

from app.config import settings
from app.repositories.users import user_repository
from app.auth import hash_password, verify_password
from app.oracle_client import oracle_client

async def test_oracle_connection():
    """Valida se o Pool de Conexões com o Oracle está operacional"""
    print("\n[1/3] 🏦 Verificando Conexão Oracle XE...")
    try:
        # Tenta inicializar o pool e verificar as tabelas
        success = await oracle_client.initialize_tables()
        if success:
            print(" ✅ Conexão estabelecida com sucesso!")
            return True
        else:
            print(" ❌ Falha ao inicializar tabelas ou conectar ao banco.")
            return False
    except Exception as e:
        print(f" ❌ Erro Crítico de Conexão: {e}")
        return False

async def test_admin_integrity():
    """Valida a existência e a senha do administrador no Oracle"""
    print("\n[2/3] 👤 Verificando Integridade do Admin...")
    
    admin_email = settings.app_admin_mail
    admin_pass = settings.app_admin_pwd
    
    try:
        user = await user_repository.get_user_by_email(admin_email)
        
        if not user:
            print(f" ❌ Usuário '{admin_email}' não encontrado no Oracle.")
            print("    💡 Dica: Certifique-se de que o sistema rodou ao menos uma vez para criar o admin.")
            return False
        
        print(f" ✅ Admin encontrado (ID: {user['id']})")
        
        # Validação de Hash
        print(" 🔐 Validando assinatura digital da senha...")
        if verify_password(admin_pass, user['password_hash']):
            print(" ✅ Senha validada com sucesso!")
            return True
        else:
            print(" ❌ Hash da senha não confere com o configurado no .env.")
            return False
            
    except Exception as e:
        print(f" ❌ Erro ao consultar usuários: {e}")
        return False

def test_crypto_engine():
    """Valida o motor de criptografia (bcrypt_sha256)"""
    print("\n[3/3] 🧪 Testando Motor de Criptografia...")
    test_str = "AntigravitySecret2026"
    
    try:
        hashed = hash_password(test_str)
        if verify_password(test_str, hashed):
            print(" ✅ Criptografia operando com SHA-256 + Bcrypt Salting.")
            return True
        else:
            print(" ❌ Falha na verificação de integridade criptográfica.")
            return False
    except Exception as e:
        print(f" ❌ Erro no motor de criptografia: {e}")
        return False

async def main():
    print("\n" + "="*60)
    print(" 🛡️  ANTIGRAVITY FINANCIAL ORACLE - DIAGNÓSTICO DE ACESSO")
    print("="*60)

    # Execução sequencial dos testes
    conn_ok = await test_oracle_connection()
    if not conn_ok:
        print("\n⚠️  Encerrando diagnósticos: Falha na base de dados.")
        return 1

    crypto_ok = test_crypto_engine()
    admin_ok = await test_admin_integrity()

    # Finalização
    await oracle_client.close()

    print("\n" + "="*60)
    print(" 📊 RESULTADO FINAL")
    print("="*60)
    print(f" BANCO ORACLE:    {'✅ OPERACIONAL' if conn_ok else '❌ FALHA'}")
    print(f" CRIPTOGRAFIA:    {'✅ OPERACIONAL' if crypto_ok else '❌ FALHA'}")
    print(f" ACESSO ADMIN:    {'✅ VALIDADO' if admin_ok else '❌ FALHA'}")
    print("="*60 + "\n")

    return 0 if (conn_ok and crypto_ok and admin_ok) else 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)

