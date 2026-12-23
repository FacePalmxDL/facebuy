import assert from 'node:assert/strict';
import { test } from 'node:test';
import { ambiguo, citados, falaEmTirar, naoDeConversa, normalizar, pareceParada, pedeParar, pedePreco, respostaCurta, umFica } from '../src/entende.js';

const ASSUNTOS = [
  { id: 'soundbar', nome: 'soundbar', palavras: ['home theater', 'caixa de som para tv'] },
  { id: 'kindle', nome: 'Kindle', palavras: ['paperwhite'] },
  { id: 'wifi', nome: 'Wi-Fi em casa', palavras: ['roteador', 'wifi'] },
  { id: 'fonte', nome: 'fonte de PC', palavras: ['fonte', 'fonte para pc'] },
  { id: 'controle', nome: 'controle para PC', palavras: ['controle', 'joystick'] },
];
const quais = (frase) => citados(frase, ASSUNTOS).assuntos.map((a) => a.id);
const parada = (frase) => pedeParar(citados(frase, ASSUNTOS).resto);

test('pedido claro para parar', () => {
  for (const f of [
    'parar', 'Parar', 'PARE!', 'para', 'Para!!', 'pára', 'para tudo', 'stop', 'STOP', 'sair', 'cancelar', 'cancela', 'cancelar tudo', 'chega', 'parem', 'desativar', 'desliga', 'descadastrar', 'unsubscribe',
    'quero parar', 'eu quero parar', 'quero sair', 'pode parar', 'pode parar por favor', 'por favor, parar', 'oi, quero parar', 'gostaria de parar', 'como faço para parar?', 'como parar?', 'vou parar, obrigado',
    'para de mandar', 'para de me avisar', 'pare de me mandar mensagem', 'para com isso', 'para por favor', 'parem de mandar mensagem', 'chega de mensagem', 'chega de avisos',
    'quero parar de receber', 'parar de receber avisos', 'quero deixar de seguir', 'deixar de receber os avisos', 'parar de avisar', 'parar avisos', 'desligar avisos', 'cancela os avisos', 'cancelar inscrição', 'desativar notificações',
    'não quero mais', 'nao quero mais receber', 'Não quero receber nada', 'não quero avisos', 'não quero seguir mais', 'não quero mais isso', 'não me mande mais', 'não manda mais', 'não me mande nada', 'não precisa mais avisar', 'não desejo receber mais',
    'me tira daqui', 'me tira da lista', 'me remove', 'me descadastra', 'quero me descadastrar', 'me apaga', 'apagar meus dados', 'apague os meus dados', 'excluir meus dados', 'apagar minha conta', 'quero que você pare', 'vocês podem parar de mandar?', 'boa noite, tudo bem? quero parar de receber', 'ok, pode parar', 'cancelar assinatura', 'tira meu número', 'me tira desse grupo', 'me tira daí', 'sair do grupo', 'favor não enviar mais', 'não quero mais, obrigado', 'PARAR 😡😡',
  ]) assert.equal(parada(f), 'sim', f);
});

test('para um assunto só', () => {
  for (const f of ['parar soundbar', 'tira a soundbar', 'cancelar avisos de soundbar', 'não quero mais soundbar', 'para de avisar de soundbar', 'quero deixar de seguir o Kindle', 'para kindle']) {
    assert.equal(parada(f), 'sim', f);
    assert.equal(quais(f).length, 1, f);
  }
  assert.ok(ambiguo(citados('para o kindle', ASSUNTOS).resto));
  assert.deepEqual(quais('parar soundbar e kindle').sort(), ['kindle', 'soundbar']);
});

test('outra conversa não apaga ninguém', () => {
  for (const f of [
    'para que serve?', 'para que serve isso', 'para quem é?', 'soundbar', 'oi', 'obrigado', 'quero tirar uma dúvida', 'caixa de som para tv', 'quero um roteador', 'para tv', 'para mim', '👍', '', 'não', 'não entendi', 'não é isso', 'não recebi nada',
    'não quero gastar muito', 'cancelamento de ruído', 'cancelador de ruído', 'fone que cancela ruído', 'desligamento automático', 'desligar a luz pelo celular', 'desliga sozinho?', 'me tira essa dúvida', 'me tira uma dúvida',
    'cancelei a compra, tem outro modelo?', 'cancelar a compra', 'não quero mais fio na sala', 'chega de fio! tem fone bluetooth?', 'soundbar para de funcionar', 'para kindle tem capa?', 'não quero mais kindle, só soundbar',
    'como faço para receber avisos?', 'como faço para receber mais avisos?', 'para receber avisos', 'como faço para seguir?', 'como faço para receber avisos de kindle?', 'para todos', 'para mais avisos', 'para o meu',
    'não é nada disso', 'não é mais isso', 'não preciso de nada, obrigado', 'não, mais nada', 'chega aqui?', 'chega mais', 'já sai?', 'sai mais avisos?', 'basta seguir?', 'basta me avisar', 'parei de receber avisos', 'apaga a mensagem',
    'como desligar a soundbar?', 'silenciar soundbar', 'apagar o kindle', 'como cancelar a assinatura do kindle?', 'como remover minha conta do kindle?', 'como tirar o nome do kindle?', 'não quero mais a assinatura do kindle', 'não pare de avisar', 'não quero parar de receber', 'não me avisaram',
    'tira tudo menos o kindle', 'o som para do nada', 'toca sem parar?', 'não avisa quando acaba a bateria?', 'sai de fábrica com pilha?',
  ]) assert.notEqual(parada(f), 'sim', f);
});

