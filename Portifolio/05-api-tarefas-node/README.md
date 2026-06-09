# 🚀 API REST de Tarefas (Node.js)

API REST completa com CRUD de tarefas, feita em Node.js puro (sem frameworks), com persistência em JSON.

## Como rodar
```bash
node server.js
```
Servidor sobe em `http://localhost:3000`.

## Endpoints

| Método | Rota           | Descrição                              |
|--------|----------------|----------------------------------------|
| GET    | /tarefas       | Lista todas (filtro `?concluida=true`) |
| GET    | /tarefas/:id   | Busca por ID                           |
| POST   | /tarefas       | Cria `{ "titulo": "Estudar JS" }`      |
| PUT    | /tarefas/:id   | Atualiza `{ "titulo"?, "concluida"? }` |
| DELETE | /tarefas/:id   | Remove                                 |

## Exemplos (curl)
```bash
curl -X POST http://localhost:3000/tarefas -H "Content-Type: application/json" -d '{"titulo":"Estudar Node"}'
curl http://localhost:3000/tarefas
curl -X PUT http://localhost:3000/tarefas/1 -d '{"concluida":true}'
curl -X DELETE http://localhost:3000/tarefas/1
```
