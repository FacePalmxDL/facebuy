// O que o robô guarda, e só isto: quem segue o quê (código da conversa e assunto) e, por alguns dias, o que já foi mandado.
// Nome, telefone e o que a pessoa escreve não têm nem coluna aqui.
import { DIA, ESPERA_MIN, GUARDA_DIAS, HORA, INTERVALO_H, LOTE, MINUTO, POR_SEMANA, VEZ_MIN } from './regras.js';

const TABELAS = [
  'CREATE TABLE IF NOT EXISTS ajustes (nome TEXT PRIMARY KEY, valor TEXT NOT NULL)',
  // desde: o último aviso que já existia quando a pessoa começou a seguir. Ela só recebe os que vierem depois.
  'CREATE TABLE IF NOT EXISTS seguidores (assunto TEXT NOT NULL, chat INTEGER NOT NULL, desde INTEGER NOT NULL, PRIMARY KEY (assunto, chat)) WITHOUT ROWID',
  'CREATE INDEX IF NOT EXISTS seguidores_chat ON seguidores (chat)',
  // passou: até que conversa a fila já andou. volta_em: quando olhar de novo quem estava no limite da semana.
  `CREATE TABLE IF NOT EXISTS avisos (n INTEGER PRIMARY KEY AUTOINCREMENT, id TEXT NOT NULL UNIQUE, assunto TEXT NOT NULL, dados TEXT NOT NULL,
    destaque INTEGER NOT NULL, visto INTEGER NOT NULL, vale_ate INTEGER NOT NULL, no_site INTEGER NOT NULL DEFAULT 1,
    passou INTEGER NOT NULL DEFAULT 0, volta_em INTEGER NOT NULL DEFAULT 0)`,
  // tentado: 0 = separado para mandar; 1 = o envio começou, e nunca se repete; 2 = o Telegram não aceitou, e não conta no limite da semana.
  'CREATE TABLE IF NOT EXISTS enviados (chat INTEGER NOT NULL, aviso INTEGER NOT NULL, quando INTEGER NOT NULL, tentado INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (chat, aviso)) WITHOUT ROWID',
  'CREATE INDEX IF NOT EXISTS enviados_quando ON enviados (quando)',
  'CREATE INDEX IF NOT EXISTS enviados_separados ON enviados (quando) WHERE tentado = 0',
  'CREATE INDEX IF NOT EXISTS enviados_recusados ON enviados (aviso) WHERE tentado = 2',
];

const horasDe = ({ results }) => results.filter((l) => l.tentado === 1).map((l) => l.quando);

export class Guarda {
  constructor(banco) {
    this.banco = banco;
  }

  preparar() {
    return this.banco.batch(TABELAS.map((sql) => this.banco.prepare(sql)));
  }

  // ---- ajustes do robô (não são de ninguém)

  async ler(nome) {
    const linha = await this.banco.prepare('SELECT valor FROM ajustes WHERE nome = ?').bind(nome).first();
    return linha ? JSON.parse(linha.valor) : null;
  }

  gravar(nome, valor) {
    return this.banco
      .prepare('INSERT INTO ajustes (nome, valor) VALUES (?1, ?2) ON CONFLICT (nome) DO UPDATE SET valor = ?2')
      .bind(nome, JSON.stringify(valor))
      .run();
  }

  /** [{ id, nome, palavras }], como o site publicou. */
  async assuntos() {
    return (await this.ler('assuntos')) ?? [];
  }

  // ---- pessoas

  async seguidos(chat) {
    const { results } = await this.banco.prepare('SELECT assunto FROM seguidores WHERE chat = ? ORDER BY assunto').bind(chat).all();
    return results.map((l) => l.assunto);
  }

  /** Devolve só os que a pessoa ainda não seguia. mandados: a hora dos avisos que contam no limite de quem parou e voltou. */
  async seguir(chat, assuntos, mandados = []) {
    const [novos] = await this.banco.batch([
      this.banco
        .prepare(
          `INSERT INTO seguidores (assunto, chat, desde)
           SELECT value, ?1, (SELECT coalesce(max(n), 0) FROM avisos) FROM json_each(?2) WHERE true
           ON CONFLICT DO NOTHING RETURNING assunto`,
        )
        .bind(chat, JSON.stringify(assuntos)),
      ...mandados.map((quando, i) => this.banco.prepare('INSERT INTO enviados (chat, aviso, quando, tentado) VALUES (?, ?, ?, 1) ON CONFLICT DO NOTHING').bind(chat, -1 - i, quando)),
    ]);
    return novos.results.map((l) => l.assunto);
  }

