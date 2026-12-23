import assert from 'node:assert/strict';
import { test } from 'node:test';
import { CHAVE, mundo, novidade, SITE } from './mentira.js';

const HORA = 60;
const recusa = (error_code, description, parameters) => ({ ok: false, error_code, description, ...(parameters && { parameters }) });
const textoDe = (d) => d.text ?? d.caption;
const botoes = (d) => (d.reply_markup?.inline_keyboard ?? []).flat();

/** Publica no site e deixa passar o tempo de o robô ler e de a espera acabar. */
async function publicar(m, ...novidades) {
  m.site.novidades.push(...novidades);
  await m.passar(40);
}

// ---------- ligar

test('sem chave, diz o que falta e não chama o Telegram', async () => {
  const m = await mundo({ ligar: false });
  delete m.env.CHAVE;
  assert.deepEqual(await m.estado(), { ligado: false, motivo: 'sem-chave' });
  assert.match(await (await m.abrir()).text(), /Falta a chave/);
  assert.equal(m.pedidos.length, 0);
});

test('com a chave, liga sozinho uma vez só', async () => {
  const m = await mundo({ ligar: false });
  assert.match(await (await m.abrir()).text(), /Robô ligado[\s\S]*@FaceBuyAvisosBot/);
  const gancho = m.pedidos.find((p) => p.metodo === 'setWebhook').dados;
  assert.equal(gancho.url, 'https://facebuy-robo.exemplo.workers.dev/telegram');
  assert.match(gancho.secret_token, /^[a-f0-9]{64}$/);
  assert.ok(m.pedidos.some((p) => p.metodo === 'setMySettings' && p.dados.can_join_groups === false));
  const foto = m.pedidos.find((p) => p.metodo === 'setMyProfilePhoto').dados;
  assert.deepEqual(JSON.parse(foto.photo), { type: 'static', photo: 'attach://foto' });
  assert.ok(foto.foto.size > 0);
  const quantos = m.pedidos.length;
  await m.abrir();
  assert.deepEqual(await m.estado(), { ligado: true, robo: 'FaceBuyAvisosBot' });
  assert.equal(m.pedidos.length, quantos);
});

test('aceita a chave com sujeira em volta ou com outro nome', async () => {
  for (const env of [{ CHAVE: ` ${CHAVE}\n` }, { CHAVE: `Use this token:\n${CHAVE}\nKeep it safe` }, { TOKEN: CHAVE }]) {
    const m = await mundo({ ligar: false });
    delete m.env.CHAVE;
    Object.assign(m.env, env);
    assert.equal((await m.estado()).ligado, true);
    assert.equal(m.pedidos[0].chave, CHAVE);
  }
});

test('chave cortada, recusada ou de outro robô: explica e não liga', async () => {
  let m = await mundo({ ligar: false });
  m.env.CHAVE = '1234567890:AAAA';
  assert.equal((await m.estado()).motivo, 'chave-incompleta');

  m = await mundo({ ligar: false });
  m.telegram = () => recusa(401, 'Unauthorized');
  assert.equal((await m.estado()).motivo, 'chave-recusada');

  m = await mundo({ ligar: false });
  m.robo = 'outrorobo';
  assert.deepEqual(await m.estado(), { ligado: false, motivo: 'outro-robo' }); // sem dizer de quem é a chave: a página é aberta
  assert.deepEqual(m.pedidos.map((p) => p.metodo), ['getMe']); // não encostou no webhook do outro
});

test('Telegram ou site fora do ar na hora de ligar: não diz que ligou', async () => {
  let m = await mundo({ ligar: false });
  m.telegram = (metodo) => {
    if (metodo === 'setWebhook') throw new Error('caiu');
  };
  assert.equal((await m.estado()).motivo, 'telegram-fora');
  m.telegram = () => null;
  assert.equal((await m.estado()).ligado, true);

  m = await mundo({ ligar: false });
  m.site = null;
  assert.equal((await m.estado()).motivo, 'site-fora');
});

test('a chave nunca aparece na página, no estado nem no banco', async () => {
  const m = await mundo();
  await m.escrever(10, '/start soundbar');
  const tudo = (await (await m.abrir()).text()) + JSON.stringify(await m.estado()) + ['ajustes', 'seguidores', 'avisos', 'enviados'].map((t) => JSON.stringify(m.banco.tudo(t))).join('');
  assert.ok(!tudo.includes(CHAVE) && !tudo.includes(CHAVE.split(':')[1]));
});

test('página que não existe e mensagem sem a senha: 404, e nada acontece', async () => {
  const m = await mundo();
  assert.equal((await m.abrir('/admin')).status, 404);
  const quantos = m.pedidos.length;
  const update = { message: { chat: { id: 5, type: 'private' }, text: '/start soundbar' } };
  for (const senha of ['', 'errada', 'é'.repeat(64)]) {
    // cabeçalho com acento nem sai do navegador; o que chega é recusado
    const r = await m.receber(update, senha).catch(() => ({ status: 404 }));
    assert.equal(r.status, 404);
  }
  assert.equal(m.pedidos.length, quantos);
  assert.equal(m.banco.tudo('seguidores').length, 0);
});

// ---------- conversar

test('segue pelo botão do site, confirma e não repete', async () => {
  const m = await mundo();
  const [oi] = await m.escrever(10, '/start soundbar');
  assert.match(oi.text, /Combinado! Quando sair um achado ou um guia novo de soundbar/);
  assert.match(oi.text, /apago tudo/);
  const [de_novo] = await m.escrever(10, '/start soundbar');
  assert.match(de_novo.text, /já segue soundbar/);
  assert.deepEqual(m.banco.tudo('seguidores').map((s) => [s.chat, s.assunto]), [[10, 'soundbar']]);
});

test('/start vazio, estranho ou de assunto que não existe', async () => {
  const m = await mundo();
  assert.match((await m.escrever(10, '/start'))[0].text, /^Oi! Toque no que você quer seguir/);
  assert.match((await m.escrever(10, '/start geladeira'))[0].text, /não achei/);
  assert.match((await m.escrever(10, "/start '; DROP TABLE seguidores; --"))[0].text, /não achei/);
  assert.match((await m.escrever(10, '/start __proto__'))[0].text, /não achei/);
  assert.equal(m.banco.tudo('seguidores').length, 0);
});

