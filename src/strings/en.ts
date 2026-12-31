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
  /** The menu of the title. `press` stands where the menu is not: on a card that waits for any button. */
  title: { play: 'PLAY', resume: 'RESUME', newGame: 'NEW GAME', story: 'STORY', tips: 'TIPS', scores: 'BEST RUNS', album: 'ALBUM', share: 'SHARE', choose: 'CHOOSE', ok: 'OK', press: 'PRESS ANY BUTTON' },
  /** Where a level ends, and at what hour: "TO THE SEAFRONT, MORNING". */
  levels: {
    level: 'LEVEL {n}',
    where: '{place}, {hour}',
    places: { seafront: 'TO THE SEAFRONT', street: 'TO THE STREET', village: 'TO THE VILLAGE', lighthouse: 'TO THE LIGHTHOUSE' },
    hours: { morning: 'MORNING', midday: 'MIDDAY', afternoon: 'AFTERNOON', sunset: 'SUNSET', dusk: 'DUSK', night: 'NIGHT', dawn: 'DAWN' },
  },
  /** The card a level opens with: the one new thing in it, and what each hibiscus asks. Each line 22 letters at most. */
  card: {
    fresh: 'NEW',
    people: '{n} PEOPLE',
    person: '1 PERSON',
    finish: 'FINISH',
    everybody: 'EVERYBODY: {n}',
    go: 'PRESS ANY BUTTON',
    moves: { steer: 'HOLD TO STEER', hop: 'HOP', crate: 'LAND ON A CRATE', bounce: 'LAND ON A PARASOL', spin: 'SAME SIDE TWICE: SPIN', flip: 'JUMP AGAIN: FLIP', leap: 'SPIN, JUMP: LEAP', surge: 'BIG WAVES COME FASTER', wet: 'WET GROUND: WIDE TURNS', board: 'SURFBOARD: RIDE IT', alley: 'KEEP TO THE ALLEYS', weed: 'SEAWEED SLOWS: JUMP IT', mud: 'MUD SLOWS YOU: JUMP IT', gull: 'SEAGULLS: STAY DOWN', flags: 'BUNTING: DO NOT JUMP', wind: 'GUSTS PUSH YOU ASIDE', fast: 'FAST WAVE: OPEN CRATES' },
  },
  /** What is called out over the play view as it happens. Short: they are read at a run. */
  calls: { flip: 'FLIP!', spin: 'SPIN!', leap: 'LEAP!', bounce: 'BOING!', dodge: 'CLOSE!', crate: 'CRASH!', wake: 'COME ON!', lost: 'BYE!', freeze: 'FROZEN!', surge: 'BIG WAVE!', ouch: 'OUCH!', push: 'BACK!', life: '+1 LIFE', surf: 'SURF!', whistle: 'PRIIII!', soft: 'SQUELCH!', wind: 'WHOOSH!' },
  /** The count at the end of a level. */
  tally: { people: 'PEOPLE', wave: 'WAVE', tricks: 'TRICKS', lives: 'LIVES', metres: '{n} m', next: 'NEXT LEVEL', end: 'TO THE LIGHTHOUSE!' },
  game: { gameOver: 'GAME OVER', caught: 'THE WAVE GOT HIM!', retry: 'TRY AGAIN', surge: 'BIG WAVE COMING!' },
  pause: { title: 'PAUSED', resume: 'RESUME', sound: 'SOUND', music: 'MUSIC', on: 'ON', off: 'OFF', /** A setting and what it is set to, on one button. */ setting: '{name}: {value}', restart: 'RESTART LEVEL', quit: 'QUIT TO TITLE', language: 'LANGUAGE', back: 'BACK', lose: 'YOUR SCORE OF {score} WILL BE LOST', keep: 'KEEP PLAYING' },
  /** The board of the twenty-one levels. */
  board: { title: 'LEVELS', locked: 'NOT OPEN YET', best: 'BEST {score}', back: 'BACK', choose: 'CHOOSE', ok: 'PLAY' },
  initials: { title: 'YOUR INITIALS', score: 'SCORE', letter: 'LETTER', ok: 'OK' },
  scores: { title: 'BEST RUNS', empty: 'NO RUNS YET', share: 'SHARE', back: 'BACK' },
  months: ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'],
  /** A friend's score, brought by a shared link. */
  dare: { open: '{name} DARES YOU: {score}', beaten: 'YOU BEAT {name}!' },
  /** What goes out with a postcard, and the buttons of the sheet it goes out from. */
  share: {
    heading: 'Adorninho against the Tsunami 2',
    run: 'I ran {reached} with {people} people saved and {score} points.',
    reached: { seafront: 'for the seafront', street: 'for the street market', village: 'for the village', lighthouse: 'all the way to the lighthouse' },
    beat: 'Can you beat me?',
    beatYou: 'I beat you, {name}! Your turn:',
    game: 'Run from the wave and wake up the whole beach with Adorninho:',
    sticker: 'I got the "{name}" sticker in Adorninho against the Tsunami 2 ({count} of {total}).',
    album: 'My sticker album in Adorninho against the Tsunami 2: {count} of {total}.',
    play: 'Play:',
    send: 'SHARE',
    copy: 'COPY TEXT',
    save: 'SAVE PICTURE',
    close: 'CLOSE',
    sent: 'Sent!',
    again: 'It did not go. Try again.',
    copied: 'Copied!',
    saved: 'Saved!',
    /** On the postcard itself. */
    card: { score: 'POINTS', people: 'PEOPLE SAVED', levels: 'LEVELS', stickers: 'STICKERS' },
  },
  album: { title: 'STICKER ALBUM', back: 'BACK', choose: 'CHOOSE', ok: 'SHOW', secret: '???', secretHow: 'A SECRET STICKER', got: 'NEW STICKER!' },
  /** The stickers: a name, and how each is earned. A few names are Portuguese on purpose, as print from the game's world. */
  stickers: {
    morning: { name: 'First run', how: 'Finish level 1' },
    seafront: { name: 'Calçadão', how: 'Finish level 7, the last of the seafront' },
    street: { name: 'Feira livre', how: 'Finish level 14, the last of the street market' },
    village: { name: 'Vila', how: 'Finish level 20, the last of the village' },
    lighthouse: { name: 'Farol', how: 'Finish level 21, at the lighthouse' },
    dry: { name: 'Dry feet', how: 'From level 5 on: big waves, and the water never nearer than 10 m' },
    clean: { name: 'Sure-footed', how: 'No stumble in a level from 12 on' },
    flip: { name: 'Mortal', how: 'A front flip with 7 people behind you' },
    spin: { name: 'Pião', how: 'One spin through 3 things' },
    chain: { name: 'Combo x5', how: 'Chain 5 tricks' },
    traffic: { name: 'Over the traffic', how: '3 front flips over things on wheels in one level' },
    surfer: { name: 'Surfista', how: 'Ride the surfboard with 6 people behind you' },
    bouquet: { name: 'Bouquet', how: '3 hibiscus in 7 levels' },
    garden: { name: 'Garden', how: '3 hibiscus in every level' },
    baker: { name: 'Padaria', how: '800 pão de queijo, over all your games' },
    crowd: { name: 'Mutirão', how: '150 people brought to a deck, over all your games' },
    caramelo: { name: 'Caramelo', how: 'Bring Caramelo all the way to the lighthouse' },
    lifeguard: { name: 'Salva-vidas', how: "One whistle of the lifeguard's wakes four" },
    olympic: { name: 'Volta olímpica', how: 'The whole game without losing a life' },
    close: { name: 'By a hair', how: 'Everybody of 4 or more home, though the wave came within 6 m' },
  },
  /** How to play: a page a move, shown as it is told. */
  tips: {
    title: 'TIPS',
    next: 'NEXT',
    back: 'BACK',
    pages: {
      steer: { name: 'CARVE', how: 'HOLD A SIDE TO TURN THAT WAY. LET GO AND HE RUNS STRAIGHT ON.' },
      hop: { name: 'HOP', how: 'JUMP OVER WHAT IS LOW. HOLD IT A LITTLE LONGER TO GO HIGHER.' },
      wake: { name: 'WAKE THEM UP', how: 'RUN CLOSE PAST SOMEBODY AND THEY FOLLOW. EACH ONE MULTIPLIES YOUR POINTS.' },
      crate: { name: 'CRATES', how: 'LAND ON A CRATE TO OPEN IT. BLUE FREEZES THE WAVE, RED THROWS IT BACK.' },
      bounce: { name: 'PARASOL', how: 'COME DOWN ON A PARASOL AND IT THROWS YOU UP AGAIN.' },
      spin: { name: 'SPIN', how: 'THE SAME SIDE TWICE, FAST: A QUICK SIDESTEP THAT LETS MOVING THINGS THROUGH.' },
      flip: { name: 'FRONT FLIP', how: 'JUMP AGAIN IN THE AIR. IT GOES HIGHER, AND PAYS FOR EVERYBODY BEHIND YOU.' },
      leap: { name: 'LONG LEAP', how: 'JUMP DURING A SPIN, OR JUST AFTER IT, TO FLY A LONG WAY SIDEWAYS.' },
    },
  },
  /** The story, a line a picture: how the day begins, and how it ends at the lighthouse. */
  story: {
    intro: ['A PERFECT BEACH DAY. EVERYBODY IS DOZING IN THE SUN.', 'ADORNINHO SEES IT FIRST: THE SEA HAS GONE A VERY LONG WAY OUT...', '...AND IT IS COMING BACK ALL AT ONCE! WAKE THEM UP AND RUN!'],
    ending: ['THE LAMP IS LIT AND THE DOOR IS OPEN. THE LIGHTHOUSE HAS ROOM FOR EVERYBODY.', 'FROM ITS WINDOW THEY WATCH THE WATER GO BACK DOWN, UNDER THE FULL MOON.', 'EVERYBODY IS HERE. EVEN THE ONES WHO CAME BY AIR BED.', 'THE BEACH WILL STILL BE THERE TOMORROW. TODAY: PÃO DE QUEIJO FOR ALL!'],
    next: 'NEXT',
    skip: 'SKIP',
    saved: 'PEOPLE SAVED: {n}',
  },
} as const;

/** The same shape with any words in it: what every other language has to fill in, key for key and line for line. */
type Loose<T> = T extends string ? string : { readonly [K in keyof T]: Loose<T[K]> };
export type Words = Loose<typeof EN>;