test('na dúvida, pergunta', () => {
  for (const f of ['não quero mais fio na sala', 'chega de fio! tem fone bluetooth?', 'queria parar com esses avisos chatos', 'como cancelo os avisos', 'para de encher', 'me tira dessa porcaria, quero sair daqui', 'como cancelo?', 'como eu paro isso?', 'apague tudo sobre mim', 'me deixa em paz', 'não me perturbe', 'vou bloquear', 'não quero', 'isso é spam', 'desisti', 'perdi o interesse', 'não tenho mais interesse', 'sem interesse', 'não, para', 'certo, chega', 'me esquece', 'não aguento mais', 'chega por hoje', 'parar por enquanto', 'parei de receber avisos']) assert.equal(parada(f), 'talvez', f);
  for (const f of ['não quero mais kindle, só soundbar', 'tira tudo menos o kindle']) assert.ok(falaEmTirar(citados(f, ASSUNTOS).resto), f);
  for (const f of ['cancelamento de ruído', 'quando sair novidade me avisa', 'quero um que não trave']) assert.equal(parada(f), '', f);
});

test('o "não" de quem responde ou reclama não é pedido para parar', () => {
  for (const f of ['não, quero receber', 'Não, me avisa', 'nao. quero seguir', 'não\nquero receber', 'agora não, me avisa', 'oi, não, quero receber', 'não - quero receber', 'não 😅 quero receber', 'você não manda mais avisos?', 'vc não manda mais nada', 'não manda mais nada?', 'vocês não avisam mais?']) assert.ok(naoDeConversa(f), f);
  for (const f of ['não quero mais', 'não me mande nada', 'você não precisa mais avisar', 'não quero mais!', 'não quero mais receber.', 'oi, não quero mais receber', 'não quero mais, obrigado', 'quer parar?', 'vocês podem parar de mandar?']) assert.ok(!naoDeConversa(f), f);
});

test('tirar um e pedir outro na mesma frase', () => {
  for (const f of ['não quero mais kindle, quero soundbar', 'tira o kindle e me avisa de soundbar', 'cancela kindle, quero soundbar', 'tudo menos o kindle']) assert.ok(umFica(citados(f, ASSUNTOS).resto), f);
  for (const f of ['parar soundbar e kindle', 'não quero mais receber soundbar nem kindle', 'para de avisar de soundbar e kindle']) assert.ok(!umFica(citados(f, ASSUNTOS).resto), f);
});

test('com o banco fora do ar, reconhece a parada sem saber os assuntos', () => {
  for (const f of ['parar', 'tira a soundbar', 'não quero mais soundbar', 'quero cancelar o kindle']) assert.ok(pareceParada(f), f);
  for (const f of ['soundbar', 'oi', 'quero um kindle']) assert.ok(!pareceParada(f), f);
});

test('acha o assunto pelo nome, por apelido e no plural', () => {
  for (const [f, ...ids] of [
    ['soundbar', 'soundbar'], ['Quero uma SOUNDBAR boa', 'soundbar'], ['soundbars', 'soundbar'], ['caixa de som para TV', 'soundbar'], ['wi-fi', 'wifi'], ['Wi-Fi em casa', 'wifi'], ['wifi', 'wifi'], ['roteadores', 'wifi'],
    ['fonte', 'fonte'], ['fonte para pc', 'fonte'], ['controle para pc', 'controle'], ['kindle ou soundbar?', 'soundbar', 'kindle'], ['geladeira'], ['fontenele'], [''],
  ]) assert.deepEqual(quais(f), ids, f);
  assert.equal(citados('Tira o Paperwhite!', ASSUNTOS).resto, 'tira o #');
  assert.equal(normalizar('  Pára!!  Já '), 'para ja');
});

test('mensagem comprida e repetida não trava', () => {
  for (const trecho of ['como eu ', 'ok valeu ', 'sim quero ', 'oi ', 'como eu faco para ', 'para ', 'para de ', 'nao quero mais ', 'eu quero que pode ', 'da para ', 'tira ', 'cancela a compra ', 'soundbar ', 'a', ' ', '-']) {
    const frase = trecho.repeat(4096 / trecho.length) + 'x';
    const antes = performance.now();
    parada(frase);
    pareceParada(frase);
    falaEmTirar(frase);
    pedePreco(frase);
    respostaCurta(frase);
    naoDeConversa(frase);
    assert.ok(performance.now() - antes < 100, trecho);
  }
});

test('pergunta de preço', () => {
  for (const f of ['me avisa quando baixar de R$ 500', 'qual o preço?', 'tem desconto?', 'soundbar barata', 'me avisa por 300 reais', 'quanto custa', 'mais barato']) assert.ok(pedePreco(f), f);
  for (const f of ['soundbar', 'oi', 'valeu']) assert.ok(!pedePreco(f), f);
});