test('quem ainda não segue nada lê o que fica guardado antes de escolher', async () => {
  const m = await mundo();
  for (const texto of ['/start', '/start geladeira', 'geladeira']) assert.match((await m.escrever(10, texto))[0].text, /Guardo só o código desta conversa/, texto);
});

test('Meus assuntos: liga e desliga no lugar', async () => {
  const m = await mundo();
  const [vazio] = await m.escrever(10, '/assuntos');
  assert.match(vazio.text, /não segue nenhum assunto/);
  assert.ok(!botoes(vazio).some((b) => b.text === 'Parar de avisar'));

  let chamadas = await m.tocar(10, '+kindle');
  assert.deepEqual(chamadas.map((c) => c.metodo), ['editMessageText', 'answerCallbackQuery']);
  await m.tocar(10, '+wifi');
  chamadas = await m.tocar(10, '+soundbar');
  assert.match(chamadas[0].dados.text, /Você segue Kindle, soundbar e Wi-Fi em casa/);
  assert.ok(botoes(chamadas[0].dados).some((b) => b.text === '✅ Kindle' && b.callback_data === '-kindle'));

  chamadas = await m.tocar(10, '-kindle');
  assert.match(chamadas[0].dados.text, /Você segue soundbar e Wi-Fi em casa/);
  await m.tocar(10, '-wifi');
  chamadas = await m.tocar(10, '-soundbar');
  assert.match(chamadas[0].dados.text, /não segue nenhum/);
  assert.equal(m.banco.tudo('seguidores').length, 0);
});

test('parar de todos os jeitos: para na hora e apaga tudo', async () => {
  for (const parada of ['/parar', '/stop', 'parar', 'Pare de me mandar mensagem', 'não quero mais']) {
    const m = await mundo();
    await m.escrever(10, '/start soundbar');
    await m.escrever(10, '/start kindle');
    await m.escrever(11, '/start soundbar');
    await publicar(m, novidade('a'));
    assert.equal(m.avisos(10).length, 1);
    const [r] = await m.escrever(10, parada);
    assert.match(r.text, /Pronto, parei/, parada);
    for (const t of ['seguidores', 'enviados']) assert.ok(!m.banco.tudo(t).some((l) => l.chat === 10), `${t} depois de "${parada}"`);
    await publicar(m, novidade('b', { assunto: 'kindle' }));
    m.agora += 24 * HORA * 60_000;
    await publicar(m, novidade('c', { data: '2026-12-23' }));
    assert.equal(m.avisos(10).length, 1);
    assert.equal(m.avisos(11).length, 2); // quem não parou continua
  }
});

test('Parar de avisar no aviso, com outros assuntos: um toque devolve os outros', async () => {
  const m = await mundo();
  for (const a of ['soundbar', 'kindle', 'wifi']) await m.escrever(10, `/start ${a}`);
  const [{ dados: r }] = await m.tocar(10, 'parar:soundbar');
  assert.match(r.text, /Era só soundbar que você queria tirar\? Dá para continuar com Kindle e Wi-Fi em casa/);
  assert.equal(m.banco.tudo('seguidores').length, 0); // parou de verdade, antes da pergunta
  const volta = botoes(r).find((b) => b.text === 'Continuar com os outros').callback_data;
  assert.ok(new TextEncoder().encode(volta).length <= 64);
  const [{ dados: v }] = await m.tocar(10, volta);
  assert.match(v.text, /continuo avisando de Kindle e Wi-Fi em casa/);
  assert.deepEqual(m.banco.tudo('seguidores').map((s) => s.assunto).sort(), ['kindle', 'wifi']);
});

test('Já comprei tira só aquele assunto', async () => {
  const m = await mundo();
  await m.escrever(10, '/start soundbar');
  await m.escrever(10, '/start kindle');
  assert.match((await m.tocar(10, 'comprei:soundbar'))[0].dados.text, /Boa compra! Não aviso mais de soundbar\.\n\nContinuo avisando de Kindle/);
  assert.match((await m.tocar(10, 'comprei:soundbar'))[0].dados.text, /já não segue\. Continuo avisando de Kindle/);
  assert.match((await m.tocar(10, 'comprei:kindle'))[0].dados.text, /Era o único assunto/);
  assert.equal(m.banco.tudo('seguidores').length, 0);
});

test('texto solto: sugere o assunto, explica preço e ajuda', async () => {
  const m = await mundo();
  const [s] = await m.escrever(10, 'quero uma barra de som');
  assert.match(s.text, /Tenho soundbar na lista\. Toque em/);
  assert.equal(m.banco.tudo('seguidores').length, 0); // só depois do sim
  assert.match((await m.tocar(10, 'seguir:soundbar'))[0].dados.text, /Combinado/);
  assert.match((await m.escrever(10, 'soundbar'))[0].text, /já segue/);
  assert.match((await m.escrever(10, 'tira a soundbar'))[0].text, /não aviso mais de soundbar/);
  assert.match((await m.escrever(10, 'parar soundbar'))[0].text, /já não segue/);
  assert.match((await m.escrever(10, 'me avisa se baixar de R$ 900'))[0].text, /Preço eu não acompanho/);
  const [caro] = await m.escrever(10, 'quero um kindle barato');
  assert.match(caro.text, /Preço eu não acompanho\. .* guia novo de Kindle/);
  assert.equal(botoes(caro)[0].callback_data, 'seguir:kindle');
  for (const solto of ['geladeira', undefined]) {
    // undefined: foto, áudio, figurinha
    const [r] = await m.escrever(10, solto);
    assert.match(r.text, /Eu aviso só destes assuntos/);
    assert.ok(botoes(r).some((b) => b.callback_data === '+kindle'));
  }
  assert.match((await m.escrever(10, '/qualquercoisa'))[0].text, /Eu mando os avisos/);
  assert.ok(m.pedidos.find((p) => p.metodo === 'setMyCommands').dados.commands.some((c) => c.command === 'privacy'));
  assert.match((await m.escrever(10, '/privacidade'))[0].text, /O que eu guardo/);
  assert.match((await m.escrever(10, '/privacy@FaceBuyAvisosBot'))[0].text, /O que eu guardo/);
});

test('grupo e canal: calado', async () => {
  const m = await mundo();
  const quantos = m.pedidos.length;
  await m.receber({ message: { chat: { id: -100, type: 'supergroup' }, from: { id: 10 }, text: '/start soundbar' } });
  await m.receber({ callback_query: { id: '1', from: { id: 10 }, data: '+soundbar', message: { message_id: 1, chat: { id: -100, type: 'group' } } } });
  await m.receber({ my_chat_member: { chat: { id: -100, type: 'group' }, new_chat_member: { status: 'member' } } });
  assert.equal(m.pedidos.length, quantos);
  assert.equal(m.banco.tudo('seguidores').length, 0);
});

