/** Where the ground is in the pictures of Adorninho and of the people (tools/art/topdown.py): a share of their height. */
export const FEET = 65 / 72;

/**
 * Depths. What lies or stands on the ground is drawn back to front by how far down the level it
 * is. The water goes over all of that once it has passed, and under whatever is still ahead of it
 * or stands taller than it.
 */
export const DEPTH = { ground: 0, under: 1000, afloat: 4500, over: 5000, calls: 8000, ui: 9000 } as const;
