/**
 * Every piece of interface text, in English. Each other language is a second copy of this object
 * with the same keys (src/strings/pt.ts, src/strings/fr.ts), and src/strings.ts picks the one the browser asks for.
 */
export const EN = {
  /** The game's name, the language as a page declares it, and how numbers are written. */
  name: 'Adorninho against the Tsunami 2',
  /** The language's own name for itself, which is how the menu lists it in every language. */
  language: 'ENGLISH',
  html: 'en',
  thousands: ',',
  hud: { score: 'SCORE', lives: 'LIVES', stage: 'STAGE', wave: 'WAVE' },
  buttons: { left: 'Left', jump: 'Jump', right: 'Right', sound: 'Sound', pause: 'Pause', options: 'Options' },
  rotate: 'Turn your phone upright to play',
  title: { play: 'PRESS ANY BUTTON' },
  /** Where a level ends, and at what hour: "TO THE SEAFRONT, MORNING". */
  levels: {
    level: 'LEVEL {n}',
    where: '{place}, {hour}',
    places: { seafront: 'TO THE SEAFRONT', street: 'TO THE STREET', village: 'TO THE VILLAGE', lighthouse: 'TO THE LIGHTHOUSE' },
    hours: { morning: 'MORNING', midday: 'MIDDAY', afternoon: 'AFTERNOON', sunset: 'SUNSET', night: 'NIGHT' },
  },
  /** The card a level opens with: the one new thing in it, and what each hibiscus asks. Each line 22 letters at most. */
  card: {
    fresh: 'NEW',
    people: '{n} PEOPLE',
    person: '1 PERSON',
    finish: 'FINISH',
    everybody: 'EVERYBODY: {n}',
    go: 'PRESS ANY BUTTON',
    moves: { steer: 'HOLD TO STEER', hop: 'HOP', crate: 'LAND ON A CRATE', bounce: 'LAND ON A PARASOL', spin: 'SAME SIDE TWICE: SPIN', flip: 'JUMP AGAIN: FLIP', leap: 'SPIN, JUMP: LEAP', surge: 'BIG WAVES COME FASTER', wet: 'WET GROUND: WIDE TURNS', board: 'SURFBOARD: RIDE IT', alley: 'KEEP TO THE ALLEYS' },
  },
  /** What is called out over the play view as it happens. Short: they are read at a run. */
  calls: { flip: 'FLIP!', spin: 'SPIN!', leap: 'LEAP!', bounce: 'BOING!', dodge: 'CLOSE!', crate: 'CRASH!', wake: 'COME ON!', lost: 'BYE!', freeze: 'FROZEN!', surge: 'BIG WAVE!', ouch: 'OUCH!', push: 'BACK!', life: '+1 LIFE', surf: 'SURF!', whistle: 'PRIIII!' },
  /** The count at the end of a level. */
  tally: { people: 'PEOPLE', wave: 'WAVE', tricks: 'TRICKS', lives: 'LIVES', metres: '{n} m', again: 'PLAY AGAIN', soon: 'MORE LEVELS SOON' },
  game: { gameOver: 'GAME OVER', caught: 'THE WAVE GOT HIM!', retry: 'TRY AGAIN', surge: 'BIG WAVE COMING!' },
  pause: { title: 'PAUSED', resume: 'RESUME', sound: 'SOUND', music: 'MUSIC', on: 'ON', off: 'OFF', /** A setting and what it is set to, on one button. */ setting: '{name}: {value}', restart: 'RESTART LEVEL', quit: 'QUIT TO TITLE', language: 'LANGUAGE', back: 'BACK', lose: 'YOUR SCORE OF {score} WILL BE LOST', keep: 'KEEP PLAYING' },
} as const;

/** The same shape with any words in it: what every other language has to fill in, key for key and line for line. */
type Loose<T> = T extends string ? string : { readonly [K in keyof T]: Loose<T[K]> };
export type Words = Loose<typeof EN>;