test('bloqueou o robô: apaga sem responder', async () => {
  const m = await mundo();
  await m.escrever(10, '/start soundbar');
  const quantos = m.pedidos.length;
  await m.receber({ my_chat_member: { chat: { id: 10, type: 'private' }, new_chat_member: { status: 'kicked' } } });
  assert.equal(m.pedidos.length, quantos);
  assert.equal(m.banco.tudo('seguidores').length, 0);
});

test('mensagem quebrada não derruba o robô', async () => {
  const m = await mundo();
  for (const u of ['{', '[]', 'null', '{}', '{"message":{}}', '{"callback_query":{"id":"1","from":{"id":3}}}', '{"message":{"chat":{"id":3,"type":"private"},"text":123}}', '{"my_chat_member":{}}']) {
    assert.equal((await m.receber(u)).status, 200, u);
  }
  for (const dado of ['', ':', 'parar:nada', 'comprei:', 'comprei:nada', 'voltar:', 'voltar:nada', 'seguir:', 'xyz', '+', '-', '+nada']) {
    await m.tocar(10, dado);
    assert.equal(m.ultima.status, 200, dado);
  }
  assert.equal(m.banco.tudo('seguidores').length, 0);
});

test('banco fora do ar: parar é tentado de novo; o resto avisa que não deu', async () => {
  const m = await mundo();
  await m.escrever(10, '/start soundbar');
  m.banco.quebrado = true;
  const [erro] = await m.escrever(10, '/start kindle');
  assert.match(erro.text, /não consegui anotar/);
  assert.equal(botoes(erro)[0].callback_data, 'seguir:kindle');
  assert.equal(botoes((await m.tocar(10, '+wifi'))[0].dados)[0].callback_data, '+wifi');
  assert.equal(botoes((await m.escrever(10, 'oi'))[0])[0].callback_data, 'meus');
  assert.equal(m.ultima.status, 200);
  for (const texto of ['/parar', 'parar', 'tira a soundbar']) {
    assert.equal((await m.escrever(10, texto)).length, 0);
    assert.equal(m.ultima.status, 500, texto);
  }
  await m.tocar(10, 'parar:soundbar');
  assert.equal(m.ultima.status, 500);
  m.banco.quebrado = false;
  assert.match((await m.tocar(10, 'seguir:kindle'))[0].dados.text, /Combinado! .*Kindle/);
  assert.match((await m.escrever(10, '/parar'))[0].text, /Pronto, parei/);
});

// ---------- avisar

test('o aviso chega uma vez, com imagem, link do FaceBuy e os botões', async () => {
  const m = await mundo();
  await m.escrever(10, '/start soundbar');
  await publicar(m, novidade('jbl', { titulo: 'JBL <Bar> & cia' }));
  const [{ metodo, dados }] = m.avisos();
  assert.equal(metodo, 'sendPhoto');
  assert.equal(dados.photo, `${SITE}/assets/og/jbl.png`);
  assert.match(dados.caption, /^Achado de soundbar\n<b>JBL &lt;Bar&gt; &amp; cia<\/b>\n\nServe para sala pequena\./);
  assert.deepEqual(botoes(dados).map((b) => b.text), ['Ver o achado', 'Já comprei', 'Parar de avisar']);
  for (const b of botoes(dados)) if (b.url) assert.ok(b.url.startsWith(`${SITE}/`));
  await m.passar(12 * HORA);
  assert.equal(m.avisos().length, 1);
});

test('só recebe o que saiu depois de começar a seguir', async () => {
  const m = await mundo({ ligar: false });
  m.site.novidades.push(novidade('velho'));
  await m.abrir();
  await m.escrever(10, '/start soundbar');
  await m.passar(2 * HORA);
  assert.equal(m.avisos().length, 0);
  // parar e voltar não traz de volta o que já passou
  await publicar(m, novidade('novo'));
  await m.escrever(10, '/parar');
  await m.escrever(10, '/start soundbar');
  await m.passar(26 * HORA);
  assert.equal(m.avisos().length, 1);
});

test('no máximo 2 por semana, um por dia, só das 9h às 20h', async () => {
  const m = await mundo();
  for (const a of ['soundbar', 'kindle']) await m.escrever(10, `/start ${a}`);
  const quando = [];
  const original = m.telegram;
  m.telegram = (metodo, dados) => {
    if (metodo === 'sendPhoto') quando.push(m.agora);
    return original();
  };
  for (let dia = 0; dia < 14; dia++) {
    const data = new Date(m.agora - 3 * 3_600_000).toISOString().slice(0, 10);
    m.site.novidades.push(novidade(`s${dia}`, { data }), novidade(`k${dia}`, { data, assunto: 'kindle' }));
    await m.passar(24 * HORA);
  }
  assert.ok(quando.length >= 4, `foram ${quando.length}`);
  for (const [i, t] of quando.entries()) {
    const hora = new Date(t - 3 * 3_600_000).getUTCHours();
    assert.ok(hora >= 9 && hora < 20, `saiu às ${hora}h`);
    assert.ok(quando.filter((x) => x <= t && x > t - 7 * 86_400_000).length <= 2);
    if (i) assert.ok(t - quando[i - 1] >= 20 * 3_600_000);
  }
});

test('novidade publicada de madrugada espera a manhã; a que envelheceu não sai', async () => {
  const m = await mundo();
  await m.escrever(10, '/start soundbar');
  m.agora = Date.parse('2026-12-23T02:00:00-03:00');
  await publicar(m, novidade('noite', { data: '2026-12-23' }));
  assert.equal(m.avisos().length, 0);
  await m.passar(7 * HORA);
  assert.equal(m.avisos().length, 1);
  await publicar(m, novidade('velha', { data: '2026-12-10' }));
  await m.passar(26 * HORA);
  assert.equal(m.avisos().length, 1);
});

