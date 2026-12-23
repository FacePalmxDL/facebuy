// O robô se liga sozinho: com a chave no lugar, ele se apresenta ao Telegram, monta o menu e diz onde quer receber as mensagens.
import { lerSite } from './avisos.js';
import { chamar, lerChave } from './telegram.js';
import { APRESENTACAO, COMANDOS, RESUMO } from './textos.js';

const hex = (bytes) => [...new Uint8Array(bytes)].map((b) => b.toString(16).padStart(2, '0')).join('');
const bytes = (texto) => new TextEncoder().encode(texto);

/** A chave pode ter sido colada com qualquer nome: vale o que tiver cara de chave do BotFather. */
export function chaveDe(env) {
  for (const valor of [env.CHAVE, ...Object.values(env)]) {
    const chave = typeof valor === 'string' && lerChave(valor);
    if (chave) return chave;
  }
  return null;
}

/** Senha que o Telegram repete em cada mensagem. Sai da chave, então não precisa ser guardada em lugar nenhum. */
export async function senhaDoTelegram(chave) {
  const segredo = await crypto.subtle.importKey('raw', bytes(chave), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return hex(await crypto.subtle.sign('HMAC', segredo, bytes('facebuy-robo')));
}

/** Reconhece a chave sem guardar a chave. */
const marcaDe = async (chave) => (await senhaDoTelegram(`marca:${chave}`)).slice(0, 16);

/** A foto do robô é o logotipo do site. */
async function porFoto(chave, site) {
  const resposta = await fetch(`${site}/assets/robo.jpg`).catch(() => null);
  if (!resposta?.ok) return;
  const dados = new FormData();
  dados.set('photo', JSON.stringify({ type: 'static', photo: 'attach://foto' }));
  dados.set('foto', await resposta.blob(), 'foto.jpg');
  await chamar(chave, 'setMyProfilePhoto', dados);
}

/** O número (IP) de um endereço, perguntado ao serviço público de nomes da Cloudflare. */
async function numeroDe(nome) {
  const resposta = await fetch(`https://cloudflare-dns.com/dns-query?name=${nome}&type=A`, {
    headers: { accept: 'application/dns-json' },
    signal: AbortSignal.timeout(10_000),
  }).catch(() => null);
  const dados = resposta?.ok ? await resposta.json().catch(() => null) : null;
  return dados?.Answer?.find((r) => r.type === 1)?.data;
}

/** Diz ao Telegram onde entregar as mensagens. Às vezes ele não acha um endereço workers.dev que já funciona: aí vai o número junto. */
async function receberEm(chave, casa) {
  const pedido = {
    url: `${casa}/telegram`,
    secret_token: await senhaDoTelegram(chave),
    allowed_updates: ['message', 'callback_query', 'my_chat_member'],
    max_connections: 10,
  };
  const gancho = await chamar(chave, 'setWebhook', pedido);
  if (!/resolve host/i.test(gancho.motivo)) return gancho;
  const numero = await numeroDe(new URL(casa).hostname);
  return numero ? chamar(chave, 'setWebhook', { ...pedido, ip_address: numero }) : gancho;
}

/** { ligado, robo } ou { ligado: false, motivo }. Se a chave ou o endereço mudou, liga de novo na hora. */
export async function situacao({ env, guarda, site, agora, endereco }) {
  const chave = chaveDe(env);
  if (!chave) return { ligado: false, motivo: typeof env.CHAVE === 'string' ? 'chave-incompleta' : 'sem-chave' };
  const salvo = await guarda.ler('ligado');
  const marca = await marcaDe(chave);
  if (salvo?.marca === marca && (!endereco || endereco === salvo.endereco)) return { ligado: true, robo: salvo.robo };

  const casa = endereco ?? salvo?.endereco;
  if (!casa) return { ligado: false, motivo: 'falta-abrir' };
  const eu = await chamar(chave, 'getMe');
  if (eu.estado !== 'certo') return { ligado: false, motivo: eu.estado === 'recusado' ? 'chave-recusada' : 'telegram-fora' };
  const { id, username: robo } = eu.resultado;
  // colar por engano a chave de outro robô tiraria o outro do ar: só liga em robô do FaceBuy
  if (!/facebuy/i.test(robo)) return { ligado: false, motivo: 'outro-robo' };
  if (salvo && salvo.id !== id && (await guarda.temGente())) return { ligado: false, motivo: 'trocou-robo' };
  if (!(await lerSite({ guarda, site, agora }))) return { ligado: false, motivo: 'site-fora' };

  // enfeites: se algum falhar, o robô funciona do mesmo jeito
  await chamar(chave, 'setMySettings', { can_join_groups: false });
  await chamar(chave, 'setMyCommands', { commands: COMANDOS });
  await chamar(chave, 'setMyDescription', { description: APRESENTACAO });
  await chamar(chave, 'setMyShortDescription', { short_description: RESUMO });
  await porFoto(chave, site);

  const gancho = await receberEm(chave, casa);
  if (gancho.estado !== 'certo') return { ligado: false, motivo: gancho.estado === 'recusado' ? 'endereco-recusado' : 'telegram-fora' };
  await guarda.gravar('ligado', { robo, id, marca, endereco: casa });
  return { ligado: true, robo };
}
