# Fire Arrows

<a href="https://fatlard1993.github.io/ender-index/mod/github/fatlard1993/fire-arrows"><img src="https://fatlard1993.github.io/ender-index/badge.svg" alt="Get it on ender index"></a>

Three arrows that carry something to where they land: a torch, fire, or a block of TNT.

![The three arrows against a stone brick wall: a torch arrow, a fire arrow and an explosive arrow tipped with TNT](screenshots/arrows.png)

| Arrow | Crafted from | Where it lands |
|-------|--------------|----------------|
| **Torch Arrow** | an arrow and a torch | Sets a torch on the face it strikes: standing on a top, fixed to a side |
| **Fire Arrow** (4) | four arrows and a fire charge | Flies burning: sets fire where it lands, sets what it hits alight, and lights TNT, candles and campfires it strikes |
| **Explosive Arrow** (4) | four arrows and a block of TNT | Goes off at whatever it strikes, with less than TNT's force |

They are ammunition like any other arrow: a bow draws them, a crossbow loads them, a dispenser fires them.

## Where they land

- **A torch arrow** leaves its torch on the block it hits. Where a torch cannot go (a ceiling, water, ground the shooter may not build on), the torch drops there instead. The arrow itself is left stuck in the block and picks up as a plain arrow.
- **A fire arrow** is an arrow on fire, the same as one from a bow with Flame, so everything the game already does with a burning arrow it does: a mob or player it hits burns, TNT it strikes is lit, a candle or campfire catches. It also sets fire on the face it strikes, as flint and steel would, so wood and anything else that burns catches; not on ground its shooter could not build on. Water and rain put it out. Once it lands it is a plain arrow to pick up, the charge spent.
- **An explosive arrow** explodes where it hits, block or creature, and is gone. Under TNT's force: it takes a bite out of a wall rather than a room out of a house. The shooter is who the explosion answers to.

![A torch fixed to a stone wall at night where a torch arrow struck it, the plain arrow still stuck beside it](screenshots/torch-arrow.jpg)
![A stone brick wall after an explosive arrow: a hole the size of a few blocks through the middle, the rest standing](screenshots/explosive-arrow-hole.jpg)

Two of them answer to what ops have trusted the shooter with on Pandorical's trust page. An explosive arrow from someone without explosives lands as a plain arrow. A fire arrow from someone without fire still burns what it hits, but sets no fire where it lands. Arrows from dispensers and mobs answer to nobody.

## At the fletching table

With [Fletch Craft](https://github.com/fatlard1993/fletch-craft) installed, the fletching table makes them too:

- three torches over three arrows: three torch arrows
- a fire charge set among five arrows: five fire arrows, one more than the crafting table gives
- a block of TNT set among five arrows: five explosive arrows

## For server owners

### Settings

On the Fire Arrows page of the Pandorical mods menu, for ops, and in `config/fire-arrows.json`:

| Setting | Default | |
|---------|---------|---|
| Explosive arrows break blocks (`explosiveBreaksBlocks`) | on | Off, an explosive arrow still hurts what it hits and leaves the ground as it was |

### Pandorical

Fire Arrows runs on the server, and needs [Fabric API](https://modrinth.com/mod/fabric-api) and [Pandorical](https://github.com/fatlard1993/pandorical) there. Pandorical delivers the three items, their names and their pictures to every player who joins, who needs it on their own game too: a server running it turns away a Java game without it. In flight each is the game's own arrow, so it is drawn the way any arrow is.

### Development

Installing and building are in [DEVELOPMENT.md](DEVELOPMENT.md).

### License

MIT, see [LICENSE](LICENSE).