test('tirou do site antes da hora: não sai. Voltou: sai uma vez. Corrigiu: vai a versão certa', async () => {
  const m = await mundo();
  await m.escrever(10, '/start soundbar');
  m.site.novidades.push(novidade('x', { titulo: 'Com erro' }));
  await m.passar(10);
  const x = m.site.novidades.pop();
  await m.passar(2 * HORA);
  assert.equal(m.avisos().length, 0);
  m.site.novidades.push({ ...x, titulo: 'Certo' });
  await m.passar(26 * HORA);
  assert.equal(m.avisos().length, 1);
  assert.match(m.avisos()[0].dados.caption, /Certo/);
  x.titulo = 'Corrigido depois';
  m.site.novidades[0] = x;
  await m.passar(26 * HORA);
  assert.equal(m.avisos().length, 1);
});

test('100 pessoas: todas recebem, uma vez cada, mesmo com rodadas ao mesmo tempo', async () => {
  const m = await mundo();
  for (let i = 1; i <= 100; i++) await m.escrever(i, '/start soundbar');
  m.site.novidades.push(novidade('a'));
  await m.passar(30);
  for (let i = 0; i < 12; i++) {
    m.agora += 60_000;
    await Promise.all([m.minuto(), m.minuto(), m.minuto()]);
  }
  await m.passar(60);
  assert.deepEqual(m.avisos().map((a) => a.dados.chat_id).sort((a, b) => a - b), Array.from({ length: 100 }, (_, i) => i + 1));
});

test('parou no meio de uma rodada: não recebe', async () => {
  const m = await mundo();
  for (let i = 1; i <= 5; i++) await m.escrever(i, '/start soundbar');
  m.telegram = async (metodo, dados) => {
    if (metodo === 'sendPhoto' && dados.chat_id === 2) await m.escrever(4, 'parar');
    return null;
  };
  await publicar(m, novidade('a'));
  assert.deepEqual(m.avisos().map((a) => a.dados.chat_id), [1, 2, 3, 5]);
  assert.ok(!m.banco.tudo('enviados').some((e) => e.chat === 4));
});

test('conexão caiu no envio: não repete para aquela pessoa, e as outras recebem', async () => {
  const m = await mundo();
  for (let i = 1; i <= 3; i++) await m.escrever(i, '/start soundbar');
  let tentativas = 0;
  m.telegram = (metodo, dados) => {
    if (metodo !== 'sendPhoto' || dados.chat_id !== 2) return null;
    tentativas++;
    throw new Error('caiu');
  };
  await publicar(m, novidade('a'));
  await m.passar(26 * HORA);
  assert.equal(tentativas, 1);
  assert.deepEqual(m.avisos().map((a) => a.dados.chat_id), [1, 3]);
});

test('Telegram pediu para esperar: espera, retoma de onde parou e não repete', async () => {
  const m = await mundo();
  for (let i = 1; i <= 30; i++) await m.escrever(i, '/start soundbar');
  let recusas = 0;
  let naPausa = 0;
  let ate = 0;
  m.telegram = (metodo, dados) => {
    if (metodo !== 'sendPhoto') return null;
    if (m.agora < ate) naPausa++;
    if (dados.chat_id === 7 && !recusas++) {
      ate = m.agora + 600_000;
      return recusa(429, 'Too Many Requests: retry after 600', { retry_after: 600 });
    }
    return null;
  };
  await publicar(m, novidade('a'));
  await m.passar(30);
  assert.equal(naPausa, 0);
  const certos = m.avisos().map((a) => a.dados.chat_id);
  assert.equal(certos.length, 31); // 30 pessoas e a tentativa recusada
  assert.equal(new Set(certos).size, 30);
});

test('quem bloqueou ou sumiu é apagado; os outros recebem', async () => {
  const m = await mundo();
  for (let i = 1; i <= 4; i++) await m.escrever(i, '/start soundbar');
  m.telegram = (metodo, dados) =>
    metodo !== 'sendPhoto' ? null : dados.chat_id === 2 ? recusa(403, 'Forbidden: bot was blocked by the user') : dados.chat_id === 3 ? recusa(400, 'Bad Request: chat not found') : null;
  await publicar(m, novidade('a'));
  assert.deepEqual(m.banco.tudo('seguidores').map((s) => s.chat), [1, 4]);
  assert.deepEqual(m.banco.tudo('enviados').map((s) => s.chat), [1, 4]);
});

test('imagem recusada: vai só o texto. Texto recusado: não insiste com ninguém', async () => {
  let m = await mundo();
  for (let i = 1; i <= 3; i++) await m.escrever(i, '/start soundbar');
  m.telegram = (metodo) => (metodo === 'sendPhoto' ? recusa(400, 'Bad Request: wrong file identifier/HTTP URL specified') : null);
  await publicar(m, novidade('a'));
  assert.deepEqual(m.avisos().filter((a) => a.metodo === 'sendMessage').map((a) => a.dados.chat_id), [1, 2, 3]);
  assert.equal(m.avisos().filter((a) => a.metodo === 'sendPhoto').length, 1);

  m = await mundo();
  for (let i = 1; i <= 3; i++) await m.escrever(i, '/start soundbar');
  m.telegram = (metodo, dados) => (/^Achado/.test(textoDe(dados) ?? '') ? recusa(400, "Bad Request: can't parse entities") : null);
  await publicar(m, novidade('ruim'));
  await m.passar(8 * HORA);
  assert.equal(m.avisos().length, 6); // com foto e só com texto, uma vez para cada pessoa
  assert.equal(m.banco.tudo('seguidores').length, 3);
});

test('chave trocada no BotFather: para tudo, não apaga ninguém e volta com a chave nova', async () => {
  const m = await mundo();
  for (let i = 1; i <= 3; i++) await m.escrever(i, '/start soundbar');
  m.telegram = (metodo, dados, chave) => (chave === CHAVE ? recusa(401, 'Unauthorized') : null);
  await publicar(m, novidade('a'));
  assert.equal(m.banco.tudo('seguidores').length, 3);
  assert.equal((await m.estado()).motivo, 'chave-recusada');
  m.env.CHAVE = `1234567890:${'B'.repeat(35)}`;
  await m.passar(30); // sem ninguém abrir a página
  const certos = m.pedidos.filter((p) => p.metodo === 'sendPhoto' && p.chave !== CHAVE).map((p) => p.dados.chat_id);
  assert.deepEqual(certos, [1, 2, 3]);
  assert.equal((await m.estado()).ligado, true);
});

test('chave de outro robô do FaceBuy, com gente seguindo: não troca', async () => {
  const m = await mundo();
  await m.escrever(1, '/start soundbar');
  m.env.CHAVE = `999999999:${'C'.repeat(35)}`;
  m.telegram = (metodo) => (metodo === 'getMe' ? { ok: true, result: { id: 88, username: 'FaceBuyOutroBot' } } : null);
  assert.equal((await m.estado()).motivo, 'trocou-robo');
});

