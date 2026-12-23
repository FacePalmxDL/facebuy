// Um mundo de mentira para testar o robô neste computador: banco em memória, Telegram e site que não existem.
import { AsyncLocalStorage } from 'node:async_hooks';
import { DatabaseSync } from 'node:sqlite';
import robo from '../src/index.js';
import { senhaDoTelegram } from '../src/ligar.js';

export const CHAVE = `1234567890:${'A'.repeat(35)}`; // tem o formato, mas não é de ninguém
export const SITE = 'https://facebuy.pages.dev';
const LIMITE = 50; // consultas ao banco e pedidos para fora, por execução, no plano grátis
const execucao = new AsyncLocalStorage(); // quanto gastou cada execução, mesmo com várias ao mesmo tempo

function gastar(oQue) {
  const gasto = execucao.getStore();
  if (gasto && ++gasto[oQue] > LIMITE) throw new Error(`passou do limite do plano grátis: ${oQue}`);
}

/** O mesmo jeito de usar do banco da Cloudflare (D1), por cima do SQLite do Node. */
export class Banco {
  constructor() {
    this.sqlite = new DatabaseSync(':memory:');
    this.quebrado = false;
  }

  /** Um batch conta como uma consulta. */
  contar() {
    if (this.quebrado) throw new Error('D1_ERROR');
    gastar('banco');
  }

  prepare(sql) {
    const comando = (valores) => {
      const rodar = () => {
        const pronto = this.sqlite.prepare(sql);
        if (/^\s*select|returning/i.test(sql)) return { results: pronto.all(...valores), meta: {} };
        return { results: [], meta: { changes: Number(pronto.run(...valores).changes) } };
      };
      return {
        rodar,
        bind: (...novos) => {
          if (novos.some((v) => v === undefined)) throw new Error('D1_TYPE_ERROR');
          return comando(novos);
        },
        all: async () => (this.contar(), rodar()),
        run: async () => (this.contar(), rodar()),
        first: async () => (this.contar(), rodar().results[0] ?? null),
      };
    };
    return comando([]);
  }

  async batch(comandos) {
    this.contar();
    this.sqlite.exec('BEGIN');
    try {
      const saida = comandos.map((c) => c.rodar());
      this.sqlite.exec('COMMIT');
      return saida;
    } catch (erro) {
      this.sqlite.exec('ROLLBACK');
      throw erro;
    }
  }

  tudo(tabela) {
    return this.sqlite.prepare(`SELECT * FROM ${tabela}`).all();
  }
}

const ASSUNTOS = [
  { id: 'soundbar', nome: 'soundbar', palavras: ['home theater', 'caixa de som para tv', 'barra de som'] },
  { id: 'kindle', nome: 'Kindle', palavras: ['paperwhite', 'leitor digital'] },
  { id: 'wifi', nome: 'Wi-Fi em casa', palavras: ['roteador', 'wifi', 'mesh'] },
  { id: 'fonte', nome: 'fonte de PC', palavras: ['fonte', 'fonte para pc'] },
];

export const novidade = (id, mais = {}) => ({
  id,
  tipo: 'achado',
  assunto: 'soundbar',
  titulo: `Produto ${id}`,
  texto: 'Serve para sala pequena.',
  loja: 'Amazon',
  url: `${SITE}/achados/#${id}`,
  foto: `${SITE}/assets/og/${id}.png`,
  data: '2026-12-22',
  produto: true,
  destaque: false,
  ...mais,
});

