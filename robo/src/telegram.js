// Conversa com o Telegram. A chave só aparece aqui, e nunca vai para mensagem de erro nem para registro.

/** Acha a chave no texto colado, mesmo que venha com espaço, quebra de linha ou a mensagem inteira do BotFather. */
export function lerChave(texto) {
  return /\d{6,}:[A-Za-z0-9_-]{30,}/.exec(texto)?.[0] ?? null;
}

/**
 * Chama um método do Telegram. Os dados vão em JSON, ou em FormData quando há arquivo. A resposta tem um destes estados:
 * certo: feito. recusado: o Telegram disse que não fez. incerto: caiu no meio ou deu erro lá dentro; pode ter chegado, e por isso não se repete.
 */
export async function chamar(chave, metodo, dados = {}) {
  let corpo;
  try {
    const resposta = await fetch(`https://api.telegram.org/bot${chave}/${metodo}`, {
      method: 'POST',
      ...(dados instanceof FormData ? { body: dados } : { headers: { 'content-type': 'application/json' }, body: JSON.stringify(dados) }),
      signal: AbortSignal.timeout(10_000),
    });
    corpo = await resposta.json();
  } catch {
    return { estado: 'incerto' };
  }
  if (corpo?.ok === true) return { estado: 'certo', resultado: corpo.result };
  if (corpo?.ok !== false || !Number.isInteger(corpo.error_code) || corpo.error_code >= 500) return { estado: 'incerto' };
  return {
    estado: 'recusado',
    codigo: corpo.error_code,
    motivo: String(corpo.description ?? ''),
    espera: Number(corpo.parameters?.retry_after) || 0,
  };
}

/** A pessoa bloqueou o robô ou a conta sumiu: não há mais para quem mandar. */
export function foiEmbora(r) {
  return r.estado === 'recusado' && /blocked by the user|user is deactivated|can't initiate conversation|chat not found|user not found|peer_id_invalid/i.test(r.motivo);
}

/** Como o robô fala com uma pessoa. Se o Telegram falhar, a conversa segue: o que foi pedido já está gravado. */
export function falar(chave) {
  const corpo = ({ texto, teclado }) => ({
    text: texto,
    parse_mode: 'HTML',
    link_preview_options: { is_disabled: true },
    ...(teclado && { reply_markup: { inline_keyboard: teclado } }),
  });
  return {
    enviar: (chat, mensagem) => chamar(chave, 'sendMessage', { chat_id: chat, ...corpo(mensagem) }),
    trocar: (chat, id, mensagem) => chamar(chave, 'editMessageText', { chat_id: chat, message_id: id, ...corpo(mensagem) }),
    confirmarToque: (id, texto = '') => chamar(chave, 'answerCallbackQuery', { callback_query_id: id, text: texto }),
  };
}