test('site fora do ar, quebrado ou vazio: guarda o que já sabia e não apaga nada', async () => {
  const m = await mundo();
  await m.escrever(10, '/start soundbar');
  for (const ruim of [null, '<html>', '{}', '[]', 'null', '{"assuntos":[],"novidades":[]}', '{"assuntos":null,"novidades":[]}']) {
    m.site = ruim;
    await m.passar(10);
  }
  assert.match((await m.escrever(10, '/assuntos'))[0].text, /Você segue soundbar/);
});

test('não passa link de loja, preço, assunto estranho nem item sem texto', async () => {
  const m = await mundo();
  for (const a of ['soundbar', 'kindle']) await m.escrever(10, `/start ${a}`);
  await publicar(
    m,
    novidade('loja', { url: 'https://www.amazon.com.br/dp/B0000' }),
    novidade('parecido', { url: 'https://facebuy.pages.dev.outro.com/x' }),
    novidade('preco', { texto: 'Por R$ 999 hoje' }),
    novidade('sem-assunto', { assunto: 'nada' }),
    novidade('vazio', { texto: '' }),
    novidade('sem-data', { data: 'ontem' }),
    null,
    'texto',
  );
  assert.equal(m.banco.tudo('avisos').length, 0);
  await publicar(m, novidade('foto', { foto: 'https://outro.com/a.jpg' }));
  assert.equal(m.avisos().length, 1);
  assert.equal(m.avisos()[0].metodo, 'sendMessage');
});

test('guia novo: outro texto, sem loja nem Já comprei quando não tem produto', async () => {
  const m = await mundo();
  await m.escrever(10, '/start soundbar');
  await publicar(m, novidade('g', { tipo: 'guia', produto: false, url: `${SITE}/g/` }));
  const { dados } = m.avisos()[0];
  assert.match(dados.caption, /^Guia novo de soundbar/);
  assert.ok(!/venda|publi/.test(dados.caption));
  assert.deepEqual(botoes(dados).map((b) => b.text), ['Ler o guia', 'Parar de avisar']);
});

test('assunto saiu do site: quem segue ainda consegue tirar', async () => {
  const m = await mundo();
  await m.escrever(10, '/start fonte');
  m.site.assuntos = m.site.assuntos.filter((a) => a.id !== 'fonte');
  await m.passar(10);
  assert.match((await m.escrever(10, '/assuntos'))[0].text, /Você segue fonte/);
  assert.match((await m.escrever(10, '/parar'))[0].text, /Pronto, parei/);
});

test('depois de 8 dias, some a anotação do que foi mandado', async () => {
  const m = await mundo();
  await m.escrever(10, '/start soundbar');
  await publicar(m, novidade('a'));
  assert.equal(m.banco.tudo('enviados').length, 1);
  m.agora += 8 * 24 * HORA * 60_000;
  await m.passar(HORA + 1);
  assert.equal(m.banco.tudo('enviados').length, 0);
  assert.equal(m.avisos().length, 1);
});

test('não guarda nome, usuário nem o que a pessoa escreveu', async () => {
  const m = await mundo();
  await m.escrever(10, '/start soundbar');
  await m.escrever(10, 'meu cpf é segredo123');
  const tabelas = m.banco.sqlite.prepare("SELECT name FROM sqlite_master WHERE type = 'table'").all().map((t) => t.name);
  const tudo = tabelas.map((t) => JSON.stringify(m.banco.tudo(t))).join('');
  assert.ok(!/Fulana|fulana|segredo123/.test(tudo));
  assert.deepEqual(Object.keys(m.banco.tudo('seguidores')[0]), ['assunto', 'chat', 'desde']);
});

test('nenhum texto passa dos limites do Telegram', async () => {
  const m = await mundo();
  await m.escrever(10, '/start soundbar');
  await publicar(m, novidade('grande', { titulo: 'T'.repeat(500), texto: 'x'.repeat(5000) }));
  assert.ok(m.avisos()[0].dados.caption.length <= 1024);
  for (const { metodo, dados } of m.pedidos) {
    for (const b of botoes(dados)) if (b.callback_data) assert.ok(new TextEncoder().encode(b.callback_data).length <= 64);
    if (metodo === 'setMyDescription') assert.ok(dados.description.length <= 512);
    if (metodo === 'setMyShortDescription') assert.ok(dados.short_description.length <= 120);
  }
});

// ---- o que os juízes acharam

const ids = (m) => m.avisos().map((a) => a.dados.chat_id);

test('Telegram fora do ar no meio do envio: ninguém perde o aviso, menos quem estava na vez', async () => {
  const quedas = [
    () => {
      throw new Error('caiu');
    },
    () => recusa(502, 'Bad Gateway'),
  ];
  for (const cai of quedas) {
    const m = await mundo();
    for (let i = 1; i <= 50; i++) await m.escrever(i, '/start soundbar');
    let fora = false;
    let tentados = 0;
    m.telegram = (metodo, dados) => {
      if (dados.chat_id === 5) fora = true;
      if (!fora) return null;
      if (metodo === 'sendPhoto') tentados++;
      return cai();
    };
    await publicar(m, novidade('a'));
    await m.passar(3 * HORA);
    assert.equal(tentados, 1); // só pergunta se voltou, sem gastar a vez de ninguém
    m.telegram = () => null;
    const antes = m.pedidos.length;
    await m.passar(15);
    const depois = m.pedidos.slice(antes).filter((p) => p.metodo === 'sendPhoto').map((p) => p.dados.chat_id);
    assert.deepEqual(depois, Array.from({ length: 45 }, (_, i) => i + 6));
  }
});

test('uma pessoa com problema não trava a fila nem gasta o limite dela', async () => {
  for (const erro of [recusa(400, 'Bad Request: outro motivo'), recusa(500, 'Internal Server Error')]) {
    const m = await mundo();
    for (let i = 1; i <= 10; i++) await m.escrever(i, '/start soundbar');
    let ruim = true;
    m.telegram = (metodo, dados) => (ruim && dados.chat_id === 5 && metodo !== 'getMe' ? erro : null);
    await publicar(m, novidade('a'));
    await m.passar(HORA);
    assert.deepEqual([...new Set(ids(m))], [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]);
    assert.ok(ids(m).filter((c) => c === 5).length <= 2);
    if (erro.error_code === 500) continue; // aqui pode ter chegado, e por isso conta
    ruim = false;
    await publicar(m, novidade('b'));
    assert.match(m.avisos(5).at(-1).dados.caption, /Produto b/);
  }
});

