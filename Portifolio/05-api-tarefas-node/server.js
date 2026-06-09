/**
 * API REST de Tarefas - Node.js puro (sem dependências externas)
 * Endpoints:
 *   GET    /tarefas        - lista todas (filtros: ?concluida=true|false)
 *   GET    /tarefas/:id    - busca por id
 *   POST   /tarefas        - cria  { "titulo": "..." }
 *   PUT    /tarefas/:id    - atualiza { "titulo"?, "concluida"? }
 *   DELETE /tarefas/:id    - remove
 */

const http = require('http');
const fs = require('fs');
const path = require('path');

const PORT = process.env.PORT || 3000;
const DB = path.join(__dirname, 'tarefas.json');

// ---------- persistência ----------
function carregar() {
  try { return JSON.parse(fs.readFileSync(DB, 'utf-8')); }
  catch { return []; }
}
function salvar(tarefas) {
  fs.writeFileSync(DB, JSON.stringify(tarefas, null, 2));
}

// ---------- helpers ----------
function json(res, status, data) {
  res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8' });
  res.end(JSON.stringify(data));
}
function lerBody(req) {
  return new Promise((resolve, reject) => {
    let body = '';
    req.on('data', c => body += c);
    req.on('end', () => {
      try { resolve(body ? JSON.parse(body) : {}); }
      catch { reject(new Error('JSON inválido')); }
    });
  });
}

// ---------- rotas ----------
const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, `http://${req.headers.host}`);
  const partes = url.pathname.split('/').filter(Boolean); // ['tarefas', '1']
  let tarefas = carregar();

  try {
    // GET /tarefas
    if (req.method === 'GET' && url.pathname === '/tarefas') {
      const f = url.searchParams.get('concluida');
      const resultado = f === null ? tarefas
        : tarefas.filter(t => t.concluida === (f === 'true'));
      return json(res, 200, resultado);
    }

    // GET /tarefas/:id
    if (req.method === 'GET' && partes[0] === 'tarefas' && partes[1]) {
      const t = tarefas.find(t => t.id === Number(partes[1]));
      return t ? json(res, 200, t) : json(res, 404, { erro: 'Tarefa não encontrada' });
    }

    // POST /tarefas
    if (req.method === 'POST' && url.pathname === '/tarefas') {
      const body = await lerBody(req);
      if (!body.titulo || typeof body.titulo !== 'string') {
        return json(res, 400, { erro: 'Campo "titulo" é obrigatório' });
      }
      const nova = {
        id: Math.max(0, ...tarefas.map(t => t.id)) + 1,
        titulo: body.titulo.trim(),
        concluida: false,
        criadaEm: new Date().toISOString(),
      };
      tarefas.push(nova);
      salvar(tarefas);
      return json(res, 201, nova);
    }

    // PUT /tarefas/:id
    if (req.method === 'PUT' && partes[0] === 'tarefas' && partes[1]) {
      const t = tarefas.find(t => t.id === Number(partes[1]));
      if (!t) return json(res, 404, { erro: 'Tarefa não encontrada' });
      const body = await lerBody(req);
      if (body.titulo !== undefined) t.titulo = String(body.titulo).trim();
      if (body.concluida !== undefined) t.concluida = Boolean(body.concluida);
      salvar(tarefas);
      return json(res, 200, t);
    }

    // DELETE /tarefas/:id
    if (req.method === 'DELETE' && partes[0] === 'tarefas' && partes[1]) {
      const antes = tarefas.length;
      tarefas = tarefas.filter(t => t.id !== Number(partes[1]));
      if (tarefas.length === antes) return json(res, 404, { erro: 'Tarefa não encontrada' });
      salvar(tarefas);
      return json(res, 204, {});
    }

    // raiz: documentação rápida
    if (req.method === 'GET' && url.pathname === '/') {
      return json(res, 200, {
        api: 'API de Tarefas',
        endpoints: {
          'GET /tarefas': 'lista todas (?concluida=true|false)',
          'GET /tarefas/:id': 'busca por id',
          'POST /tarefas': 'cria { titulo }',
          'PUT /tarefas/:id': 'atualiza { titulo?, concluida? }',
          'DELETE /tarefas/:id': 'remove',
        },
      });
    }

    json(res, 404, { erro: 'Rota não encontrada' });
  } catch (e) {
    json(res, 400, { erro: e.message });
  }
});

server.listen(PORT, () => {
  console.log(`🚀 API rodando em http://localhost:${PORT}`);
});
