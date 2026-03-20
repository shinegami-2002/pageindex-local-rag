#!/usr/bin/env python3
"""Generate a Pokemon Guide PDF for testing PageIndex."""

from fpdf import FPDF
import os

class PokemonPDF(FPDF):
    def header(self):
        self.set_font('Helvetica', 'B', 10)
        self.cell(0, 8, 'The Complete Pokemon Guide', 0, 1, 'C')
        self.ln(2)

    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

    def chapter_title(self, title, level=1):
        sizes = {1: 18, 2: 15, 3: 13, 4: 11}
        self.set_font('Helvetica', 'B', sizes.get(level, 11))
        self.ln(4)
        self.cell(0, 10, title, 0, 1, 'L')
        self.ln(2)

    def body_text(self, text):
        self.set_font('Helvetica', '', 10)
        self.multi_cell(0, 5, text)
        self.ln(2)

    def stat_line(self, label, value):
        self.set_font('Helvetica', 'B', 10)
        self.cell(30, 5, label + ': ', 0, 0)
        self.set_font('Helvetica', '', 10)
        self.cell(0, 5, value, 0, 1)


def add_pokemon(pdf, name, number, ptype, abilities, stats, evolution, moves, description, extra=None):
    pdf.chapter_title(f'{name} (#{number})', 4)
    pdf.stat_line('Type', ptype)
    pdf.stat_line('Abilities', abilities)
    pdf.stat_line('Base Stats', stats)
    pdf.stat_line('Evolution', evolution)
    pdf.stat_line('Notable Moves', moves)
    pdf.body_text(description)
    if extra:
        for label, value in extra:
            pdf.stat_line(label, value)
        pdf.ln(2)