test('todo mundo "bloqueou" ao mesmo tempo: desconfia e não apaga ninguém', async () => {
  const m = await mundo();
  for (let i = 1; i <= 8; i++) await m.escrever(i, '/start soundbar');
  m.telegram = (metodo) => (metodo === 'sendPhoto' ? recusa(403, 'Forbidden: bot was blocked by the user') : null);
  await publicar(m, novidade('a'));
  assert.equal(m.banco.tudo('seguidores').length, 8);
});

test('saiu e voltou durante a rodada: continua seguindo', async () => {
  const m = await mundo();
  for (let i = 1; i <= 5; i++) await m.escrever(i, '/start soundbar');
  m.telegram = async (metodo, dados) => {
    if (metodo !== 'sendPhoto') return null;
    if (dados.chat_id === 2) return recusa(403, 'Forbidden: bot was blocked by the user');
    if (dados.chat_id === 4) {
      await m.receber({ my_chat_member: { chat: { id: 2, type: 'private' }, new_chat_member: { status: 'kicked' } } });
      await m.escrever(2, '/start soundbar');
    }
    return null;
  };
  await publicar(m, novidade('a'));
  assert.ok(m.banco.tudo('seguidores').some((s) => s.chat === 2));
});

test('parar e voltar não fura o limite da semana', async () => {
  const m = await mundo();
  for (const a of ['soundbar', 'kindle']) await m.escrever(10, `/start ${a}`);
  await publicar(m, novidade('a'));
  m.agora = Date.parse('2026-12-23T09:00:00-03:00');
  await publicar(m, novidade('b', { data: '2026-12-23' }));
  assert.equal(m.avisos().length, 2);
  const [parou] = await m.tocar(10, 'parar:soundbar');
  assert.equal(m.banco.tudo('enviados').length + m.banco.tudo('seguidores').length, 0);
  const [continuar] = botoes(parou.dados);
  assert.match(continuar.text, /Kindle/);
  assert.ok(continuar.callback_data.length <= 64);
  await m.tocar(10, continuar.callback_data);
  await m.tocar(10, continuar.callback_data); // tocar de novo não muda nada
  assert.deepEqual(m.banco.tudo('seguidores').map((s) => s.assunto), ['kindle']);
  await publicar(m, novidade('k', { assunto: 'kindle', data: '2026-12-23' }));
  await m.passar(4 * 24 * HORA);
  assert.equal(m.avisos().length, 2);
  m.agora = Date.parse('2026-12-29T13:30:00-03:00'); // sete dias depois do primeiro
  await publicar(m, novidade('k2', { assunto: 'kindle', data: '2026-12-29' }));
  assert.equal(m.avisos().length, 3);
});

test('seguia muitos assuntos: o botão de volta aparece, ou o texto diz como voltar', async () => {
  for (const [quantos, volta] of [[12, true], [30, false]]) {
    const m = await mundo({ ligar: false });
    m.site.assuntos = Array.from({ length: quantos }, (_, i) => ({ id: `um-assunto-de-nome-comprido-${i}`, nome: `Assunto ${i}`, palavras: [] }));
    await m.abrir();
    for (const a of m.site.assuntos) await m.escrever(10, `/start ${a.id}`);
    const [{ dados }] = await m.tocar(10, `parar:${m.site.assuntos[3].id}`);
    const [primeiro] = botoes(dados);
    assert.equal(primeiro.callback_data.startsWith('voltar:'), volta);
    assert.match(dados.text, /Era só Assunto 3 que você queria tirar\?/);
    if (volta) {
      await m.tocar(10, primeiro.callback_data);
      assert.equal(m.banco.tudo('seguidores').length, quantos - 1);
    } else {
      assert.match(dados.text, /Em Meus assuntos dá para seguir de novo/);
    }
  }
});

test('promoção com prazo: diz até quando vale e não sai depois', async () => {
  const m = await mundo();
  await m.escrever(10, '/start soundbar');
  await publicar(m, novidade('a'));
  assert.ok(!/A promoção vai até/.test(m.avisos()[0].dados.caption));
  m.site.novidades.push(novidade('promo', { expira: '2026-12-22', destaque: true })); // a pessoa já recebeu um hoje
  await m.passar(48 * HORA);
  assert.equal(m.avisos().length, 1);
  await publicar(m, novidade('promo2', { expira: '2026-12-26', data: '2026-12-24' }));
  assert.match(m.avisos()[1].dados.caption, /A promoção vai até 26\/12\/2026\./);
});

test('corrigiu o assunto ou a data antes de sair: vale a correção', async () => {
  const m = await mundo();
  await m.escrever(1, '/start soundbar');
  await m.escrever(2, '/start kindle');
  m.site.novidades.push(novidade('x'), novidade('y', { data: '2026-12-02' }));
  await m.passar(6);
  m.site.novidades = [novidade('x', { assunto: 'kindle' })];
  await m.passar(30);
  assert.equal(m.avisos().length, 0); // a espera recomeça na correção
  await m.passar(10);
  assert.deepEqual(ids(m), [2]);
  m.site.novidades = [novidade('y')];
  await m.passar(45);
  assert.deepEqual(ids(m), [2, 1]);
});

test('data no futuro não entra', async () => {
  const m = await mundo();
  await m.escrever(1, '/start soundbar');
  await publicar(m, novidade('a', { data: '2027-12-22' }), novidade('b', { data: '2026-13-45' }));
  assert.equal(m.banco.tudo('avisos').length, 0);
});

test('guia que a pessoa acabou de ler não chega como novidade', async () => {
  const m = await mundo();
  await m.passar(1);
  m.site.novidades.push(novidade('guia-novo', { tipo: 'guia' })); // no ar, e o robô ainda não leu
  await m.escrever(1, '/start soundbar');
  await m.passar(2 * HORA);
  assert.equal(m.avisos().length, 0);
  m.site = null; // com o site fora, o /start responde do mesmo jeito
  assert.match((await m.escrever(2, '/start soundbar'))[0].text, /avis/);
});

