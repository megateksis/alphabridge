# AlphaBridge - AlphaBridge Style

Backend completo para integração com Instagram usando aiograpi, similar à AlphaBridge.

## Funcionalidades

- ✅ Múltiplas contas do Instagram
- ✅ Autenticação JWT
- ✅ Webhooks para eventos
- ✅ API REST completa
- ✅ Painel administrativo web
- ✅ Sessões persistentes
- ✅ Sincronização em background
- ✅ Logs detalhados
- ✅ Docker pronto para produção

## Instalação

### Local

```bash
pip install -r requirements.txt
python run.py
```

### Docker

```bash
cp .env.example .env
# Edite o .env com suas configurações
docker-compose up -d
```

## Endpoints

### Auth
- `POST /api/auth/login` - Login
- `GET /api/auth/verify` - Verificar token

### Accounts
- `POST /api/accounts` - Criar conta
- `GET /api/accounts` - Listar contas
- `PUT /api/accounts/{id}` - Editar conta
- `DELETE /api/accounts/{id}` - Remover conta
- `POST /api/accounts/{id}/connect` - Conectar
- `POST /api/accounts/{id}/disconnect` - Desconectar
- `GET /api/accounts/{id}/status` - Status

### Instagram
- `GET /api/instagram/{id}/profile` - Perfil
- `GET /api/instagram/{id}/followers` - Seguidores
- `GET /api/instagram/{id}/following` - Seguindo
- `GET /api/instagram/{id}/medias` - Posts
- `GET /api/instagram/{id}/stories` - Stories
- `POST /api/instagram/{id}/message/send` - Enviar mensagem
- `GET /api/instagram/{id}/conversations` - Conversas
- `GET /api/instagram/{id}/conversations/{thread}/messages` - Mensagens

### Admin
- `GET /api/admin/logs` - Logs
- `GET /api/admin/stats` - Estatísticas
- `POST /api/admin/reconnect/{id}` - Reconectar

## Acesso

- API Docs: http://localhost:8000/docs
- Painel: http://localhost:8000/
- Login: admin / admin123 (altere no .env)

## Estrutura

```
app/
├── controllers/    # Lógica de negócio
├── database/       # Modelos e conexão
├── middleware/     # Auth e CORS
├── routes/         # Endpoints da API
├── services/       # Serviços (Instagram, Webhook)
├── workers/        # Tarefas em background
└── utils/          # Utilitários
```