  /** Tira um assunto. Se era o último, apaga também o que já tinha sido mandado. */
  async tirar(chat, assunto) {
    const [saiu, enviados, ficou] = await this.banco.batch([
      this.banco.prepare('DELETE FROM seguidores WHERE chat = ?1 AND assunto = ?2 RETURNING assunto').bind(chat, assunto),
      this.banco.prepare('DELETE FROM enviados WHERE chat = ?1 AND NOT EXISTS (SELECT 1 FROM seguidores WHERE chat = ?1) RETURNING quando, tentado').bind(chat),
      this.banco.prepare('SELECT assunto FROM seguidores WHERE chat = ? ORDER BY assunto').bind(chat),
    ]);
    return { tirou: saiu.results.length > 0, restantes: ficou.results.map((l) => l.assunto), mandados: horasDe(enviados) };
  }

  /** Apaga tudo da pessoa. Devolve o que havia, para a resposta poder oferecer a volta. */
  async apagar(chat) {
    const [seguia, enviados] = await this.banco.batch([
      this.banco.prepare('DELETE FROM seguidores WHERE chat = ? RETURNING assunto').bind(chat),
      this.banco.prepare('DELETE FROM enviados WHERE chat = ? RETURNING quando, tentado').bind(chat),
    ]);
    return { seguia: seguia.results.map((l) => l.assunto), mandados: horasDe(enviados) };
  }

  async temGente() {
    return (await this.banco.prepare('SELECT 1 AS tem FROM seguidores LIMIT 1').first()) !== null;
  }

  // ---- novidades do site

  /**
   * Anota as novas, corrige as que mudaram e segura as que saíram do site. Enquanto ninguém recebeu, a correção vale por
   * inteiro e a espera recomeça. Depois que alguém recebeu, ela não vira aviso novo nem ganha mais prazo.
   */
  async anotarNovidades(assuntos, novidades, agora) {
    // em "dados" vai tudo junto: é por ele que se vê se algo mudou
    const lidas = novidades.map((v) => ({ ...v, dados: JSON.stringify({ ...v.dados, assunto: v.assunto, destaque: v.destaque, valeAte: v.valeAte }) }));
    const comandos = lidas.map((v) =>
      this.banco
        .prepare(
          `INSERT INTO avisos (id, assunto, dados, destaque, visto, vale_ate) VALUES (?1, ?2, ?3, ?4, ?5, ?6)
           ON CONFLICT (id) DO UPDATE SET assunto = ?2, dados = ?3, destaque = ?4, no_site = 1, passou = 0, volta_em = 0,
             visto = CASE WHEN EXISTS (SELECT 1 FROM enviados WHERE aviso = n AND tentado = 1) THEN visto ELSE ?5 END,
             vale_ate = CASE WHEN EXISTS (SELECT 1 FROM enviados WHERE aviso = n AND tentado = 1) THEN min(vale_ate, ?6) ELSE ?6 END
           WHERE dados <> ?3 OR no_site = 0`,
        )
        .bind(v.id, v.assunto, v.dados, v.destaque ? 1 : 0, agora, v.valeAte),
    );
    // corrigido, ele ganha outra chance com quem o Telegram tinha recusado
    comandos.unshift(
      this.banco
        .prepare(
          `DELETE FROM enviados WHERE tentado = 2 AND aviso IN
             (SELECT a.n FROM avisos a JOIN json_each(?) v ON a.id = json_extract(v.value, '$.id') WHERE a.dados <> json_extract(v.value, '$.dados'))`,
        )
        .bind(JSON.stringify(lidas.map(({ id, dados }) => ({ id, dados })))),
    );
    comandos.push(
      this.banco
        .prepare('UPDATE avisos SET no_site = 0 WHERE no_site = 1 AND vale_ate > ?1 AND id NOT IN (SELECT value FROM json_each(?2))')
        .bind(agora, JSON.stringify(novidades.map((v) => v.id))),
    );
    await this.banco.batch(comandos);
    if (JSON.stringify(await this.assuntos()) !== JSON.stringify(assuntos)) await this.gravar('assuntos', assuntos);
  }

  /** Uma rodada de cada vez. Se a anterior caiu sem devolver a vez, ela volta sozinha. */
  async pegarVez(agora) {
    const { results } = await this.banco
      .prepare(
        `INSERT INTO ajustes (nome, valor) VALUES ('vez', ?2)
         ON CONFLICT (nome) DO UPDATE SET valor = ?2 WHERE CAST(valor AS INTEGER) <= ?1 RETURNING nome`,
      )
      .bind(agora, String(agora + VEZ_MIN * MINUTO))
      .all();
    return results.length === 1;
  }

  soltarVez() {
    return this.gravar('vez', 0);
  }

