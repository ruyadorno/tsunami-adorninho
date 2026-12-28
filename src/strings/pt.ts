import type { Words } from './en';

/** Every piece of interface text, in the Portuguese of Brazil. The keys are those of src/strings/en.ts. */
export const PT: Words = {
  name: 'Adorninho contra o Tsunami 2',
  language: 'PORTUGUÊS',
  html: 'pt-BR',
  thousands: '.',
  hud: { score: 'PONTOS', lives: 'VIDAS', stage: 'FASE', wave: 'ONDA' },
  buttons: { left: 'Esquerda', jump: 'Pular', right: 'Direita', sound: 'Som', pause: 'Pausa', options: 'Opções' },
  rotate: 'Vire o celular em pé para jogar',
  title: { play: 'APERTE UM BOTÃO' },
  levels: {
    level: 'FASE {n}',
    where: '{place}, {hour}',
    places: { seafront: 'RUMO À ORLA', street: 'RUMO À RUA', village: 'RUMO À VILA', lighthouse: 'RUMO AO FAROL' },
    hours: { morning: 'MANHÃ', midday: 'MEIO-DIA', afternoon: 'TARDE', sunset: 'PÔR DO SOL', night: 'NOITE' },
  },
  card: {
    fresh: 'NOVO',
    people: '{n} PESSOAS',
    person: '1 PESSOA',
    finish: 'CHEGAR',
    everybody: 'TODO MUNDO: {n}',
    go: 'APERTE UM BOTÃO',
    moves: { steer: 'SEGURE PARA VIRAR', hop: 'PULO', crate: 'CAIA NUM CAIXOTE', bounce: 'CAIA NUM GUARDA-SOL', spin: 'MESMO LADO 2X: PIÃO', flip: 'PULE DE NOVO: MORTAL', leap: 'PIÃO E PULO: SALTO', surge: 'ONDA GRANDE VEM VELOZ', wet: 'CHÃO MOLHADO: DERRAPA', board: 'PRANCHA: PEGUE A ONDA', alley: 'FIQUE NOS BECOS' },
  },
  calls: { flip: 'MORTAL!', spin: 'PIÃO!', leap: 'SALTO!', bounce: 'BOING!', dodge: 'POR POUCO!', crate: 'CRASH!', wake: 'VEM!', lost: 'TCHAU!', freeze: 'CONGELOU!', surge: 'ONDÃO!', ouch: 'AI!', push: 'PRA TRÁS!', life: '+1 VIDA', surf: 'SURFE!', whistle: 'PRIIII!' },
  tally: { people: 'PESSOAS', wave: 'ONDA', tricks: 'MANOBRAS', lives: 'VIDAS', metres: '{n} m', again: 'JOGAR DE NOVO', soon: 'MAIS FASES EM BREVE' },
  game: { gameOver: 'GAME OVER', caught: 'A ONDA PEGOU ELE!', retry: 'TENTAR DE NOVO', surge: 'LÁ VEM ONDA GRANDE!' },
  pause: { title: 'PAUSA', resume: 'CONTINUAR', sound: 'SOM', music: 'MÚSICA', on: 'SIM', off: 'NÃO', setting: '{name}: {value}', restart: 'REINICIAR A FASE', quit: 'SAIR PARA O INÍCIO', language: 'IDIOMA', back: 'VOLTAR', lose: 'SEUS {score} PONTOS SERÃO PERDIDOS', keep: 'CONTINUAR JOGANDO' },
};
