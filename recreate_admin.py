#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para recriar o usuário administrador
Útil quando há problemas com hash de senha
"""

import sys
import os

# Adiciona o diretório pai ao path
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from app.config import settings
from app.oracle_client import oracle_client
from app.repositories.users import user_repository
import asyncio

async def recreate_admin():
    """Recria o usuário administrador"""
    
    print("\n" + "="*60)
    print("🔄 RECRIAR USUÁRIO ADMINISTRADOR")
    print("="*60)
    
    admin_email = settings.app_admin_mail
    admin_pass = settings.app_admin_pwd
    
    print(f"\n📧 Email: {admin_email}")
    print(f"🔑 Senha: {admin_pass}")
    
    # Remove usuário existente
    print(f"\n🗑️  Removendo usuário existente...")
    try:
        sql_delete = "DELETE FROM users WHERE email = :1"
        await oracle_client.execute(sql_delete, [admin_email])
        print(f"✅ Usuário removido (se existia)")
    except Exception as e:
        print(f"⚠️  Aviso ao remover: {e}")
    
    # Cria novo usuário
    print(f"\n👤 Criando novo usuário admin...")
    try:
        user_id = await user_repository.create_user(
            email=admin_email,
            password=admin_pass,
            is_admin=True,
            is_approved=True
        )
        
        if user_id:
            print(f"✅ Admin criado com sucesso!")
            print(f"   ID: {user_id}")
            print(f"\n🎉 Pronto! Agora você pode fazer login com:")
            print(f"   Email: {admin_email}")
            print(f"   Senha: {admin_pass}")
            return True
        else:
            print(f"❌ Erro ao criar admin")
            return False
            
    except Exception as e:
        print(f"❌ Erro: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("\n🚀 Iniciando recriação do admin...")
    
    success = asyncio.run(recreate_admin())
    
    print("\n" + "="*60)
    if success:
        print("✅ SUCESSO! Admin recriado.")
    else:
        print("❌ FALHOU! Verifique os erros acima.")
    print("="*60 + "\n")
    
    sys.exit(0 if success else 1)
