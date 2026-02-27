#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para criar .env corretamente sem BOM
"""

env_content = """CF_ACCOUNT_ID=88dd38392ccfc226cdbc5491900fcd3b
CF_D1_DB_ID=5cbcf36d-eb3e-4b87-824a-bcb2a329b982
CF_D1_TOKEN=m4ESPL5IGdC4Tb7Rb9vXl6HuEiCF7pn_EwcU9foX
REDIS_URL=redis://localhost:6379/0
FMP_API_KEY=TAEFwIm27TcLRFe4iJJS7Ik0qJim6ADF
APP_PORT=8000
APP_ENV=dev
APP_SECRET_KEY=sua_chave_secreta_jwt_aqui_minimo_32_caracteres
APP_ADMIN_MAIL=admin@admin.com
APP_ADMIN_PASS=Admin@123456
"""

with open('.env', 'w', encoding='utf-8') as f:
    f.write(env_content)

print("✅ Arquivo .env criado com sucesso!")
print("\nConteúdo:")
print(env_content)
