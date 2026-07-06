# task-manager-api 🗂️

> API REST de gerenciamento de tarefas — Python puro com SQLite, zero frameworks externos.

## Sobre o projeto

Um projeto de estudo para entender os fundamentos de APIs REST antes de usar frameworks como FastAPI ou Django REST. Toda a lógica HTTP foi implementada manualmente usando `http.server` da stdlib, com banco de dados SQLite via `sqlite3`.

A ideia foi aprender *o que acontece por baixo dos panos* antes de abstrair com ferramentas prontas.

## Endpoints

| Método   | Rota            | Descrição                      |
|----------|-----------------|-------------------------------|
| `GET`    | `/`             | Info da API e lista de rotas  |
| `GET`    | `/tasks`        | Lista todas as tarefas        |
| `GET`    | `/tasks?done=true` | Filtra por concluídas      |
| `GET`    | `/tasks/{id}`   | Busca tarefa por ID           |
| `POST`   | `/tasks`        | Cria nova tarefa              |
| `PUT`    | `/tasks/{id}`   | Atualiza título/status/prioridade |
| `DELETE` | `/tasks/{id}`   | Remove tarefa                 |

## Como rodar

```bash
# Clone
git clone https://github.com/ayomidevinícius/task-manager-api.git
cd task-manager-api

# Rode (Python 3.11+, sem dependências externas)
python main.py
```

A API sobe em `http://localhost:8000` com 4 tarefas de exemplo já criadas.

## Exemplos de uso

```bash
# Listar todas as tarefas
curl http://localhost:8000/tasks

# Criar nova tarefa
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Aprender Docker", "priority": "alta"}'

# Marcar como concluída
curl -X PUT http://localhost:8000/tasks/1 \
  -H "Content-Type: application/json" \
  -d '{"done": true}'

# Deletar
curl -X DELETE http://localhost:8000/tasks/1
```

## Exemplo de resposta

```json
{
  "id": 1,
  "title": "Estudar FastAPI",
  "done": 0,
  "priority": "alta",
  "created": "2024-01-15T14:30:22",
  "updated": "2024-01-15T14:30:22"
}
```

## Tecnologias

- **Python 3.11+**
- `http.server` — servidor HTTP (stdlib)
- `sqlite3` — banco de dados relacional (stdlib)
- `json` — serialização (stdlib)

## Estrutura

```
task-manager-api/
├── main.py      # API completa (DB + rotas + servidor)
├── tasks.db     # Banco SQLite (gerado ao rodar)
└── README.md
```

## Aprendizados

- Como o protocolo HTTP funciona na prática (métodos, status codes, headers)
- Operações CRUD com SQL puro (sem ORM)
- Roteamento manual com regex
- Serialização e parsing de JSON
- Separação de responsabilidades: repositório / handler / servidor

## Próximos passos

- [ ] Migrar para FastAPI com Pydantic
- [ ] Adicionar autenticação JWT
- [ ] Escrever testes com pytest
- [ ] Dockerizar a aplicação

---

Feito por **Ayomide Vinícius** · [LinkedIn](https://www.linkedin.com/in/ayomide-vinícius-7a0b6034a/)
