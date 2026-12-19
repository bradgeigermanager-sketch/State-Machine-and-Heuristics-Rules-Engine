Here you go — a real seed graph, not just a glossary. 3 files that stay in sync.

Copy each block into its own file: `nodes.csv`, `edges.csv`, `events.csv`

### 1. `nodes.csv`

```csv
id,name,type,system,definition,source_url
n001,MMORPG,System,Meta,"Massively multiplayer online role-playing game. A persistent world where many players are online at once.",http://benisworld.com/blog/mmorpg-terms-explained/
n002,Tank,Role,Combat,"High-survivability role that deliberately pulls aggro and absorbs boss hits.",https://coingate.[STRIPPED 86 bytes]
n003,Healer,Role,Combat,"Restores health, cleanses debuffs, and applies shields.",https://coingate.[STRIPPED 86 bytes]
n004,DPS,Role,Combat,"Damage Per Second. Both a measurement of damage output and the role whose job is to deal it.",https://referently.com/gaming-glossary-terms-every-player-should-know/
n005,Support,Role,Combat,"Role focused on buffing allies, debuffing enemies, and controlling fights.",https://coingate.[STRIPPED 86 bytes]
n006,Off-Tank,Role,Combat,"Second tank. Picks up adds, taunts when main tank is debuffed, or tanks a second boss.",https://coingate.[STRIPPED 86 bytes]
n007,Glass Cannon,Role,Combat,"Maximum damage, minimum survival. Hits like a truck, dies if anything looks at it.",https://coingate.[STRIPPED 86 bytes]
n008,Aggro,Mechanic,Combat,"Who an enemy is attacking. Hidden threat score per player.",https://www.new2gaming.[STRIPPED 68 bytes]
n009,Threat,Mechanic,Combat,"Numeric score that determines Aggro. Damage and healing raise it.",https://www.new2gaming.[STRIPPED 68 bytes]
n010,Taunt,Mechanic,Combat,"Ability that forces an enemy to attack you and sets your Threat to top.",https://www.new2gaming.[STRIPPED 68 bytes]
n011,Crowd Control,Mechanic,Combat,"Any effect that limits what an enemy can do: stun, root, slow, silence, fear, knockback.",https://www.overpowered.gg/en/glossary/crowd-control
n012,Stun,Mechanic,Combat,"Hard CC. Target cannot move, attack, or cast until it ends.",https://www.overpowered.gg/en/glossary/crowd-control
n013,Root,Mechanic,Combat,"Stops movement but lets target still attack/cast.",https://www.overpowered.gg/en/glossary/crowd-control
n014,Snare,Mechanic,Combat,"Slows movement speed.",https://www.overpowered.gg/en/glossary/crowd-control
n015,Silence,Mechanic,Combat,"Blocks spellcasting, but target can still move and use basic attacks.",https://www.overpowered.gg/en/glossary/crowd-control
n016,DoT,Mechanic,Combat,"Damage over Time. Poison, burn, or bleed that ticks damage.",https://referently.com/gaming-glossary-terms-every-player-should-know/
n017,HoT,Mechanic,Combat,"Heal over Time. Restores health in ticks.",https://referently.com/gaming-glossary-terms-every-player-should-know/
n018,Buff,Mechanic,Combat,"Temporary positive effect: +damage, +speed, +defense.",https://referently.com/gaming-glossary-terms-every-player-should-know/
n019,Debuff,Mechanic,Combat,"Temporary negative effect: -defense, slow, reduced healing.",https://referently.com/gaming-glossary-terms-every-player-should-know/
n020,Cooldown,Mechanic,Combat,"Wait time after using an ability before you can use it again.",https://referently.com/gaming-glossary-terms-every-player-should-know/
n021,GCD,Mechanic,Combat,"Global Cooldown. Short shared cooldown triggered by most abilities.",https://referently.com/gaming-glossary-terms-every-player-should-know/
n022,Proc,Mechanic,Combat,"Bonus effect that triggers by chance or condition.",https://referently.com/gaming-glossary-terms-every-player-should-know/
n023,AoE,Mechanic,Combat,"Area of Effect. Ability that hits everything in a radius or zone.",https://referently.com/gaming-glossary-terms-every-player-should-know/
n024,Rotation,Mechanic,Combat,"Optimal order to press abilities in combat to maximize output.",https://wowforeverplaybook.com/wow-forever-builds
n025,Burst,Mechanic,Combat,"Huge damage/healing in a very short window using cooldowns.",https://wowforeverplaybook.com/wow-forever-builds
n026,Sustain,Mechanic,Combat,"Steady long-term output without cooldowns.",https://wowforeverplaybook.com/wow-forever-builds
n027,Class,System,Progression,"Character archetype — Warrior, Mage, Priest, Rogue. Defines weapons and abilities.",https://wowforeverplaybook.com/wow-forever-builds
n028,Spec,System,Progression,"Sub-path within a class. e.g. Priest Holy vs Shadow. Same class, different job.",https://eathealthy365.com/a-breakdown-of-the-classic-wow-talent-trees/
n029,Talent Tree,System,Progression,"Branching tree of passive bonuses and new abilities. Spend points as you level.",https://eathealthy365.com/a-breakdown-of-the-classic-wow-talent-trees/
n030,Build,System,Progression,"Complete setup: spec + talents + gear + rotation + stats.",https://wowforeverplaybook.com/wow-forever-builds
n031,XP,Resource,Progression,"Points earned for killing, questing, exploring. Fill bar, level up.",https://www.archagestudios.com/guides/xp-curves/
n032,XP Curve,System,Progression,"Formula for how much XP each level costs. Usually polynomial or exponential.",https://www.archagestudios.com/guides/xp-curves/
n033,Item Level,Metric,Progression,"Single number summarizing a piece of gear's overall power.",https://thebigmmorpglist.com/mmo-glossary/
n034,BiS,Item,Progression,"Best in Slot. Single best item for a specific gear slot for your class/build in that patch.",https://thebigmmorpglist.com/mmo-glossary/
n035,Gear,Item,Progression,"Equippable items that provide stats. Armor, weapons, trinkets.",https://thebigmmorpglist.com/mmo-glossary/
n036,Consumable,Item,Progression,"One-use item: potion, food buff, flask, scroll.",https://www.icy-veins.com/wow-forever/professions-overview
n037,RNG,Mechanic,Progression,"Random Number Generation. Luck system behind crits, loot drops, procs.",https://www.digicalcs.com/en/blog/loot-drop-probability-guide
n038,Loot Table,System,Progression,"Full list of possible drops from an enemy/chest and their weights.",https://www.digicalcs.com/en/blog/loot-drop-probability-guide
n039,Drop Rate,Metric,Progression,"Probability an enemy/chest gives a specific item.",https://www.digicalcs.com/en/blog/loot-drop-probability-guide
n040,Lockout,Mechanic,Progression,"Timer preventing loot from same boss/instance again until reset.",https://www.wowforever.games/2180.html
n041,Attunement,Mechanic,Progression,"Permanent unlock — quest chain or key — required to enter a raid/dungeon.",https://www.wowforever.games/2103.html
n042,Endgame,Content,Progression,"Content at max level: raids, Mythic+ dungeons, rated PvP, high-tier crafting.",https://www.wowforever.games/2180.html
n043,Main,Actor,Progression,"Primary character — raid on, gear first, invest most time in.",https://www.archagestudios.com/glossary/
n044,Alt,Actor,Progression,"Alternate character. For other classes, farming extra lockouts.",https://www.archagestudios.com/glossary/
n045,Meta,System,Progression,"Metagame. Strategies, classes, builds community considers strongest right now.",https://www.archagestudios.com/glossary/
n046,Nerf,Event,Progression,"Developer change that makes something weaker.",https://www.archagestudios.com/glossary/
n047,Buff_Patch,Event,Progression,"Developer change that makes something stronger. Distinct from Buff mechanic.",https://www.archagestudios.com/glossary/
n048,Grind,Mechanic,Progression,"Repetitive play mainly to earn progress — XP, rep, currency.",https://www.archagestudios.com/glossary/
n049,Farm,Mechanic,Progression,"Killing same boss / running same dungeon over and over for specific drop.",http://benisworld.com/blog/mmorpg-terms-explained/
n050,Quest,Content,Story,"Task given by NPC or game — kill X, collect Y, talk to Z — rewards XP, gold, items.",https://en.m.wikipedia.org/wiki/Quest_(video_gaming)
n051,MSQ,Content,Story,"Main Scenario Quest. Mandatory main-story chain.",https://ffxiv.consolegameswiki.com/mediawiki/index.php?title=Quest&oldid=669956&mobileaction=toggle_view_mobile
n052,Side Quest,Content,Story,"Optional quest off main path. Extra XP, lore, gold.",https://ffxiv.consolegameswiki.com/mediawiki/index.php?title=Quest&oldid=669956&mobileaction=toggle_view_mobile
n053,Daily Quest,Content,Story,"Repeatable quest that resets every day.",https://ffxiv.consolegameswiki.com/mediawiki/index.php?title=Quest&oldid=669956&mobileaction=toggle_view_mobile
n054,Weekly Quest,Content,Story,"Repeatable quest that resets once per week. Bigger rewards.",https://ffxiv.consolegameswiki.com/mediawiki/index.php?title=Quest&oldid=669956&mobileaction=toggle_view_mobile
n055,Fetch Quest,Content,Story,"Bring me 10 wolf pelts. Collect items and return them.",https://en.m.wikipedia.org/wiki/Quest_(video_gaming)
n056,Escort Quest,Content,Story,"Protect an NPC while they walk to a destination.",https://en.m.wikipedia.org/wiki/Quest_(video_gaming)
n057,Faction,System,Story,"Allied group — race, kingdom, guild — with own NPCs, vendors, quests.",https://Wowwiki.com/wiki/Faction
n058,Reputation,Metric,Story,"How much a faction likes you. Earned by quests and killing enemies.",https://origin.ludo.guide/guide/everquest-ii/characters-builds/faction-reputation
n059,Lore,Content,Story,"World backstory — history, gods, wars, characters.",https://origin.ludo.guide/guide/everquest-ii/characters-builds/faction-reputation
n060,NPC,Actor,World,"Non-Player Character. Quest givers, vendors, townsfolk.",https://en.wikipedia.org/wiki/Mob_(computer_gaming)
n061,Mob,Actor,World,"Hostile computer-controlled enemy you can attack.",https://en.wikipedia.org/wiki/Mob_(computer_gaming)
n062,Boss,Actor,World,"Powerful unique enemy at end of dungeon or raid with mechanics and best loot.",https://draftborn.com/blog/what-is-a-raid/
n063,Dungeon,Content,World,"Small-group instanced area (usually 3-5 players) with mobs and final boss.",https://draftborn.com/blog/what-is-a-raid/
n064,Raid,Content,World,"Large-group endgame content (10-30+ players) with harder bosses and weekly lockout.",https://draftborn.com/blog/what-is-a-raid/
n065,Party,Actor,Social,"Temporary small group for dungeon, quest, or PvP.",https://plarium.[STRIPPED 73 bytes]
n066,Guild,Actor,Social,"Persistent named player organization with ranks, shared bank, chat, long-term goals.",https://plarium.[STRIPPED 73 bytes]
n067,PUG,Actor,Social,"Pick-Up Group. Group of strangers assembled on the spot.",https://abbreviationlist.com/gaming-slang-abbreviations/
n068,Wipe,Event,Social,"Entire group dies in encounter. Boss resets to full health.",https://draftborn.com/blog/what-is-a-raid/
n069,Rez,Mechanic,Social,"Resurrect. Bringing dead player back to life in place.",https://draftborn.com/blog/what-is-a-raid/
n070,Gold,Currency,Economy,"Primary in-game currency. Earned from quests, vendoring, AH sales.",https://zarhold.com/en/blog/aukcion-v-mmorpg
n071,Auction House,System,Economy,"Player-to-player marketplace. Sellers list, buyers buy instantly.",https://zarhold.com/en/blog/aukcion-v-mmorpg
n072,Listing Fee,Mechanic,Economy,"Paid up front when you list an item. Refunded if sells, lost if expires.",https://zarhold.com/en/blog/aukcion-v-mmorpg
n073,Sale Fee,Mechanic,Economy,"% cut taken from sale price when item sells. Major gold sink.",https://zarhold.com/en/blog/aukcion-v-mmorpg
n074,Gold Sink,System,Economy,"Mechanic that permanently deletes gold from economy: AH tax, repairs, mounts.",https://zarhold.com/en/blog/aukcion-v-mmorpg
n075,Gold Faucet,System,Economy,"Mechanic that creates new gold: quest rewards, vendor trash, daily quests.",https://zarhold.com/en/blog/aukcion-v-mmorpg
n076,Inflation,Metric,Economy,"General rise in prices when gold faucets exceed gold sinks.",https://irdeto.com/blog/bot-driven-cheating-impact-mmo-economies
n077,Botting,Actor,Economy,"Automated programs playing 24/7 to farm gold, XP, items.",https://irdeto.com/blog/bot-driven-cheating-impact-mmo-economies
n078,RMT,System,Economy,"Real-Money Trading. Selling in-game gold/items for real cash outside official systems.",https://irdeto.com/blog/bot-driven-cheating-impact-mmo-economies
n079,Profession,System,Economy,"Trade skill — Blacksmithing, Alchemy — leveled by doing it.",https://www.icy-veins.com/wow-forever/professions-overview
n080,Gathering Profession,System,Economy,"Collects raw materials: Mining, Herbalism, Skinning.",https://www.icy-veins.com/wow-forever/professions-overview
n081,Crafting Profession,System,Economy,"Turns raw materials into gear, potions, enchants, gadgets.",https://www.icy-veins.com/wow-forever/professions-overview
n082,Mats,Resource,Economy,"Raw ingredients for crafting — ore, herbs, cloth, gems.",https://www.icy-veins.com/wow-forever/professions-overview
n083,BoP,Mechanic,Economy,"Bind on Pickup. Soulbound on loot, cannot be traded.",https://wowpedia.fandom.com/wiki/Bind
n084,BoE,Mechanic,Economy,"Bind on Equip. Tradeable until equipped, then binds.",https://wowpedia.fandom.com/wiki/Bind
n085,Soulbound,Mechanic,Economy,"Locked to one specific character forever.",https://wiki.guildwars2.com/wiki/Soulbound
n086,Account-Bound,Mechanic,Economy,"Locked to account, movable between own characters, not tradeable to others.",https://www.digidang.com/en/blog/apa-itu-account-bound-vs-character-bound-dalam-game
n087,Battleground,Content,PvP,"Instanced team PvP with objectives — capture flag, hold bases.",https://xarmo.com/wow/guides/pvp-guide/
n088,Arena,Content,PvP,"Small ranked team fights (2v2, 3v3) in tiny instanced arena.",https://xarmo.com/wow/guides/pvp-guide/
n089,PvP Rating,Metric,PvP,"Number that goes up on win, down on loss in rated modes.",https://www.overpowered.gg/en/glossary/pvp-rating
n090,MMR,Metric,PvP,"Matchmaking Rating. Hidden rating used to find fair opponents.",https://www.overpowered.gg/en/glossary/pvp-rating
n091,Honor,Currency,PvP,"Currency earned from PvP kills and battlegrounds, spent on PvP gear.",https://eq2.fanbyte.com/wiki/PvP_%28WoW%29
n092,Flagging,Mechanic,PvP,"Marking yourself as attackable by enemy players.",https://eq2.fanbyte.com/wiki/PvP_%28WoW%29
n093,Ganking,Mechanic,PvP,"Ambushing a player busy questing, low health, or alone.",https://eq2.fanbyte.com/wiki/PvP_%28WoW%29
n094,Battle Pass,System,Business,"Seasonal reward track (usually ~$10) with 50-100 tiers unlocked by playing.",https://www.wedlockcross.com/what-is-a-battle-pass-and-is-it-worth-it/
n095,Season,Content,Business,"Limited-time period (2-4 months) with theme, new content, battle pass, balance changes.",https://www.pcgamer.[STRIPPED 205 bytes]
n096,Cosmetic,Item,Business,"Visual-only items: skins, mounts, emotes. No power advantage.",https://en.wikipedia.org/wiki/Microtransactions
n097,Microtransaction,System,Business,"Small optional purchase inside game — cosmetics, convenience, currency.",https://en.wikipedia.org/wiki/Microtransactions
n098,Free-to-Play,System,Business,"Game free to download. Revenue from optional in-game purchases.",https://en.wikipedia.org/wiki/Microtransactions
n099,Subscription,System,Business,"Pay monthly for access. Classic MMO model.",https://en.wikipedia.org/wiki/Microtransactions
n100,Pay-to-Win,System,Business,"Real-money purchases give direct power advantage free players cannot match.",https://en.wikipedia.org/wiki/Microtransactions
n101,Gacha,System,Business,"Pay currency -> get random reward from rarity tiers.",https://gamedev-canon.alekseiprikhodko.com/m06-gacha-battlepass.html
n102,Loot Box,System,Business,"Paid box with random item inside.",https://gamedev-canon.alekseiprikhodko.com/m06-gacha-battlepass.html
n103,Whale,Actor,Business,"Tiny % of players who spend huge amounts — often $1000+.",https://gamedev-canon.alekseiprikhodko.com/m06-gacha-battlepass.html
n104,DAU,Metric,Business,"Daily Active Users. Unique players played today.",https://tweakpanel.com/guides/game-kpis
n105,MAU,Metric,Business,"Monthly Active Users. Unique players played this month.",https://tweakpanel.com/guides/game-kpis
n106,Retention,Metric,Business,"% of players who return after N days. D1, D7, D30 checkpoints.",https://manalens.dev/glossary
n107,Churn,Metric,Business,"% of players who stop playing in a period. Opposite of retention.",https://manalens.dev/glossary
n108,ARPU,Metric,Business,"Average Revenue Per User. Total revenue / all active players.",https://manalens.dev/glossary
n109,ARPPU,Metric,Business,"Average Revenue Per Paying User. Total revenue / only players who paid.",https://manalens.dev/glossary
n110,Conversion Rate,Metric,Business,"% of players who complete desired action — tutorial, first purchase.",https://manalens.dev/glossary
n111,LTV,Metric,Business,"Lifetime Value. Revenue average player generates over entire time playing.",https://tweakpanel.com/guides/game-kpis
n112,Funnel,System,Business,"Step-by-step journey: Install -> Tutorial -> Level 10 -> First Purchase -> Whale.",https://docs.gameanalytics.com/products-and-features/analytics-iq/funnels/
n113,Microservices,Infrastructure,Technical,"Backend split into many small independent services — auth, inventory, guilds, chat.",https://sourcegame.[STRIPPED 103 bytes]
n114,Database Sharding,Infrastructure,Technical,"Splitting database across machines by key (e.g. player ID). Scales writes/storage.",https://dev.[STRIPPED 71 bytes]
n115,Replication,Infrastructure,Technical,"Full copies of database on multiple machines. Writes to primary, reads spread.",https://dev.[STRIPPED 71 bytes]
n116,Cache,Infrastructure,Technical,"Fast temporary storage in RAM (e.g. Redis) for hot data.",https://dev.[STRIPPED 71 bytes]
n117,Message Queue,Infrastructure,Technical,"Buffer between services. Producer drops message, consumer processes when ready.",https://jiocoder.com/articles/message-queues-kafka-vs-rabbitmq
n118,Kafka,Infrastructure,Technical,"Durable replayable event log for high-volume streams.",https://jiocoder.com/articles/message-queues-kafka-vs-rabbitmq
n119,RabbitMQ,Infrastructure,Technical,"Broker that routes jobs to workers and deletes them once done.",https://jiocoder.com/articles/message-queues-kafka-vs-rabbitmq
n120,Rollback Netcode,Infrastructure,Technical,"Predict remote players, simulate forward, rewind/replay if real inputs differ.",https://edgegap.com/glossary/rollback-netcode
n121,Lag Compensation,Infrastructure,Technical,"Server rewinds to where target was when shooter fired for hit check.",https://edgegap.com/glossary/rollback-netcode
n122,Desync,Event,Technical,"Client view diverges from server truth.",https://edgegap.com/glossary/rollback-netcode
n123,Rubber-Banding,Event,Technical,"Visible desync: character snaps backward/forward as server corrects position.",https://edgegap.com/glossary/rollback-netcode
n124,Patch,Event,Technical,"Planned update adding content, fixing bugs, rebalancing classes.",https://www.fjfishery.com/artikel/public-test-servers-explained-ptr-pbe-and-how-balance-changes-get.html
n125,Hotfix,Event,Technical,"Small urgent server-side fix without downtime or download.",https://www.fjfishery.com/artikel/public-test-servers-explained-ptr-pbe-and-how-balance-changes-get.html
n126,PTR,System,Technical,"Public Test Realm. Test server for upcoming patches before live.",https://wowpedia.fandom.com/wiki/Public_Test_Realm
n127,CI/CD,System,Technical,"Continuous Integration / Delivery. Automation builds/tests/deploys every change.",https://infrazen.io/glossary
n128,DevOps,System,Technical,"Culture + tooling merging development and operations.",https://infrazen.io/glossary
n129,SRE,System,Technical,"Site Reliability Engineering. Reliability targets, SLOs, error budgets.",https://infrazen.io/glossary
n130,GM,Actor,Moderation,"Game Master. Staff who handle tickets, investigate reports, enforce rules.",https://wiki.albiononline.com/wiki/Moderation_Rules
n131,Report,Mechanic,Moderation,"Flagging player/message to moderators for review.",https://support.pokemmo.com/knowledgebase/article/penalty-policy
n132,Ticket,System,Moderation,"Support request: stuck character, lost item, hacked account, harassment.",https://support.pokemmo.com/knowledgebase/article/penalty-policy
n133,Mute,Event,Moderation,"Can play, cannot talk in chat for set time.",https://support.pokemmo.com/knowledgebase/article/penalty-policy
n134,Suspension,Event,Moderation,"Cannot log in at all for set period.",https://wiki.albiononline.com/wiki/Moderation_Rules
n135,Permaban,Event,Moderation,"Permanent account closure.",https://wiki.albiononline.com/wiki/Moderation_Rules
n136,Appeal,Mechanic,Moderation,"Asking for penalty to be reviewed by someone other than issuer.",https://support.pokemmo.com/knowledgebase/article/penalty-policy
n137,Toxicity,Metric,Social,"Behavior that poisons group: flaming, griefing, trolling, rage-quitting.",https://deathdose.com/blogs/news/gaming-slang-glossary-uk
n138,Anti-Cheat,System,Technical,"Client scanners + server behavior detection to catch bots, hacks.",https://irdeto.com/blog/bot-driven-cheating-impact-mmo-economies
n139,HUD,System,UI,"Heads-Up Display. Health bars, minimap, hotbars, quest tracker, buff icons.",https://eu.finalfantasyxiv.com/uiguide/know/know-hud/hud-name.html
n140,Minimap,System,UI,"Small map showing position, nearby NPCs, quest markers.",https://eu.finalfantasyxiv.com/uiguide/know/know-hud/hud-name.html
n141,Hotbar,System,UI,"Row of slots for abilities, items, macros triggered by key press.",https://eu.finalfantasyxiv.com/uiguide/know/know-hud/hud-name.html
n142,Macro,System,UI,"Small script combining multiple actions into one button.",https://eu.finalfantasyxiv.com/uiguide/know/know-hud/hud-name.html
n143,QoL,System,UI,"Quality of Life. Small changes making game easier without changing core gameplay.",https://www.gamedeveloper.com/design/pursuing-playability-part-1----quality-of-life
n144,Crossplay,System,Platform,"Players on different platforms can play together in same match/world.",https://www.lynxbytegames.com/glossary/crossplay-for-a-cross-platform-release
n145,Cross-Progression,System,Platform,"Progress, unlocks, purchases follow you between platforms via shared account.",https://www.lynxbytegames.com/glossary/crossplay-for-a-cross-platform-release
n146,Mount,Item,Collections,"Rideable creature/vehicle that makes you move faster and looks cool.",https://mythic-store.com/blog/how-to-prepare-for-wow-housing
n147,Transmog,System,Collections,"Change appearance of gear to look like different item collected, keep stats.",https://mythic-store.com/blog/how-to-prepare-for-wow-housing
n148,Achievement,System,Collections,"Permanent account-wide badge for doing something specific.",https://mythic-store.com/blog/how-to-prepare-for-wow-housing
```