def main():
    pdf = PokemonPDF()
    pdf.set_auto_page_break(auto=True, margin=20)

    # === TABLE OF CONTENTS ===
    pdf.add_page()
    pdf.set_font('Helvetica', 'B', 20)
    pdf.cell(0, 15, 'The Complete Pokemon Guide', 0, 1, 'C')
    pdf.ln(10)
    pdf.set_font('Helvetica', 'B', 14)
    pdf.cell(0, 10, 'Table of Contents', 0, 1, 'L')
    pdf.ln(5)
    pdf.set_font('Helvetica', '', 11)
    toc_items = [
        ('1. Generation 1 - Kanto Region', '2'),
        ('   1.1 Starter Pokemon', '2'),
        ('   1.2 Electric Type Pokemon', '4'),
        ('   1.3 Legendary Pokemon', '6'),
        ('2. Generation 2 - Johto Region', '9'),
        ('   2.1 Starter Pokemon', '9'),
        ('   2.2 Legendary Pokemon', '10'),
        ('3. Generation 3 - Hoenn Region', '12'),
        ('   3.1 Starter Pokemon', '12'),
        ('   3.2 Weather Trio (Legendary)', '13'),
        ('4. Battle Mechanics', '15'),
        ('   4.1 Type Effectiveness Chart', '15'),
        ('   4.2 Status Conditions', '17'),
        ('   4.3 Natures and Stats', '18'),
        ('5. Evolution Methods', '19'),
    ]
    for item, page in toc_items:
        pdf.cell(150, 6, item, 0, 0)
        pdf.cell(0, 6, page, 0, 1, 'R')

    # === GENERATION 1 ===
    pdf.add_page()
    pdf.chapter_title('Generation 1 - Kanto Region', 1)
    pdf.body_text(
        'The Kanto region is where the Pokemon journey began. Introduced in Pokemon Red and Blue (1996), '
        'it features the original 151 Pokemon. The region is based on the real-world Kanto region of Japan. '
        'Trainers begin their journey in Pallet Town, receiving their first Pokemon from Professor Oak.'
    )

    pdf.chapter_title('Starter Pokemon', 2)

    add_pokemon(pdf,
        'Bulbasaur', '001', 'Grass/Poison',
        'Overgrow, Chlorophyll (Hidden)',
        'HP 45, Attack 49, Defense 49, Sp.Atk 65, Sp.Def 65, Speed 45 (Total: 318)',
        'Bulbasaur > Ivysaur (Lv16) > Venusaur (Lv32)',
        'Vine Whip, Razor Leaf, Solar Beam, Sludge Bomb',
        'A strange seed was planted on its back at birth. The plant sprouts and grows with this Pokemon. '
        'Bulbasaur can be seen napping in bright sunlight. There is a seed on its back. By soaking up '
        'the sun\'s rays, the seed grows progressively larger.'
    )

    add_pokemon(pdf,
        'Charmander', '004', 'Fire',
        'Blaze, Solar Power (Hidden)',
        'HP 39, Attack 52, Defense 43, Sp.Atk 60, Sp.Def 50, Speed 65 (Total: 309)',
        'Charmander > Charmeleon (Lv16) > Charizard (Lv36)',
        'Flamethrower, Fire Blast, Dragon Claw, Air Slash',
        'The flame that burns at the tip of its tail is an indication of its emotions. The flame wavers '
        'when Charmander is enjoying itself. If the Pokemon becomes enraged, the flame burns fiercely. '
        'Charizard is one of the most iconic Pokemon, capable of Mega Evolving into two forms: '
        'Mega Charizard X (Fire/Dragon) and Mega Charizard Y (Fire/Flying).'
    )

    add_pokemon(pdf,
        'Squirtle', '007', 'Water',
        'Torrent, Rain Dish (Hidden)',
        'HP 44, Attack 48, Defense 65, Sp.Atk 50, Sp.Def 64, Speed 43 (Total: 314)',
        'Squirtle > Wartortle (Lv16) > Blastoise (Lv36)',
        'Water Gun, Hydro Pump, Ice Beam, Rapid Spin',
        'Squirtle\'s shell is not merely used for protection. The shell\'s rounded shape and the grooves '
        'on its surface help minimize resistance in water, enabling this Pokemon to swim at high speeds. '
        'Blastoise has water cannons that can shoot water with enough force to punch through steel.'
    )

    # Electric Type Pokemon
    pdf.add_page()
    pdf.chapter_title('Electric Type Pokemon', 2)

    add_pokemon(pdf,
        'Pikachu', '025', 'Electric',
        'Static, Lightning Rod (Hidden)',
        'HP 35, Attack 55, Defense 40, Sp.Atk 50, Sp.Def 50, Speed 90 (Total: 320)',
        'Pichu (Friendship) > Pikachu > Raichu (Thunder Stone)',
        'Thunderbolt, Thunder, Volt Tackle, Iron Tail, Quick Attack',
        'Whenever Pikachu comes across something new, it blasts it with a jolt of electricity. If you '
        'come across a blackened berry, it\'s evidence that this Pokemon mistook the intensity of its charge. '
        'This Pokemon has electricity-storing pouches on its cheeks. These appear to become electrically '
        'charged during the night while Pikachu sleeps. It occasionally discharges electricity when it is '
        'dozy after waking up.',
        extra=[
            ('Special Forms', 'Cosplay Pikachu, Pikachu in a Cap, Gigantamax Pikachu, Partner Pikachu'),
            ('Competitive Tier', 'PU (with Light Ball: NU/RU)')
        ]
    )

    add_pokemon(pdf,
        'Voltorb', '100', 'Electric',
        'Soundproof, Static, Aftermath (Hidden)',
        'HP 40, Attack 30, Defense 50, Sp.Atk 55, Sp.Def 55, Speed 100 (Total: 330)',
        'Voltorb > Electrode (Lv30)',
        'Thunderbolt, Explosion, Volt Switch, Mirror Coat',
        'Voltorb was first sighted at a company that manufactures Poke Balls. The link between that '
        'sighting and the company remains a mystery. It is rumored that it was created when a Poke Ball '
        'was exposed to a powerful pulse of energy.'
    )

    add_pokemon(pdf,
        'Electabuzz', '125', 'Electric',
        'Static, Vital Spirit (Hidden)',
        'HP 65, Attack 83, Defense 57, Sp.Atk 95, Sp.Def 85, Speed 105 (Total: 490)',
        'Elekid (Lv30) > Electabuzz > Electivire (Trade with Electirizer)',
        'Thunderbolt, Thunder Punch, Ice Punch, Cross Chop',
        'When a storm approaches, gangs of this Pokemon compete with each other to scale heights that '
        'are likely to be stricken by lightning bolts. Some towns use Electabuzz in place of lightning rods.'
    )

    add_pokemon(pdf,
        'Jolteon', '135', 'Electric',
        'Volt Absorb, Quick Feet (Hidden)',
        'HP 65, Attack 65, Defense 60, Sp.Atk 110, Sp.Def 95, Speed 130 (Total: 525)',
        'Eevee > Jolteon (Thunder Stone)',
        'Thunderbolt, Shadow Ball, Volt Switch, Signal Beam',
        'It accumulates negative ions in the atmosphere to blast out 10,000-volt lightning bolts. '
        'Every hair on its body starts to stand sharply on end if it becomes charged with electricity.'
    )

    # Legendary Pokemon
    pdf.add_page()
    pdf.chapter_title('Legendary Pokemon', 2)

    add_pokemon(pdf,
        'Articuno', '144', 'Ice/Flying',
        'Pressure, Snow Cloak (Hidden)',
        'HP 90, Attack 85, Defense 100, Sp.Atk 95, Sp.Def 125, Speed 85 (Total: 580)',
        'Does not evolve',
        'Ice Beam, Blizzard, Hurricane, Freeze-Dry',
        'A legendary bird Pokemon that is said to appear to doomed people who are lost in icy mountains. '
        'Articuno is a legendary bird Pokemon that can control ice. The flapping of its wings chills the air. '
        'As a result, it is said that when this Pokemon flies, snow will fall.'
    )

    add_pokemon(pdf,
        'Zapdos', '145', 'Electric/Flying',
        'Pressure, Static (Hidden)',
        'HP 90, Attack 90, Defense 85, Sp.Atk 125, Sp.Def 90, Speed 100 (Total: 580)',
        'Does not evolve',
        'Thunderbolt, Thunder, Drill Peck, Heat Wave',
        'A legendary bird Pokemon that is said to appear from clouds while dropping enormous lightning bolts. '
        'This Pokemon gains power if it is stricken by lightning bolts. It is said to live in thunderclouds. '
        'It freely controls lightning bolts.'
    )

    add_pokemon(pdf,
        'Moltres', '146', 'Fire/Flying',
        'Pressure, Flame Body (Hidden)',
        'HP 90, Attack 100, Defense 90, Sp.Atk 125, Sp.Def 85, Speed 90 (Total: 580)',
        'Does not evolve',
        'Fire Blast, Flamethrower, Hurricane, Scorching Sands',
        'Known as the legendary bird of fire. Every flap of its wings creates a dazzling flash of flames. '
        'It is said that its appearance indicates the coming of spring. This legendary bird Pokemon is said '
        'to bring early spring to the wintry lands it visits.'
    )

    add_pokemon(pdf,
        'Mewtwo', '150', 'Psychic',
        'Pressure, Unnerve (Hidden)',
        'HP 106, Attack 110, Defense 90, Sp.Atk 154, Sp.Def 90, Speed 130 (Total: 680)',
        'Does not evolve (Mega Evolutions: Mega Mewtwo X, Mega Mewtwo Y)',
        'Psystrike, Psychic, Shadow Ball, Aura Sphere, Ice Beam',
        'It was created by a scientist after years of horrific gene splicing and DNA engineering experiments. '
        'Mewtwo is a Pokemon that was created by genetic manipulation. However, even though the scientific '
        'power of humans created this Pokemon\'s body, they failed to endow Mewtwo with a compassionate heart. '
        'It is the most powerful Pokemon in Generation 1.',
        extra=[
            ('Mega Mewtwo X', 'Psychic/Fighting, BST 780, Ability: Steadfast'),
            ('Mega Mewtwo Y', 'Psychic, BST 780, Ability: Insomnia')
        ]
    )

    add_pokemon(pdf,
        'Mew', '151', 'Psychic',
        'Synchronize',
        'HP 100, Attack 100, Defense 100, Sp.Atk 100, Sp.Def 100, Speed 100 (Total: 600)',
        'Does not evolve',
        'Can learn every TM, TR, HM, and Move Tutor move in existence',
        'So rare that it is still said to be a mirage by many experts. Only a few people have seen it worldwide. '
        'When viewed through a microscope, this Pokemon\'s short, fine, delicate hair can be seen. Its DNA is '
        'said to contain the genetic codes of all Pokemon, so it can use all kinds of techniques.'
    )

    # === GENERATION 2 ===
    pdf.add_page()
    pdf.chapter_title('Generation 2 - Johto Region', 1)
    pdf.body_text(
        'The Johto region was introduced in Pokemon Gold and Silver (1999). It is located west of Kanto '
        'and features 100 new Pokemon (totaling 251). The region introduced many new mechanics including '
        'breeding, held items, a day/night cycle, and two new types: Dark and Steel.'
    )

    pdf.chapter_title('Starter Pokemon', 2)

    add_pokemon(pdf,
        'Chikorita', '152', 'Grass',
        'Overgrow, Leaf Guard (Hidden)',
        'HP 45, Attack 49, Defense 65, Sp.Atk 49, Sp.Def 65, Speed 45 (Total: 318)',
        'Chikorita > Bayleef (Lv16) > Meganium (Lv32)',
        'Razor Leaf, Body Slam, Aromatherapy, Light Screen',
        'A sweet aroma gently wafts from the leaf on its head. It is docile and loves to soak up the sun\'s rays. '
        'Meganium\'s breath has the power to revive dead grass and plants. It can make them healthy again.'
    )

    add_pokemon(pdf,
        'Cyndaquil', '155', 'Fire',
        'Blaze, Flash Fire (Hidden)',
        'HP 39, Attack 52, Defense 43, Sp.Atk 60, Sp.Def 50, Speed 65 (Total: 309)',
        'Cyndaquil > Quilava (Lv14) > Typhlosion (Lv36)',
        'Flamethrower, Eruption, Focus Blast, Extrasensory',
        'It is timid, and always curls itself up in a ball. If attacked, it flares up its back for protection. '
        'Typhlosion obscures itself behind a shimmering heat haze that it creates using its intense flames.'
    )

    add_pokemon(pdf,
        'Totodile', '158', 'Water',
        'Torrent, Sheer Force (Hidden)',
        'HP 50, Attack 65, Defense 64, Sp.Atk 44, Sp.Def 48, Speed 43 (Total: 314)',
        'Totodile > Croconaw (Lv18) > Feraligatr (Lv30)',
        'Waterfall, Ice Punch, Dragon Dance, Crunch',
        'Despite the smallness of its body, Totodile\'s jaws are very powerful. While the Pokemon may think '
        'it is just playfully nipping, its bite has enough power to cause serious injury.'
    )

    pdf.chapter_title('Legendary Pokemon', 2)

    add_pokemon(pdf,
        'Lugia', '249', 'Psychic/Flying',
        'Pressure, Multiscale (Hidden)',
        'HP 106, Attack 90, Defense 130, Sp.Atk 90, Sp.Def 154, Speed 110 (Total: 680)',
        'Does not evolve',
        'Aeroblast, Psychic, Calm Mind, Roost, Ice Beam',
        'Lugia\'s wings pack devastating power. A light fluttering of its wings can blow apart regular houses. '
        'As a result, this Pokemon chooses to live out of sight deep under the sea. It is the guardian of the seas '
        'and is known as the diving Pokemon.'
    )

    add_pokemon(pdf,
        'Ho-Oh', '250', 'Fire/Flying',
        'Pressure, Regenerator (Hidden)',
        'HP 106, Attack 130, Defense 90, Sp.Atk 110, Sp.Def 154, Speed 90 (Total: 680)',
        'Does not evolve',
        'Sacred Fire, Brave Bird, Earthquake, Recover',
        'Ho-Oh\'s feathers glow in seven colors depending on the angle at which they are struck by light. '
        'These feathers are said to bring happiness to the bearers. It is said to live at the foot of a rainbow.'
    )

    add_pokemon(pdf,
        'Celebi', '251', 'Psychic/Grass',
        'Natural Cure',
        'HP 100, Attack 100, Defense 100, Sp.Atk 100, Sp.Def 100, Speed 100 (Total: 600)',
        'Does not evolve',
        'Leaf Storm, Psychic, Nasty Plot, Recover, U-Turn',
        'This Pokemon came from the future by crossing over time. It is thought that so long as Celebi appears, '
        'a bright and shining future awaits us. It has the ability to travel across time.'
    )

    # === GENERATION 3 ===
    pdf.add_page()
    pdf.chapter_title('Generation 3 - Hoenn Region', 1)
    pdf.body_text(
        'The Hoenn region debuted in Pokemon Ruby and Sapphire (2002). Based on the island of Kyushu in Japan, '
        'it introduced 135 new Pokemon and the concept of Pokemon Abilities and Double Battles. The region is '
        'known for its diverse environments including volcanoes, underwater routes, and tropical forests.'
    )

    pdf.chapter_title('Starter Pokemon', 2)

    add_pokemon(pdf,
        'Treecko', '252', 'Grass',
        'Overgrow, Unburden (Hidden)',
        'HP 40, Attack 45, Defense 35, Sp.Atk 65, Sp.Def 55, Speed 70 (Total: 310)',
        'Treecko > Grovyle (Lv16) > Sceptile (Lv36)',
        'Leaf Blade, Dragon Pulse, Focus Blast, Leech Seed',
        'Treecko has small hooks on the bottom of its feet that enable it to scale vertical walls. '
        'This Pokemon attacks by slamming foes with its thick tail. Sceptile can Mega Evolve into '
        'Mega Sceptile (Grass/Dragon type).'
    )

    add_pokemon(pdf,
        'Torchic', '255', 'Fire',
        'Blaze, Speed Boost (Hidden)',
        'HP 45, Attack 60, Defense 40, Sp.Atk 70, Sp.Def 50, Speed 45 (Total: 310)',
        'Torchic > Combusken (Lv16) > Blaziken (Lv36)',
        'Flare Blitz, High Jump Kick, Swords Dance, Protect',
        'Torchic sticks with its Trainer, following behind with unsteady steps. This Pokemon breathes fire '
        'of over 1,800 degrees Fahrenheit. Blaziken\'s Speed Boost ability makes it one of the most '
        'powerful sweepers in competitive Pokemon, so strong it was banned to Ubers tier.'
    )

    add_pokemon(pdf,
        'Mudkip', '258', 'Water',
        'Torrent, Damp (Hidden)',
        'HP 50, Attack 70, Defense 50, Sp.Atk 50, Sp.Def 50, Speed 40 (Total: 310)',
        'Mudkip > Marshtomp (Lv16) > Swampert (Lv36)',
        'Waterfall, Earthquake, Ice Punch, Stealth Rock',
        'The fin on Mudkip\'s head acts as highly sensitive radar. Using this fin to sense movements of water '
        'and air, this Pokemon can determine what is taking place around it without using its eyes. '
        'Swampert (Water/Ground) has only one weakness: Grass (4x).'
    )

    pdf.chapter_title('Weather Trio (Legendary)', 2)

    add_pokemon(pdf,
        'Groudon', '383', 'Ground (Primal: Ground/Fire)',
        'Drought, Desolate Land (Primal)',
        'HP 100, Atk 150, Def 140, Sp.Atk 100, Sp.Def 90, Spd 90 (Total: 670, Primal: 770)',
        'Does not evolve (Primal Reversion with Red Orb)',
        'Precipice Blades, Earthquake, Fire Punch, Swords Dance, Stone Edge',
        'Groudon is said to be the personification of the land itself. Legends tell of its many clashes '
        'against Kyogre, as each sought to gain the power of nature. Through Primal Reversion, its power '
        'is said to exceed even that of Mega Evolved Pokemon.'
    )

    add_pokemon(pdf,
        'Kyogre', '382', 'Water (Primal: Water)',
        'Drizzle, Primordial Sea (Primal)',
        'HP 100, Atk 100, Def 90, Sp.Atk 150, Sp.Def 140, Spd 90 (Total: 670, Primal: 770)',
        'Does not evolve (Primal Reversion with Blue Orb)',
        'Origin Pulse, Water Spout, Ice Beam, Thunder, Calm Mind',
        'Kyogre is said to be the personification of the sea itself. It is said to have expanded the seas by '
        'covering the land with torrential rains. It took to sleep after a cataclysmic battle with Groudon.'
    )

    add_pokemon(pdf,
        'Rayquaza', '384', 'Dragon/Flying (Mega: Dragon/Flying)',
        'Air Lock, Delta Stream (Mega)',
        'HP 105, Atk 150, Def 90, Sp.Atk 150, Sp.Def 90, Spd 95 (Total: 680, Mega: 780)',
        'Does not evolve (Mega Evolves by knowing Dragon Ascent, no Mega Stone needed)',
        'Dragon Ascent, Outrage, V-Create, Extreme Speed, Swords Dance',
        'Rayquaza is said to have lived for hundreds of millions of years in the ozone layer. Legends remain '
        'of how it put to rest the clash between Kyogre and Groudon. It is the only Pokemon that can Mega '
        'Evolve without a Mega Stone, making it unique among all Pokemon.'
    )

    # === BATTLE MECHANICS ===
    pdf.add_page()
    pdf.chapter_title('Battle Mechanics', 1)
    pdf.body_text(
        'Pokemon battles are the core gameplay mechanic. Understanding type effectiveness, status conditions, '
        'natures, and abilities is essential for competitive play.'
    )

    pdf.chapter_title('Type Effectiveness Chart', 2)
    pdf.body_text('Super Effective Matchups (2x Damage):')

    type_matchups = [
        ('Fire', 'Grass, Ice, Bug, Steel'),
        ('Water', 'Fire, Ground, Rock'),
        ('Electric', 'Water, Flying'),
        ('Grass', 'Water, Ground, Rock'),
        ('Ice', 'Grass, Ground, Flying, Dragon'),
        ('Fighting', 'Normal, Ice, Rock, Dark, Steel'),
        ('Poison', 'Grass, Fairy'),
        ('Ground', 'Fire, Electric, Poison, Rock, Steel'),
        ('Flying', 'Grass, Fighting, Bug'),
        ('Psychic', 'Fighting, Poison'),
        ('Bug', 'Grass, Psychic, Dark'),
        ('Rock', 'Fire, Ice, Flying, Bug'),
        ('Ghost', 'Psychic, Ghost'),
        ('Dragon', 'Dragon'),
        ('Dark', 'Psychic, Ghost'),
        ('Steel', 'Ice, Rock, Fairy'),
        ('Fairy', 'Fighting, Dragon, Dark'),
    ]
    for atk_type, targets in type_matchups:
        pdf.stat_line(atk_type, targets)
    pdf.ln(4)

    pdf.body_text('Immunities (0x Damage):')
    immunities = [
        'Normal and Fighting cannot hit Ghost type Pokemon',
        'Ground type moves cannot hit Flying type Pokemon',
        'Electric type moves cannot hit Ground type Pokemon',
        'Psychic type moves cannot hit Dark type Pokemon',
        'Ghost type moves cannot hit Normal type Pokemon',
        'Poison type moves cannot hit Steel type Pokemon',
        'Dragon type moves cannot hit Fairy type Pokemon',
    ]
    for imm in immunities:
        pdf.body_text('  * ' + imm)

    pdf.chapter_title('Status Conditions', 2)
    pdf.body_text('Non-Volatile Status Conditions (only one at a time):')
    statuses = [
        ('Burn', 'Halves physical attack damage, deals 1/16 max HP damage per turn. Fire-types are immune.'),
        ('Paralysis', 'Reduces Speed by 50%, 25% chance of being unable to move. Electric-types immune (Gen 6+).'),
        ('Sleep', 'Pokemon cannot move for 1-3 turns. Can use Sleep Talk and Snore while asleep.'),
        ('Freeze', 'Pokemon cannot move. 20% chance of thawing each turn. Fire-type moves thaw the user.'),
        ('Poison', 'Deals 1/8 max HP damage per turn. Poison and Steel-types are immune.'),
        ('Badly Poisoned', 'Damage increases each turn (1/16, 2/16, 3/16...). Poison and Steel-types immune.'),
    ]
    for name, desc in statuses:
        pdf.set_font('Helvetica', 'B', 10)
        pdf.cell(0, 5, name, 0, 1)
        pdf.set_font('Helvetica', '', 10)
        pdf.multi_cell(0, 5, desc)
        pdf.ln(2)

    pdf.body_text('Volatile Status Conditions (can stack):')
    vol_statuses = [
        ('Confusion', '33% chance of hitting self for 1-4 turns. Self-damage uses physical attack formula.'),
        ('Infatuation', '50% chance of being unable to attack. Only works on opposite gender.'),
        ('Flinch', 'Pokemon cannot move that turn. Only caused by certain moves when user moves first.'),
    ]
    for name, desc in vol_statuses:
        pdf.set_font('Helvetica', 'B', 10)
        pdf.cell(0, 5, name, 0, 1)
        pdf.set_font('Helvetica', '', 10)
        pdf.multi_cell(0, 5, desc)
        pdf.ln(2)

    pdf.chapter_title('Natures and Stats', 2)
    pdf.body_text(
        'Every Pokemon has one of 25 natures that affect stat growth. '
        'A nature increases one stat by 10% and decreases another by 10%. '
        'Five natures are neutral (no effect). The most commonly used competitive natures are:'
    )
    natures = [
        ('Adamant', '+Attack, -Sp.Atk (physical attackers)'),
        ('Jolly', '+Speed, -Sp.Atk (fast physical attackers)'),
        ('Modest', '+Sp.Atk, -Attack (special attackers)'),
        ('Timid', '+Speed, -Attack (fast special attackers)'),
        ('Bold', '+Defense, -Attack (physical walls)'),
        ('Calm', '+Sp.Def, -Attack (special walls)'),
        ('Impish', '+Defense, -Sp.Atk (physical walls using physical moves)'),
        ('Careful', '+Sp.Def, -Sp.Atk (special walls using physical moves)'),
    ]
    for name, desc in natures:
        pdf.stat_line(name, desc)

    # === EVOLUTION METHODS ===
    pdf.add_page()
    pdf.chapter_title('Evolution Methods', 1)
    pdf.body_text(
        'Pokemon can evolve through various methods. Evolution typically makes a Pokemon stronger, '
        'changes its appearance, and may change its type. Some Pokemon have multiple evolution paths.'
    )

    pdf.chapter_title('Level-Based Evolution', 2)
    pdf.body_text(
        'The most common method. Pokemon evolves when reaching a specific level during battle or via Rare Candy.'
    )
    level_evos = [
        'Charmander > Charmeleon at Level 16 > Charizard at Level 36',
        'Magikarp > Gyarados at Level 20 (one of the most dramatic evolutions)',
        'Dratini > Dragonair at Level 30 > Dragonite at Level 55',
        'Larvitar > Pupitar at Level 30 > Tyranitar at Level 55',
        'Beldum > Metang at Level 20 > Metagross at Level 45',
    ]
    for evo in level_evos:
        pdf.body_text('  * ' + evo)

    pdf.chapter_title('Stone-Based Evolution', 2)
    pdf.body_text('Requires using a specific evolution stone on the Pokemon.')
    stones = [
        ('Thunder Stone', 'Pikachu > Raichu, Eevee > Jolteon, Eelektrik > Eelektross'),
        ('Fire Stone', 'Vulpix > Ninetales, Eevee > Flareon, Growlithe > Arcanine'),
        ('Water Stone', 'Poliwhirl > Poliwrath, Shellder > Cloyster, Eevee > Vaporeon'),
        ('Leaf Stone', 'Gloom > Vileplume, Weepinbell > Victreebel, Exeggcute > Exeggutor'),
        ('Moon Stone', 'Nidorina > Nidoqueen, Nidorino > Nidoking, Clefairy > Clefable'),
        ('Sun Stone', 'Gloom > Bellossom, Sunkern > Sunflora'),
        ('Dawn Stone', 'Kirlia (Male) > Gallade, Snorunt (Female) > Froslass'),
        ('Dusk Stone', 'Murkrow > Honchkrow, Misdreavus > Mismagius, Lampent > Chandelure'),
        ('Ice Stone', 'Alolan Vulpix > Alolan Ninetales, Alolan Sandshrew > Alolan Sandslash'),
    ]
    for stone, evos in stones:
        pdf.stat_line(stone, evos)
    pdf.ln(4)

    pdf.chapter_title('Trade-Based Evolution', 2)
    pdf.body_text('Pokemon evolves when traded to another player. Some require holding a specific item.')
    trade_evos = [
        'Machoke > Machamp (trade)',
        'Haunter > Gengar (trade)',
        'Kadabra > Alakazam (trade)',
        'Graveler > Golem (trade)',
        'Onix > Steelix (trade holding Metal Coat)',
        'Scyther > Scizor (trade holding Metal Coat)',
        'Rhydon > Rhyperior (trade holding Protector)',
        'Electabuzz > Electivire (trade holding Electirizer)',
    ]
    for evo in trade_evos:
        pdf.body_text('  * ' + evo)

    pdf.chapter_title('Friendship-Based Evolution', 2)
    pdf.body_text('Pokemon evolves when friendship/happiness reaches 220 or higher.')
    friend_evos = [
        'Pichu > Pikachu (friendship)',
        'Togepi > Togetic (friendship)',
        'Riolu > Lucario (friendship, daytime only)',
        'Eevee > Espeon (friendship, daytime) / Umbreon (friendship, nighttime)',
        'Golbat > Crobat (friendship)',
        'Chansey > Blissey (friendship)',
    ]
    for evo in friend_evos:
        pdf.body_text('  * ' + evo)

    pdf.chapter_title('Special Condition Evolution', 2)
    special_evos = [
        ('Location-based', 'Magneton > Magnezone (near special magnetic field)'),
        ('Move-based', 'Tangela > Tangrowth (level up knowing Ancient Power)'),
        ('Gender-based', 'Combee (Female only) > Vespiquen'),
        ('Time-based', 'Rockruff > Lycanroc Midday (day) / Midnight (night) / Dusk (special)'),
        ('Affection-based', 'Eevee > Sylveon (knowing a Fairy-type move + high affection)'),
    ]
    for method, example in special_evos:
        pdf.stat_line(method, example)

    # Save
    output_path = os.path.join(os.path.dirname(__file__), 'pokemon_guide.pdf')
    pdf.output(output_path)
    print(f'PDF generated: {output_path}')
    print(f'Pages: {pdf.pages_count}')


if __name__ == '__main__':
    main()
