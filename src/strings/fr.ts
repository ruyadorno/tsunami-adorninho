import type { Words } from './en';

/** Every piece of interface text, in French. The keys are those of src/strings/en.ts. */
export const FR: Words = {
  name: 'Adorninho contre le Tsunami 2',
  language: 'FRANÇAIS',
  html: 'fr',
  thousands: '\u202f',
  hud: { score: 'SCORE', lives: 'VIES', stage: 'NIVEAU', wave: 'VAGUE' },
  buttons: { left: 'Gauche', jump: 'Sauter', right: 'Droite', sound: 'Son', pause: 'Pause', options: 'Options' },
  rotate: 'Tourne ton téléphone à la verticale pour jouer',
  title: { play: 'APPUIE SUR UN BOUTON' },
  levels: {
    level: 'NIVEAU {n}',
    where: '{place}, {hour}',
    places: { seafront: 'VERS LA PROMENADE', street: 'VERS LA RUE', village: 'VERS LE VILLAGE', lighthouse: 'VERS LE PHARE' },
    hours: { morning: 'MATIN', midday: 'MIDI', afternoon: 'APRÈS-MIDI', sunset: 'COUCHANT', night: 'NUIT' },
  },
  card: {
    fresh: 'NOUVEAU',
    people: '{n} PERSONNES',
    person: '1 PERSONNE',
    finish: 'ARRIVER',
    everybody: 'TOUT LE MONDE : {n}',
    go: 'APPUIE SUR UN BOUTON',
    moves: { steer: 'MAINTIENS POUR TOURNER', hop: 'SAUT', spin: 'TOUPIE', flip: 'SALTO AVANT', leap: 'GRAND SAUT' },
  },
  calls: { flip: 'SALTO !', spin: 'TOUPIE !', leap: 'SAUT !', bounce: 'BOING !', dodge: 'DE PEU !', crate: 'CRAC !', wake: 'VIENS !', lost: 'SALUT !', freeze: 'GELÉE !', surge: 'DÉFERLANTE !', ouch: 'AÏE !' },
  tally: { people: 'PERSONNES', wave: 'VAGUE', tricks: 'FIGURES', lives: 'VIES', metres: '{n} m', again: 'REJOUER', soon: "D'AUTRES NIVEAUX BIENTÔT" },
  game: { gameOver: 'GAME OVER', caught: "LA VAGUE L'A EU !", retry: 'RÉESSAYER' },
  pause: { title: 'PAUSE', resume: 'REPRENDRE', sound: 'SON', music: 'MUSIQUE', on: 'OUI', off: 'NON', setting: '{name} : {value}', restart: 'REFAIRE LE NIVEAU', quit: 'RETOUR AU TITRE', language: 'LANGUE', back: 'RETOUR', lose: 'TON SCORE DE {score} SERA PERDU', keep: 'CONTINUER À JOUER' },
};
