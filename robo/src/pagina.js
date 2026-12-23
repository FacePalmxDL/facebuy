// A página que o dono abre depois de colar a chave. Diz se ligou e, se não ligou, o que fazer.

const ONDE = 'toque em <b>facebuy-robo</b>, em <b>Settings</b> e vá até <b>Variables and Secrets</b>';
const TROCAR = `Na Cloudflare, ${ONDE}. Troque o valor da CHAVE, toque em <b>Deploy</b> e abra esta página de novo.`;

const RECADOS = {
  'sem-chave': ['Falta a chave', `Na Cloudflare, ${ONDE}. Toque em <b>Add</b>, escolha o tipo <b>Secret</b>, escreva CHAVE no nome (com maiúscula ou minúscula), cole a chave do BotFather no valor e toque em <b>Deploy</b>. Depois, abra esta página de novo.`],
  'chave-incompleta': ['A chave parece cortada', `Copie de novo no BotFather, inteira: os números, os dois pontos e as letras. ${TROCAR}`],
  'chave-recusada': ['O Telegram não aceitou a chave', `No BotFather, mande /token, escolha o robô e copie a chave. ${TROCAR}`],
  'outro-robo': ['Esta chave é de outro robô', 'Por segurança, só ligo em robô com FaceBuy no nome de usuário. Nada foi mudado no outro. ' + TROCAR],
  'trocou-robo': ['Esta chave é de um robô diferente do atual', 'Já tem gente seguindo o robô atual, e essas pessoas não viriam junto. Use a chave do robô atual. ' + TROCAR],
  'falta-abrir': ['Quase lá', 'Atualize esta página para o robô ligar.'],
  'site-fora': ['O site não respondeu', 'Espere um minuto e atualize esta página.'],
  'endereco-recusado': ['O Telegram ainda não achou o robô', 'Endereço novo demora alguns minutos para funcionar. Espere um pouco e atualize esta página. Se passar de 15 minutos, volte à conversa do Claude e diga: o Telegram não achou o robô.'],
  'banco-fora': ['O banco do robô não respondeu', 'Espere um minuto e atualize esta página. Se continuar, volte à conversa do Claude e diga: o banco do robô não respondeu.'],
  'telegram-fora': ['O Telegram não respondeu', 'Espere um minuto e atualize esta página.'],
};

export function pagina({ ligado, motivo, robo }) {
  const [titulo, recado] = ligado ? ['Robô ligado', `Este é o @${robo}. Abra a conversa e toque em Iniciar para testar.`] : RECADOS[motivo];
  const [texto, destino] = ligado ? ['Abrir no Telegram', `https://t.me/${robo}`] : ['Abrir a Cloudflare', 'https://dash.cloudflare.com/?to=/:account/workers-and-pages'];
  const botao = /-fora$|^endereco/.test(motivo) ? '' : `<a href="${destino}">${texto}</a>`;
  return `<!doctype html>
<html lang="pt-BR">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>${titulo}</title>
<style>
  :root { color-scheme: light dark; }
  body { max-width: 30rem; margin: 18vh auto 0; padding: 0 1.5rem; font: 1.1rem/1.55 system-ui, sans-serif; }
  h1 { margin: 0 0 .6rem; font-size: 1.7rem; line-height: 1.2; }
  p { margin: 0 0 1.2rem; }
  a { display: block; padding: .9rem; border-radius: 12px; background: #4f46e5; color: #fff; font-weight: 600; text-align: center; text-decoration: none; }
</style>
<h1>${titulo}</h1>
<p>${recado}</p>
${botao}
</html>
`;
}