/** Liga tudo e devolve os controles. O relógio começa ao meio-dia de 22/12/2026, em Brasília. */
export async function mundo({ ligar = true } = {}) {
  const m = {
    banco: new Banco(),
    agora: Date.parse('2026-12-22T12:00:00-03:00'),
    pedidos: [], // tudo o que o robô chamou no Telegram
    site: { assuntos: ASSUNTOS, novidades: [] },
    robo: 'FaceBuyAvisosBot',
    casa: 'https://facebuy-robo.exemplo.workers.dev',
    maximo: { banco: 0, fora: 0 }, // a execução que mais gastou
    numero: '203.0.113.7', // o IP que o serviço de nomes responde para o endereço do robô; null: ele não respondeu
    telegram: () => null, // devolva um corpo de resposta para trocar a resposta normal, ou jogue um erro para derrubar a conexão
  };
  m.env = { DB: m.banco, SITE, CHAVE };

  /** Uma execução na Cloudflare, com os limites dela. */
  const executar = (faz) => {
    const gasto = { banco: 0, fora: 0 };
    return execucao.run(gasto, faz).finally(() => {
      for (const k of ['banco', 'fora']) m.maximo[k] = Math.max(m.maximo[k], gasto[k]);
    });
  };

  globalThis.fetch = async (endereco, opcoes) => {
    const url = new URL(endereco).href; // endereço pela metade dá erro, como na Cloudflare
    gastar('fora');
    if (url === `${SITE}/novidades.json`) {
      if (!m.site) return new Response('fora do ar', { status: 503 });
      return typeof m.site === 'string' ? new Response(m.site) : Response.json(m.site);
    }
    if (url === `${SITE}/assets/robo.jpg`) return new Response('foto');
    if (url.startsWith('https://cloudflare-dns.com/dns-query?')) {
      const nome = new URL(url).searchParams.get('name');
      return m.numero && nome === new URL(m.casa).hostname ? Response.json({ Answer: [{ name: nome, type: 5, data: 'apelido.' }, { name: nome, type: 1, data: m.numero }] }) : new Response('', { status: 503 });
    }
    const [, chave, metodo] = /^https:\/\/api\.telegram\.org\/bot([^/]+)\/(\w+)$/.exec(url) ?? [];
    if (!metodo) throw new Error(`endereço inesperado: ${url}`);
    const dados = opcoes.body instanceof FormData ? Object.fromEntries(opcoes.body) : JSON.parse(opcoes.body);
    const troca = await m.telegram(metodo, dados, chave);
    m.pedidos.push({ metodo, dados, chave });
    if (troca) return Response.json(troca);
    return Response.json({ ok: true, result: metodo === 'getMe' ? { id: 77, username: m.robo } : { message_id: m.pedidos.length } });
  };
  Date.now = () => m.agora;

  m.abrir = (caminho = '/') => executar(() => robo.fetch(new Request(m.casa + caminho), m.env));
  m.estado = async () => (await m.abrir('/estado')).json();
  m.receber = async (update, senha) => {
    const headers = { 'x-telegram-bot-api-secret-token': senha ?? (await senhaDoTelegram(CHAVE)) };
    const body = typeof update === 'string' ? update : JSON.stringify(update);
    return executar(() => robo.fetch(new Request(`${m.casa}/telegram`, { method: 'POST', headers, body }), m.env));
  };
  m.escrever = async (chat, text) => {
    const antes = m.pedidos.length;
    m.ultima = await m.receber({ update_id: 1, message: { message_id: 1, chat: { id: chat, type: 'private' }, from: { id: chat, first_name: 'Fulana', username: 'fulana' }, text } });
    return m.pedidos.slice(antes).map((p) => p.dados);
  };
  m.tocar = async (chat, data) => {
    const antes = m.pedidos.length;
    m.ultima = await m.receber({ update_id: 1, callback_query: { id: '9', from: { id: chat }, data, message: { message_id: 5, chat: { id: chat, type: 'private' } } } });
    return m.pedidos.slice(antes);
  };
  m.minuto = () => executar(() => robo.scheduled({ scheduledTime: m.agora }, m.env));
  /** Avança o relógio minuto a minuto, como a Cloudflare faz. */
  m.passar = async (minutos) => {
    for (let i = 0; i < minutos; i++) {
      m.agora += 60_000;
      await m.minuto();
    }
  };
  m.avisos = (chat) =>
    m.pedidos.filter((p) => ['sendPhoto', 'sendMessage'].includes(p.metodo) && /^(Achado|Guia novo) de /.test(p.dados.caption ?? p.dados.text) && (!chat || p.dados.chat_id === chat));

  if (ligar) await m.abrir();
  return m;
}
