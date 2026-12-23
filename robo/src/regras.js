// Quando e quanto o robô fala. Os textos leem daqui: mudou o número, muda a frase.
export const POR_SEMANA = 2; // avisos por pessoa, somando todos os assuntos dela
export const INTERVALO_H = 20; // na prática, um por dia
export const ABRE_H = 9; // hora de Brasília
export const FECHA_H = 20;
export const VALE_DIAS = 7; // novidade mais velha que isso não é mais novidade
export const ESPERA_MIN = 30; // tempo para corrigir ou tirar do site antes de o aviso sair
export const GUARDA_DIAS = 8; // por quanto tempo fica anotado o que já foi mandado

export const LOTE = 20; // pessoas por minuto: cabe nos 50 pedidos por rodada do plano grátis
export const REPASSA_H = 6; // quem já tinha recebido 2 na semana é visto de novo depois disso
export const SEGUIDAS = 3; // falhas seguidas que fazem o robô desconfiar do aviso, e não das pessoas
export const PAUSA_MIN = 5; // com o Telegram fora do ar, espera isso antes de perguntar se ele voltou
export const VEZ_MIN = 16; // a Cloudflare encerra uma rodada aos 15 minutos; depois disso a vez dela acabou

export const MINUTO = 60_000;
export const HORA = 60 * MINUTO;
export const DIA = 24 * HORA;

/** Brasília não tem horário de verão desde 2019: são sempre 3 horas a menos que o horário universal. */
export function dentroDoHorario(agora) {
  const hora = new Date(agora - 3 * HORA).getUTCHours();
  return hora >= ABRE_H && hora < FECHA_H;
}