### 2. `edges.csv`

```csv
from_id,to_id,relation,strength,evidence_url,notes
n002,n008,GENERATES,5,https://coingate.[STRIPPED 86 bytes],Tank abilities generate high threat
n002,n009,GENERATES,5,https://coingate.[STRIPPED 86 bytes],Tank is designed to top threat
n004,n009,GENERATES,4,https://referently.com/gaming-glossary-terms-every-player-should-know/,DPS damage raises threat, can pull aggro
n003,n009,GENERATES,4,https://coingate.[STRIPPED 86 bytes],Healing raises threat
n009,n008,DETERMINES,5,https://www.new2gaming.[STRIPPED 68 bytes],Highest threat gets aggro
n010,n008,FORCES,5,https://www.new2gaming.[STRIPPED 68 bytes],Taunt forces aggro and tops threat
n010,n002,REQUIRES,5,https://coingate.[STRIPPED 86 bytes],Taunt is core tank tool
n008,n062,CAUSES,5,https://draftborn.com/blog/what-is-a-raid/,Boss attacks whoever holds aggro
n008,n003,THREATENS,4,https://coingate.[STRIPPED 86 bytes],If tank loses aggro healer is vulnerable
n003,n002,SUSTAINS,5,https://coingate.[STRIPPED 86 bytes],Healer keeps tank alive
n003,n004,SUSTAINS,4,https://coingate.[STRIPPED 86 bytes],Healer keeps DPS alive through AoE
n004,n062,DAMAGES,5,https://referently.com/gaming-glossary-terms-every-player-should-know/,DPS kills boss
n005,n004,BUFFS,4,https://coingate.[STRIPPED 86 bytes],Support buffs DPS output
n006,n002,BACKS_UP,5,https://coingate.[STRIPPED 86 bytes],Off-tank picks up adds or second boss
n007,n004,MAXIMIZES,5,https://coingate.[STRIPPED 86 bytes],Glass cannon trades survival for damage
n007,n002,REQUIRES,5,https://coingate.[STRIPPED 86 bytes],Glass cannon needs tank protection
n012,n061,PREVENTS,5,https://www.overpowered.gg/en/glossary/crowd-control,Stun prevents mob action
n013,n061,PREVENTS,4,https://www.overpowered.gg/en/glossary/crowd-control,Root prevents movement
n014,n061,SLOWS,4,https://www.overpowered.gg/en/glossary/crowd-control,Snare slows movement
n015,n060,PREVENTS,4,https://www.overpowered.gg/en/glossary/crowd-control,Silence prevents spellcasting
n016,n061,DAMAGES,4,https://referently.com/gaming-glossary-terms-every-player-should-know/,DoT ticks damage
n017,n002,HEALS,5,https://referently.com/gaming-glossary-terms-every-player-should-know/,HoT heals over time
n018,n004,BUFFS,4,https://referently.com/gaming-glossary-terms-every-player-should-know/,Buff increases DPS
n019,n062,DEBUFFS,4,https://referently.com/gaming-glossary-terms-every-player-should-know/,Debuff weakens boss
n020,n024,CONSTRAINS,5,https://referently.com/gaming-glossary-terms-every-player-should-know/,Cooldowns shape rotation
n021,n024,CONSTRAINS,4,https://referently.com/gaming-glossary-terms-every-player-should-know/,GCD paces rotation
n022,n018,TRIGGERS,3,https://referently.com/gaming-glossary-terms-every-player-should-know/,Proc can trigger buff
n023,n061,DAMAGES,4,https://referently.com/gaming-glossary-terms-every-player-should-know/,AoE hits multiple mobs
n024,n025,INCLUDES,4,https://wowforeverplaybook.com/wow-forever-builds,Rotation includes burst windows
n025,n020,CONSUMES,5,https://wowforeverplaybook.com/wow-forever-builds,Burst consumes cooldowns
n026,n004,MEASURES,4,https://wowforeverplaybook.com/wow-forever-builds,Sustain is long-term DPS
n027,n028,CONTAINS,5,https://eathealthy365.com/a-breakdown-of-the-classic-wow-talent-trees/,Class contains specs
n028,n029,USES,5,https://eathealthy365.com/a-breakdown-of-the-classic-wow-talent-trees/,Spec uses talent tree
n029,n030,DEFINES,5,https://wowforeverplaybook.com/wow-forever-builds,Talents define build
n030,n024,DEFINES,5,https://wowforeverplaybook.com/wow-forever-builds,Build defines rotation
n031,n032,SCALES_WITH,5,https://www.archagestudios.com/guides/xp-curves/,XP needed scales with curve
n032,n043,CONSTRAINS,4,https://www.archagestudios.com/guides/xp-curves/,Steep curve slows main leveling and alt leveling
n033,n035,MEASURES,5,https://thebigmmorpglist.com/mmo-glossary/,Item level measures gear power
n034,n035,IS_A,5,https://thebigmmorpglist.com/mmo-glossary/,BiS is best gear for slot
n034,n045,DETERMINED_BY,5,https://thebigmmorpglist.com/mmo-glossary/,Meta determines BiS
n045,n034,SHIFTS,5,https://www.archagestudios.com/glossary/,Meta shift changes BiS list
n046,n045,SHIFTS,5,https://www.archagestudios.com/glossary/,Nerf shifts meta
n047,n045,SHIFTS,5,https://www.archagestudios.com/glossary/,Buff shifts meta
n046,n027,WEAKENS,5,https://www.archagestudios.com/glossary/,Nerf weakens class/spec
n047,n027,STRENGTHENS,5,https://www.archagestudios.com/glossary/,Buff strengthens class/spec
n037,n039,DETERMINES,5,https://www.digicalcs.com/en/blog/loot-drop-probability-guide,RNG determines drop
n038,n039,CONTAINS,5,https://www.digicalcs.com/en/blog/loot-drop-probability-guide,Loot table contains drop rates
n038,n035,PRODUCES,4,https://www.digicalcs.com/en/blog/loot-drop-probability-guide,Loot table produces gear
n040,n062,PREVENTS,5,https://www.wowforever.games/2180.html,Lockout prevents infinite boss farming
n040,n049,PREVENTS,4,https://www.wowforever.games/2180.html,Lockout prevents infinite farming
n041,n064,UNLOCKS,5,https://www.wowforever.games/2103.html,Attunement unlocks raid
n041,n063,UNLOCKS,4,https://www.wowforever.games/2103.html,Attunement unlocks dungeon
n048,n031,PRODUCES,4,https://www.archagestudios.com/glossary/,Grind produces XP
n048,n107,CAUSES,4,https://www.archagestudios.com/glossary/,Excessive grind causes burnout -> churn
n049,n035,PRODUCES,4,http://benisworld.com/blog/mmorpg-terms-explained/,Farming produces gear/mats
n049,n070,PRODUCES,3,http://benisworld.com/blog/mmorpg-terms-explained/,Farming produces gold
n044,n040,USES,4,https://www.wowforever.games/2180.html,Alts use separate lockouts
n051,n063,UNLOCKS,5,https://ffxiv.consolegameswiki.com/mediawiki/index.php?title=Quest&oldid=669956&mobileaction=toggle_view_mobile,MSQ unlocks dungeons
n051,n064,UNLOCKS,4,https://ffxiv.consolegameswiki.com/mediawiki/index.php?title=Quest&oldid=669956&mobileaction=toggle_view_mobile,MSQ unlocks raids
n050,n031,PRODUCES,5,https://en.m.wikipedia.org/wiki/Quest_(video_gaming),Quests produce XP
n050,n070,PRODUCES,4,https://en.m.wikipedia.org/wiki/Quest_(video_gaming),Quests produce gold
n050,n058,PRODUCES,4,https://origin.ludo.guide/guide/everquest-ii/characters-builds/faction-reputation,Quests produce reputation
n053,n058,PRODUCES,4,https://ffxiv.consolegameswiki.com/mediawiki/index.php?title=Quest&oldid=669956&mobileaction=toggle_view_mobile,Dailies produce reputation/currency
n054,n058,PRODUCES,4,https://ffxiv.consolegameswiki.com/mediawiki/index.php?title=Quest&oldid=669956&mobileaction=toggle_view_mobile,Weeklies produce reputation/currency
n055,n082,REQUIRES,4,https://en.m.wikipedia.org/wiki/Quest_(video_gaming),Fetch quest requires collecting mats
n056,n060,REQUIRES,4,https://en.m.wikipedia.org/wiki/Quest_(video_gaming),Escort quest requires protecting NPC
n057,n058,TRACKED_BY,5,https://Wowwiki.com/wiki/Faction,Faction standing tracked by reputation
n058,n057,UNLOCKS,4,https://origin.ludo.guide/guide/everquest-ii/characters-builds/faction-reputation,High rep unlocks faction vendors/gear
n060,n050,GIVES,5,https://en.wikipedia.org/wiki/Mob_(computer_gaming),NPCs give quests
n061,n035,DROPS,4,https://en.wikipedia.org/wiki/Mob_(computer_gaming),Mobs drop loot
n062,n035,DROPS,5,https://draftborn.com/blog/what-is-a-raid/,Boss drops best loot
n062,n063,ENDS,5,https://draftborn.com/blog/what-is-a-raid/,Boss ends dungeon
n062,n064,ENDS,5,https://draftborn.com/blog/what-is-a-raid/,Boss ends raid
n063,n065,REQUIRES,5,https://draftborn.com/blog/what-is-a-raid/,Dungeon requires party
n064,n066,REQUIRES,5,https://draftborn.com/blog/what-is-a-raid/,Raid requires guild or organized group
n065,n066,FEEDS_INTO,3,https://plarium.[STRIPPED 73 bytes],Party play feeds into guild recruitment
n066,n106,INCREASES,4,https://plarium.[STRIPPED 73 bytes],Guild social bonds increase retention
n067,n068,INCREASES,3,https://abbreviationlist.com/gaming-slang-abbreviations/,PUGs increase wipe risk
n068,n062,RESETS,5,https://draftborn.com/blog/what-is-a-raid/,Wipe resets boss
n068,n107,CAUSES,3,https://draftborn.com/blog/what-is-a-raid/,Repeated wipes cause churn in prog groups
n069,n068,MITIGATES,4,https://draftborn.com/blog/what-is-a-raid/,Rez mitigates wipe cost
n071,n070,PRODUCES,5,https://zarhold.com/en/blog/aukcion-v-mmorpg,AH produces gold for sellers
n071,n082,TRADES,5,https://zarhold.com/en/blog/aukcion-v-mmorpg,AH trades mats
n072,n074,FEEDS_INTO,4,https://zarhold.com/en/blog/aukcion-v-mmorpg,Listing fee feeds gold sink
n073,n074,FEEDS_INTO,5,https://zarhold.com/en/blog/aukcion-v-mmorpg,Sale fee feeds gold sink
n074,n076,PREVENTS,5,https://zarhold.com/en/blog/aukcion-v-mmorpg,Gold sink prevents inflation
n075,n076,CAUSES,5,https://zarhold.com/en/blog/aukcion-v-mmorpg,Gold faucet causes inflation if unchecked
n075,n070,PRODUCES,5,https://zarhold.com/en/blog/aukcion-v-mmorpg,Faucet produces new gold
n076,n107,CAUSES,4,https://irdeto.com/blog/bot-driven-cheating-impact-mmo-economies,Inflation causes churn
n076,n071,INCREASES,4,https://zarhold.com/en/blog/aukcion-v-mmorpg,Inflation increases AH prices
n077,n070,PRODUCES,5,https://irdeto.com/blog/bot-driven-cheating-impact-mmo-economies,Botting produces farmed gold 24/7
n077,n076,CAUSES,5,https://irdeto.com/blog/bot-driven-cheating-impact-mmo-economies,Botting causes inflation
n078,n077,INCENTIVIZES,5,https://irdeto.com/blog/bot-driven-cheating-impact-mmo-economies,RMT incentivizes botting
n078,n138,TRIGGERS,4,https://irdeto.com/blog/bot-driven-cheating-impact-mmo-economies,RMT triggers anti-cheat
n138,n077,MITIGATES,4,https://irdeto.com/blog/bot-driven-cheating-impact-mmo-economies,Anti-cheat mitigates botting
n079,n082,CONSUMES,5,https://www.icy-veins.com/wow-forever/professions-overview,Crafting consumes mats
n080,n082,PRODUCES,5,https://www.icy-veins.com/wow-forever/professions-overview,Gathering produces mats
n081,n035,PRODUCES,5,https://www.icy-veins.com/wow-forever/professions-overview,Crafting produces gear
n081,n036,PRODUCES,5,https://www.icy-veins.com/wow-forever/professions-overview,Crafting produces consumables
n083,n071,PREVENTS,5,https://wowpedia.fandom.com/wiki/Bind,BoP prevents AH trading
n084,n071,ALLOWS,5,https://wowpedia.fandom.com/wiki/Bind,BoE allows AH trading until equipped
n085,n044,PREVENTS,4,https://wiki.guildwars2.com/wiki/Soulbound,Soulbound prevents alt transfer
n086,n044,ALLOWS,4,https://www.digidang.com/en/blog/apa-itu-account-bound-vs-character-bound-dalam-game,Account-bound allows alt transfer
n034,n071,DRIVES,5,https://thebigmmorpglist.com/mmo-glossary/,BiS drives AH demand
n034,n077,INCENTIVIZES,3,https://thebigmmorpglist.com/mmo-glossary/,BiS demand incentivizes farming/botting
n087,n091,PRODUCES,4,https://xarmo.com/wow/guides/pvp-guide/,Battleground produces Honor
n088,n089,PRODUCES,4,https://www.overpowered.gg/en/glossary/pvp-rating,Arena produces PvP rating
n089,n090,MEASURES,4,https://www.overpowered.gg/en/glossary/pvp-rating,Rating correlates with MMR
n092,n093,ENABLES,4,https://eq2.fanbyte.com/wiki/PvP_%28WoW%29,Flagging enables ganking
n093,n137,CAUSES,3,https://eq2.fanbyte.com/wiki/PvP_%28WoW%29,Ganking causes toxicity
n094,n095,BELONGS_TO,5,https://www.wedlockcross.com/what-is-a-battle-pass-and-is-it-worth-it/,Battle Pass belongs to Season
n094,n096,PRODUCES,4,https://www.wedlockcross.com/what-is-a-battle-pass-and-is-it-worth-it/,Battle Pass produces cosmetics
n094,n110,INCREASES,4,https://www.wedlockcross.com/what-is-a-battle-pass-and-is-it-worth-it/,Battle Pass increases conversion
n095,n106,INCREASES,4,https://www.pcgamer.[STRIPPED 205 bytes],Season increases retention
n095,n045,RESETS,4,https://www.pcgamer.[STRIPPED 205 bytes],Season resets meta
n096,n100,PREVENTS,4,https://en.wikipedia.org/wiki/Microtransactions,Cosmetic-only prevents P2W perception
n097,n103,INCENTIVIZES,4,https://en.wikipedia.org/wiki/Microtransactions,Microtransactions incentivize whale spending
n101,n103,INCENTIVIZES,4,https://gamedev-canon.alekseiprikhodko.com/m06-gacha-battlepass.html,Gacha incentivizes whale spending
n102,n103,INCENTIVIZES,4,https://gamedev-canon.alekseiprikhodko.com/m06-gacha-battlepass.html,Loot box incentivizes whale spending
n100,n107,CAUSES,5,https://en.wikipedia.org/wiki/Microtransactions,P2W causes churn among free players
n100,n137,CAUSES,4,https://en.wikipedia.org/wiki/Microtransactions,P2W causes toxicity
n103,n109,INCREASES,5,https://gamedev-canon.alekseiprikhodko.com/m06-gacha-battlepass.html,Whales increase ARPPU
n103,n111,INCREASES,5,https://gamedev-canon.alekseiprikhodko.com/m06-gacha-battlepass.html,Whales increase LTV
n104,n105,FEEDS_INTO,4,https://tweakpanel.com/guides/game-kpis,DAU feeds MAU
n104,n108,FEEDS_INTO,4,https://manalens.dev/glossary,DAU feeds ARPU calculation
n106,n107,PREVENTS,5,https://manalens.dev/glossary,Retention prevents churn
n107,n104,DECREASES,5,https://manalens.dev/glossary,Churn decreases DAU
n108,n111,FEEDS_INTO,4,https://manalens.dev/glossary,ARPU feeds LTV
n110,n108,INCREASES,4,https://manalens.dev/glossary,Conversion increases ARPU
n112,n110,MEASURES,4,https://docs.gameanalytics.com/products-and-features/analytics-iq/funnels/,Funnel measures conversion drop-off
n112,n103,ENDS_WITH,3,https://docs.gameanalytics.com/products-and-features/analytics-iq/funnels/,Funnel ends with whale
n113,n114,USES,4,https://sourcegame.[STRIPPED 103 bytes],Microservices use sharding for scale
n113,n116,USES,4,https://dev.[STRIPPED 71 bytes],Microservices use cache
n113,n117,USES,4,https://jiocoder.com/articles/message-queues-kafka-vs-rabbitmq,Microservices use message queue
n114,n115,CONFLICTS_WITH,3,https://dev.[STRIPPED 71 bytes],Sharding complicates replication / cross-shard queries
n115,n116,COMBINED_WITH,3,https://dev.[STRIPPED 71 bytes],Replication combined with cache for reads
n116,n122,CAUSES,3,https://dev.[STRIPPED 71 bytes],Stale cache causes desync
n117,n118,USES,4,https://jiocoder.com/articles/message-queues-kafka-vs-rabbitmq,Message queue can use Kafka
n117,n119,USES,4,https://jiocoder.com/articles/message-queues-kafka-vs-rabbitmq,Message queue can use RabbitMQ
n117,n071,ENABLES,4,https://jiocoder.com/articles/message-queues-kafka-vs-rabbitmq,Queue enables async AH transactions
n120,n122,MITIGATES,4,https://edgegap.com/glossary/rollback-netcode,Rollback mitigates perceived lag but can cause desync snaps
n121,n122,MITIGATES,4,https://edgegap.com/glossary/rollback-netcode,Lag compensation mitigates hit-reg desync
n122,n123,CAUSES,5,https://edgegap.com/glossary/rollback-netcode,Desync causes rubber-banding
n124,n046,CONTAINS,4,https://www.fjfishery.com/artikel/public-test-servers-explained-ptr-pbe-and-how-balance-changes-get.html,Patch contains nerfs
n124,n047,CONTAINS,4,https://www.fjfishery.com/artikel/public-test-servers-explained-ptr-pbe-and-how-balance-changes-get.html,Patch contains buffs
n125,n046,CONTAINS,3,https://www.fjfishery.com/artikel/public-test-servers-explained-ptr-pbe-and-how-balance-changes-get.html,Hotfix contains emergency nerf
n126,n124,TESTS,5,https://wowpedia.fandom.com/wiki/Public_Test_Realm,PTR tests patch
n127,n124,ENABLES,5,https://infrazen.io/glossary,CI/CD enables fast patch delivery
n128,n127,OWNS,4,https://infrazen.io/glossary,DevOps owns CI/CD
n129,n127,MEASURES,4,https://infrazen.io/glossary,SRE measures reliability via SLOs
n130,n131,REVIEWS,5,https://wiki.albiononline.com/wiki/Moderation_Rules,GM reviews reports
n131,n133,TRIGGERS,4,https://support.pokemmo.com/knowledgebase/article/penalty-policy,Report can trigger mute
n131,n134,TRIGGERS,3,https://support.pokemmo.com/knowledgebase/article/penalty-policy,Report can trigger suspension
n132,n130,ASSIGNED_TO,5,https://support.pokemmo.com/knowledgebase/article/penalty-policy,Ticket assigned to GM
n133,n107,PREVENTS,3,https://support.pokemmo.com/knowledgebase/article/penalty-policy,Mute prevents toxicity escalation
n134,n107,CAUSES,3,https://wiki.albiononline.com/wiki/Moderation_Rules,Suspension can cause churn if perceived unfair
n135,n107,CAUSES,4,https://wiki.albiononline.com/wiki/Moderation_Rules,Permaban causes churn for that player
n136,n134,REVIEWS,4,https://support.pokemmo.com/knowledgebase/article/penalty-policy,Appeal reviews suspension
n137,n107,CAUSES,5,https://deathdose.com/blogs/news/gaming-slang-glossary-uk,Toxicity causes churn
n137,n106,DECREASES,4,https://deathdose.com/blogs/news/gaming-slang-glossary-uk,Toxicity decreases retention
n139,n140,CONTAINS,4,https://eu.finalfantasyxiv.com/uiguide/know/know-hud/hud-name.html,HUD contains minimap
n139,n141,CONTAINS,4,https://eu.finalfantasyxiv.com/uiguide/know/know-hud/hud-name.html,HUD contains hotbar
n141,n142,CONTAINS,3,https://eu.finalfantasyxiv.com/uiguide/know/know-hud/hud-name.html,Hotbar contains macros
n143,n106,INCREASES,4,https://www.gamedeveloper.com/design/pursuing-playability-part-1----quality-of-life,QoL increases retention
n144,n106,INCREASES,3,https://www.lynxbytegames.com/glossary/crossplay-for-a-cross-platform-release,Crossplay increases DAU pool
n145,n106,INCREASES,4,https://www.lynxbytegames.com/glossary/crossplay-for-a-cross-platform-release,Cross-progression increases retention
n146,n148,REWARDS,3,https://mythic-store.com/blog/how-to-prepare-for-wow-housing,Achievement rewards mount
n147,n096,IS_A,5,https://mythic-store.com/blog/how-to-prepare-for-wow-housing,Transmog is cosmetic system
n148,n147,UNLOCKS,3,https://mythic-store.com/blog/how-to-prepare-for-wow-housing,Achievement unlocks transmog
n002,n006,COUNTERS,3,https://coingate.[STRIPPED 86 bytes],Main tank vs off-tank swap counters debuff
n018,n019,COUNTERS,3,https://referently.com/gaming-glossary-terms-every-player-should-know/,Buff counters debuff
n011,n062,COUNTERS,4,https://www.overpowered.gg/en/glossary/crowd-control,CC counters boss adds
```