  /** O próximo aviso com gente para receber, o mais importante primeiro. */
  async proximoAviso(agora) {
    const linha = await this.banco
      .prepare(
        `SELECT n, assunto, dados, passou FROM avisos
         WHERE no_site = 1 AND vale_ate > ?1 AND visto <= ?2 AND volta_em <= ?1
         ORDER BY destaque DESC, n DESC LIMIT 1`,
      )
      .bind(agora, agora - ESPERA_MIN * MINUTO)
      .first();
    return linha && { ...linha, dados: JSON.parse(linha.dados) };
  }

  /**
   * Separa as próximas pessoas deste aviso.
   * Fica de fora quem já recebeu este, quem recebeu outro há pouco e quem chegou ao limite da semana.
   */
  async separar(aviso, agora) {
    const { results } = await this.banco
      .prepare(
        `INSERT INTO enviados (chat, aviso, quando)
         SELECT s.chat, ?1, ?2 FROM seguidores s
         WHERE s.assunto = ?3 AND s.chat > ?4 AND s.desde < ?1
           AND NOT EXISTS (SELECT 1 FROM enviados e WHERE e.chat = s.chat AND (e.aviso = ?1 OR (e.quando > ?5 AND e.tentado < 2)))
           AND (SELECT count(*) FROM enviados e WHERE e.chat = s.chat AND e.quando > ?6 AND e.tentado < 2) < ${POR_SEMANA}
         ORDER BY s.chat LIMIT ${LOTE}
         ON CONFLICT DO NOTHING RETURNING chat`,
      )
      .bind(aviso.n, agora, aviso.assunto, aviso.passou, agora - INTERVALO_H * HORA, agora - 7 * DIA)
      .all();
    return results.map((l) => l.chat).sort((a, b) => a - b);
  }

  /** Última olhada antes de mandar: a pessoa ainda segue e o aviso ainda está no site? A partir daqui, não se repete. */
  async vaiMandar(chat, aviso) {
    const { meta } = await this.banco
      .prepare(
        `UPDATE enviados SET tentado = 1 WHERE chat = ?1 AND aviso = ?2 AND tentado = 0
           AND EXISTS (SELECT 1 FROM seguidores WHERE chat = ?1 AND assunto = ?3)
           AND EXISTS (SELECT 1 FROM avisos WHERE n = ?2 AND no_site = 1)`,
      )
      .bind(chat, aviso.n, aviso.assunto)
      .run();
    return meta.changes === 1;
  }

  /** Fecha a rodada: devolve quem não recebeu, apaga quem foi embora e anota onde a fila parou. */
  fecharRodada(aviso, { devolver, recusados, foram, parouEm, voltaEm }) {
    const lista = (nomes) => JSON.stringify(nomes);
    return this.banco.batch([
      this.banco.prepare('DELETE FROM enviados WHERE aviso = ?1 AND chat IN (SELECT value FROM json_each(?2))').bind(aviso.n, lista(devolver)),
      this.banco.prepare('UPDATE enviados SET tentado = 2 WHERE aviso = ?1 AND chat IN (SELECT value FROM json_each(?2))').bind(aviso.n, lista(recusados)),
      // sem a linha em "enviados", a pessoa saiu e voltou durante a rodada: essa fica
      this.banco
        .prepare('DELETE FROM seguidores WHERE chat IN (SELECT value FROM json_each(?2)) AND EXISTS (SELECT 1 FROM enviados e WHERE e.chat = seguidores.chat AND e.aviso = ?1)')
        .bind(aviso.n, lista(foram)),
      this.banco.prepare('DELETE FROM enviados WHERE chat IN (SELECT value FROM json_each(?))').bind(lista(foram)),
      this.banco.prepare('UPDATE avisos SET passou = ?2, volta_em = ?3 WHERE n = ?1').bind(aviso.n, parouEm, voltaEm),
    ]);
  }

  /** Se a rodada anterior caiu no meio, quem estava separado e não chegou a ser tentado volta para a fila. */
  soltarSeparados() {
    return this.banco.batch([
      this.banco.prepare('UPDATE avisos SET passou = 0, volta_em = 0 WHERE n IN (SELECT aviso FROM enviados WHERE tentado = 0)'),
      this.banco.prepare('DELETE FROM enviados WHERE tentado = 0'),
    ]);
  }

  limparAntigos(agora) {
    const antigo = agora - GUARDA_DIAS * DIA;
    return this.banco.batch([
      this.banco.prepare('DELETE FROM enviados WHERE quando < ?').bind(antigo),
      this.banco.prepare('DELETE FROM avisos WHERE vale_ate < ?').bind(antigo),
    ]);
  }
}
