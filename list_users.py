#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para listar todos os usuários no banco
"""

import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from app.repositories.users import user_repository

import asyncio

async def list_users():
    """Lista todos os usuários"""
    
    print("\n" + "="*60)
    print("👥 USUÁRIOS NO BANCO DE DADOS")
    print("="*60)
    
    users = await user_repository.get_all_users()
    
    if not users:
        print("\n❌ Nenhum usuário encontrado!")
        return
    
    print(f"\n📊 Total de usuários: {len(users)}\n")
    
    for user in users:
        print(f"ID: {user.get('id') or 'N/A'}")
        print(f"  📧 Email: {user.get('email')}")
        print(f"  👑 Admin: {'Sim' if user.get('is_admin') else 'Não'}")
        print(f"  ✅ Aprovado: {'Sim' if user.get('is_approved') else 'Não'}")
        print(f"  📅 Criado: {user.get('created_at')}")
        print()

if __name__ == "__main__":
    asyncio.run(list_users())