### 3. `events.csv`

```csv
date,game,event_type,description,affected_nodes
2026-01-15,Generic MMO,Patch,"Patch 1.1: Nerf to top DPS spec, Buff to underplayed Healer spec, QoL: auto-sort inventory",n046;n047;n045;n143;n106
2026-02-01,Generic MMO,Season Start,"Season 2 begins: New Battle Pass, Meta reset, New Raid unlocks",n095;n094;n045;n064;n106
2026-02-10,Generic MMO,Hotfix,"Emergency Hotfix: Fix AH dupe exploit, Rollback 2 hours of trades",n125;n071;n122;n107
2026-02-20,Generic MMO,Ban Wave,"Anti-Cheat Ban Wave: 2100 gold-buying accounts, 1600 botting accounts banned",n138;n077;n078;n135;n076
2026-03-05,Generic MMO,Patch,"Patch 1.2: New Dungeon, New Attunement chain, Increased Listing Fee to fight inflation",n124;n063;n041;n072;n076
2026-03-18,Generic MMO,Incident,"Server Desync incident during peak raid time: Rubber-banding, Cache stale after deploy",n122;n123;n116;n127;n107
2026-04-01,Generic MMO,Season Start,"Season 3: Cross-Progression enabled, Crossplay between PC and Console",n095;n145;n144;n104
2026-04-12,Generic MMO,Patch,"Patch 1.3: Meta shift — Burst specs nerfed, Sustain specs buffed for long boss fights",n046;n047;n025;n026;n045
2026-05-02,Generic MMO,Economy Event,"Botting surge after BiS price spike on AH, Inflation +22% in 2 weeks",n077;n034;n071;n076;n107
2026-05-20,Generic MMO,Moderation Event,"Toxicity spike in Trade Chat after P2W mount announcement, Mute/Suspension wave",n137;n133;n134;n100;n107
2026-06-01,Generic MMO,PTR,"PTR opens for Patch 1.4: New Class Spec, Talent Tree rework tested",n126;n124;n028;n029
2026-06-15,Generic MMO,Patch,"Patch 1.4: Talent Tree rework live, Old BiS list invalidated, New BiS farm begins",n124;n029;n034;n049;n071
2026-07-10,Generic MMO,Funnel Drop,"Analytics: D7 Retention down 8% after Tutorial rework, Conversion Rate down",n106;n110;n112;n104
2026-08-01,Generic MMO,Season Start,"Season 4: New Battle Pass cosmetics only, No power items, Retention rebounds",n095;n094;n096;n106;n110
2026-09-05,Generic MMO,Incident,"Message Queue outage: AH purchases delayed 45 min, Kafka consumer lag",n117;n118;n071;n122
2026-10-01,Generic MMO,Patch,"Patch 1.5: Lockout changed from weekly to loot-based, Alt farming increases",n124;n040;n044;n049
2026-11-12,Generic MMO,Moderation Event,"Appeal overturn: False ban reversed in 7-day window, GM process updated",n136;n134;n130;n132
2026-12-01,Generic MMO,Season Start,"Season 5: Guild housing + Transmog collection event, Achievement chase",n095;n066;n147;n148;n106
2026-12-15,Generic MMO,Hotfix,"Hotfix: Lag Compensation tuning for PvP, Ganking complaints down",n125;n121;n093;n137
2026-12-19,Generic MMO,Analytics Review,"Year review: DAU/MAU 28%, Whales = 2% of players but 54% of revenue, Churn driven by Inflation + Toxicity",n104;n105;n103;n109;n076;n137;n107
```

### How to use it

**In Python / pandas:**

```python
import pandas as pd
nodes = pd.read_csv('nodes.csv')
edges = pd.read_csv('edges.csv')
# 2-hop query: everything connected to Botting
botting = nodes[nodes['name']=='Botting']['id'].iloc[0]
one_hop = edges[(edges['from_id']==botting) | (edges['to_id']==botting)]
print(one_hop)
```

**In a graph DB (Neo4j / NetworkX):**
- `nodes.csv` = nodes
- `edges.csv` = relationships, with `strength` as weight
- `events.csv` = time dimension — filter edges by date to see the graph *at that patch*

**Next expansions to add:**
1. More `CAUSES` chains for Economy: `Gold Faucet -> Inflation -> AH Price -> Churn`
2. More `COUNTERS` edges for Combat: `Interrupt counters Cast`, `Cleanse counters DoT`, `Dispel counters Buff`
3. Real patch notes as `events.csv` rows for your specific game

Want me to do the next expansion — add the full **Combat Counters** subgraph (Interrupt, Cleanse, Dispel, Immunity, etc.) + the **Economy Feedback Loop** subgraph (Faucet/Sink/Inflation/Botting/RMT) as `edges_v2.csv` you can append?