test('endereço da Cloudflare trocado: o robô se liga de novo quando o dono abre a página', async () => {
  const m = await mundo();
  const ganchos = () => m.pedidos.filter((p) => p.metodo === 'setWebhook').map((p) => p.dados.url);
  assert.equal(ganchos().length, 1);
  await m.abrir();
  await m.passar(10);
  assert.equal(ganchos().length, 1);
  m.casa = 'https://facebuy-robo.outro.workers.dev';
  assert.equal((await m.estado()).ligado, true);
  assert.deepEqual(ganchos().slice(1), ['https://facebuy-robo.outro.workers.dev/telegram']);
});

test('Telegram não acha o endereço: o robô informa o número dele e liga', async () => {
  const m = await mundo({ ligar: false });
  m.telegram = (metodo, dados) => (metodo === 'setWebhook' && !dados.ip_address ? recusa(400, 'Bad Request: bad webhook: Failed to resolve host: Name or service not known') : null);
  assert.equal((await m.estado()).ligado, true);
  const [primeiro, segundo, ...resto] = m.pedidos.filter((p) => p.metodo === 'setWebhook').map((p) => p.dados);
  assert.deepEqual(segundo, { ...primeiro, ip_address: '203.0.113.7' });
  assert.equal(resto.length, 0);
});

test('Telegram recusa o endereço por outro motivo, ou o número não vem: não insiste', async () => {
  for (const [motivo, numero] of [['Bad Request: bad webhook: HTTPS url must be provided', '203.0.113.7'], ['Bad Request: bad webhook: Failed to resolve host', null]]) {
    const m = await mundo({ ligar: false });
    m.numero = numero;
    m.telegram = (metodo) => (metodo === 'setWebhook' ? recusa(400, motivo) : null);
    assert.deepEqual(await m.estado(), { ligado: false, motivo: 'endereco-recusado' });
    assert.equal(m.pedidos.filter((p) => p.metodo === 'setWebhook').length, 1);
  }
});

test('página do dono: diz o que houve quando o endereço é novo ou o banco caiu', async () => {
  const m = await mundo({ ligar: false });
  m.telegram = (metodo) => (metodo === 'setWebhook' ? recusa(400, 'Bad Request: bad webhook: Failed to resolve host') : null);
  assert.deepEqual(await m.estado(), { ligado: false, motivo: 'endereco-recusado' });
  assert.match(await (await m.abrir()).text(), /Espere um pouco/);
  m.banco.quebrado = true;
  assert.match(await (await m.abrir()).text(), /banco do robô não respondeu/);
});

test('novidades.json com campo estranho não derruba nada', async () => {
  const m = await mundo();
  await m.escrever(1, '/start soundbar');
  await publicar(m, novidade('a'));
  m.site.assuntos = [...m.site.assuntos.slice(0, 3), { id: 'fonte', nome: 'fonte', palavras: 'texto' }, null, 7, { nome: 'sem código' }];
  m.site.novidades = [novidade('b', { titulo: 7, foto: {}, expira: 3 }), 3, []];
  m.agora += 9 * 24 * HORA * 60_000;
  await m.passar(2 * HORA);
  assert.equal(m.banco.tudo('enviados').length, 0);
  m.agora += 7 * 24 * HORA * 60_000;
  await m.passar(2 * HORA);
  assert.equal(m.banco.tudo('avisos').length, 0); // o que já venceu também sai
});

test('assunto que saiu do site: avisa, e dá para tirar escrevendo', async () => {
  const m = await mundo();
  for (const a of ['fonte', 'kindle']) await m.escrever(10, `/start ${a}`);
  m.site.assuntos = m.site.assuntos.filter((a) => a.id !== 'fonte');
  await m.passar(10);
  const [lista] = await m.escrever(10, '/assuntos');
  assert.match(lista.text, /De fonte não chega mais aviso/);
  assert.ok(botoes(lista).some((b) => b.callback_data === '-fonte'));
  assert.match((await m.escrever(10, 'tira a fonte'))[0].text, /não aviso mais de fonte/);
  assert.deepEqual(m.banco.tudo('seguidores').map((s) => s.assunto), ['kindle']);
});

test('frases de verdade: para quem pediu, pergunta na dúvida e não mexe no resto', async () => {
  const m = await mundo();
  const segue = async () => {
    for (const a of ['soundbar', 'kindle']) await m.escrever(10, `/start ${a}`);
  };
  const ficou = () => m.banco.tudo('seguidores').map((s) => s.assunto).sort().join();
  const TUDO = 'kindle,soundbar';
  for (const [frase, sobra] of [
    ['eu quero parar', ''], ['/sair', ''], ['/cancelar', ''], ['/parar tudo', ''], ['me apaga', ''], ['para tudo, soundbar e kindle', ''],
    ['/parar soundbar', 'kindle'], ['não quero mais kindle', 'soundbar'], ['para soundbar', 'kindle'], ['parar soundbar e kindle', ''],
    ['não quero mais fio na sala', TUDO], ['não quero mais kindle, só soundbar', TUDO], ['tira tudo menos o kindle', TUDO],
    ['soundbar para de funcionar', TUDO], ['para kindle tem capa?', TUDO], ['comprei a soundbar', TUDO], ['não quero mais kindle, quero soundbar', TUDO], ['como faço para receber avisos?', TUDO], ['como desligar a soundbar?', TUDO], ['/parar tudo menos o kindle', TUDO],
    ['não, quero receber', TUDO], ['você não manda mais avisos?', TUDO], ['como cancelar a assinatura do kindle?', TUDO], ['não me interessa mais kindle', TUDO], ['/pare', ''], ['/para soundbar', 'kindle'],
    ['cancelamento de ruído', TUDO],
  ]) {
    await segue();
    await m.escrever(10, frase);
    assert.equal(ficou(), sobra, frase);
  }
  await segue();
  assert.match((await m.escrever(10, 'já comprei'))[0].text, /^Você segue/);
  const [pergunta] = await m.escrever(10, 'não quero mais fio na sala');
  assert.match(pergunta.text, /quiser que eu pare/);
  assert.deepEqual(botoes(pergunta).map((b) => b.callback_data), ['parar', 'meus']);
  await m.escrever(10, 'parar');
  assert.match((await m.escrever(10, 'para kindle'))[0].text, /Toque em <b>Avisar de Kindle/); // quem não segue está procurando
});

