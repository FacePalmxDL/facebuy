// Quando a pessoa para, o robô esquece tudo na hora. Para ela poder voltar em um toque, o que seguia e a hora dos últimos
// avisos ficam escritos no próprio botão, dentro da conversa dela. Assim o limite da semana continua valendo.
import { HORA, POR_SEMANA } from './regras.js';

/** Três letras por assunto: o Telegram só aceita 64 por botão, e assim cabem 16 assuntos. */
export function codigo(id) {
  let n = 0;
  for (const letra of id) n = (n * 31 + letra.charCodeAt(0)) % 36 ** 3;
  return n.toString(36).padStart(3, '0');
}

/** A hora de cada um dos últimos avisos, em quatro letras. */
export const escreverHoras = (mandados) =>
  [...mandados].sort((a, b) => b - a).slice(0, POR_SEMANA).map((quando) => Math.ceil(quando / HORA).toString(36)).join('');

export const lerHoras = (texto = '', agora) =>
  (texto.match(/[0-9a-z]{4}/g) ?? []).map((h) => parseInt(h, 36) * HORA).filter((quando) => quando <= agora + HORA);

/** O botão "Continuar com os outros". Devolve '' quando não cabe. */
export function escrever(assuntos, mandados) {
  const dado = `voltar:${assuntos.map((a) => codigo(a.id)).join('')}:${escreverHoras(mandados)}`;
  return assuntos.length && dado.length <= 64 ? dado : '';
}

export function ler(dado, todos, agora) {
  const [, codigos = '', horas] = dado.split(':');
  const quais = codigos.match(/.{3}/g) ?? [];
  return { assuntos: todos.filter((a) => quais.includes(codigo(a.id))), mandados: lerHoras(horas, agora) };
}