test('resposta curta: não vira lista de assuntos nem muda nada', async () => {
  const m = await mundo();
  const diz = async (frase) => (await m.escrever(10, frase))[0].text;
  assert.match(await diz('bom dia'), /^Oi! Toque no que/);
  assert.equal(await diz('obrigado'), 'De nada!');
  assert.equal(await diz('ok'), 'Certo!');
  await m.escrever(10, '/start soundbar');
  assert.match(await diz('Oi, bom dia!'), /^Você segue soundbar/);
  for (const f of ['Obrigada!', 'valeu', 'ok, obrigado']) assert.match(await diz(f), /^De nada! Quando sair/, f);
  for (const f of ['ok', 'tá bom', 'entendi', '👍', '👍🏽']) assert.match(await diz(f), /^Combinado! Quando sair/, f);
  for (const f of ['sim', 'Sim!', 'quero', 'pode ser', 'pode avisar']) assert.match(await diz(f), /^Toque no botão da mensagem de cima/, f);
  for (const f of ['não', 'não, obrigado']) assert.equal(await diz(f), 'Tudo bem, fica como está.', f);
  assert.match(await diz('geladeira'), /para seguir ou para tirar/);
  assert.equal(m.banco.tudo('seguidores').length, 1);
});

test('a pior rodada cabe no plano grátis', async () => {
  const m = await mundo();
  for (let i = 1; i <= 60; i++) await m.escrever(i, '/start soundbar');
  m.site.novidades.push(...Array.from({ length: 40 }, (_, i) => novidade(`n${i}`)));
  // a imagem não passa, uma pessoa sim e outra não, e a chave acabou de ser trocada
  m.telegram = (metodo, dados) => {
    if (metodo === 'sendPhoto') return recusa(400, 'Bad Request: wrong type of the web page content');
    return metodo === 'sendMessage' && dados.chat_id % 2 ? recusa(400, 'Bad Request: x') : null;
  };
  await m.passar(30);
  m.env.CHAVE = `1234567890:${'B'.repeat(35)}`;
  await m.passar(35);
  assert.ok(m.maximo.banco <= 45 && m.maximo.fora <= 45, JSON.stringify(m.maximo));
});

test('quem pergunta como receber, e não segue nada, fica sabendo como seguir', async () => {
  const m = await mundo();
  const [r] = await m.escrever(10, 'como faço para receber avisos de kindle?');
  assert.equal(botoes(r)[0].callback_data, 'seguir:kindle');
  assert.match((await m.escrever(10, 'como faço para receber avisos?'))[0].text, /Toque no que você quer seguir/);
});

test('tirar e recolocar o único assunto não zera o limite', async () => {
  const m = await mundo();
  await m.escrever(10, '/start soundbar');
  await publicar(m, novidade('a'));
  const botao = async (dado) => botoes((await m.tocar(10, dado))[0].dados).find((b) => b.text.includes('Soundbar')).callback_data;
  const recolocar = await botao('-soundbar');
  assert.equal(m.banco.tudo('enviados').length, 0);
  assert.ok(recolocar.startsWith('+soundbar:') && recolocar.length <= 64);
  assert.equal(await botao(recolocar), '-soundbar');
  await publicar(m, novidade('b'));
  assert.equal(m.avisos().length, 1);
  await m.passar(24 * HORA);
  assert.equal(m.avisos().length, 2);
});

test('endereço com porta ou ponto final não religa o robô', async () => {
  const m = await mundo();
  const antes = m.pedidos.length;
  for (const casa of ['https://facebuy-robo.exemplo.workers.dev:8443', 'https://facebuy-robo.exemplo.workers.dev.', 'https://FACEBUY-ROBO.exemplo.workers.dev']) {
    m.casa = casa;
    assert.equal((await m.estado()).ligado, true);
  }
  assert.equal(m.pedidos.length, antes);
});

test('aviso recusado e depois corrigido: todo mundo recebe a versão certa', async () => {
  const m = await mundo();
  for (let i = 1; i <= 10; i++) await m.escrever(i, '/start soundbar');
  m.telegram = (metodo, dados) => (/Com defeito/.test(textoDe(dados) ?? '') ? recusa(400, "Bad Request: can't parse entities") : null);
  await publicar(m, novidade('a', { titulo: 'Com defeito' }));
  m.site.novidades = [novidade('a', { titulo: 'Certo' })];
  await m.passar(45);
  const certos = m.avisos().filter((a) => /Certo/.test(textoDe(a.dados))).map((a) => a.dados.chat_id);
  assert.deepEqual(certos, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]);
});

test('proibição que não é bloqueio da pessoa não apaga ninguém', async () => {
  const m = await mundo();
  for (let i = 1; i <= 4; i++) await m.escrever(i, '/start soundbar');
  m.telegram = (metodo) => (metodo === 'sendPhoto' ? recusa(403, 'Forbidden: outro motivo') : null);
  await publicar(m, novidade('a'));
  assert.equal(m.banco.tudo('seguidores').length, 4);
});

test('o maior aviso possível cabe embaixo da foto', async () => {
  const m = await mundo();
  m.site.assuntos = [{ id: 'x', nome: 'n'.repeat(40), palavras: [] }];
  await m.passar(5);
  await m.escrever(1, '/start x');
  await publicar(m, novidade('a', { assunto: 'x', titulo: 't'.repeat(999), texto: 'x'.repeat(999), loja: 'l'.repeat(99), expira: '2026-12-26' }));
  const legenda = m.avisos()[0].dados.caption.replace(/<[^>]+>/g, '');
  assert.ok(legenda.length <= 1024, String(legenda.length));
});

test('quem diz que não quer mais um assunto que segue recebe a lista para tirar', async () => {
  const m = await mundo();
  await m.escrever(10, '/start kindle');
  for (const f of ['não me interessa mais kindle', 'enjoei de kindle', 'kindle não']) {
    const [r] = await m.escrever(10, f);
    assert.ok(botoes(r).some((b) => b.callback_data === '-kindle'), f);
  }
  assert.match((await m.escrever(10, 'soundbar sem fio, não achei'))[0].text, /Tenho soundbar na lista/);
  assert.match((await m.escrever(10, 'não achei o preço do kindle'))[0].text, /preço/i);
});

test('dois toques seguidos para tirar não perdem as horas dos avisos', async () => {
  const m = await mundo();
  await m.escrever(10, '/start soundbar');
  await publicar(m, novidade('a'));
  assert.equal((await m.tocar(10, '-soundbar'))[0].metodo, 'editMessageText');
  const segundo = await m.tocar(10, '-soundbar');
  assert.deepEqual(segundo.map((p) => p.metodo), ['answerCallbackQuery']);
  assert.match(segundo[0].dados.text, /já saiu/);
});
