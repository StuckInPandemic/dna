USE Phase_4;

INSERT INTO Potion (Potion_Name, Duration, Lusture) VALUES
('Leapers Liqueur','00:02:30',0.75),
('Vaultwisp Draft','00:03:10',0.68),
('River-Runners Rush','00:01:45',0.52),
('Windstride Solution','00:02:05',0.40),
('Vitalis Tincture','00:03:45',0.92),
('Heartwood Salve','00:03:00',0.92),
('Aetherdash Draught','00:02:45',0.32),
('Coursing Vitality Philter','00:01:50',0.32),
('Resilient Spring Potion','00:01:00',0.10);

INSERT INTO Charac (Character_Name, Jump_Distance, Speed, Health) VALUES
('Ice Spirit',12,3.2,850),
('Rolay Hogs',6,3.8,2500),
('Dark Prince',10,2.6,2600),
('Mega Knight',15,2.0,3500),
('Ram Rider',8,3.1,2900);

INSERT INTO Shop_Item (Item_ID, Rarity) VALUES
(1,'Common'),(2,'Common'),(3,'Common'),(4,'Rare'),(5,'Rare'),
(6,'Epic'),(7,'Epic'),(8,'Legendary'),(9,'Legendary'),(10,'Common'),
(11,'Rare'),(12,'Epic'),(13,'Legendary'),(14,'Common'),(15,'Rare'),
(16,'Epic'),(17,'Rare'),(18,'Legendary'),(19,'Epic'),(20,'Legendary');

INSERT INTO Ingredients (Ingredient_Name, Source_Arena, ITEM_ID) VALUES
('Fairy Dust','P.E.K.K.A''s Playhouse',1),
('Goblin Tears','Goblin Stadium',2),
('Dragon Scale','Dragon Spa',3),
('Phoenix Feather','Frozen Peak',4),
('Unicorn Horn','Legendary Arena',5),
('Mandrake Root','Spell Valley',6),
('Moonstone','Royal Arena',7),
('Stardust','Challenger III',8),
('Ghost Essence','Graveyard',9),
('Troll Blood','Barbarian Bowl',10),
('Wisp Light','Electro Valley',11),
('Hydra Venom','Serpent Sanctuary',12),
('Griffin Claw','Cloud Arena',13),
('Basilisk Fang','Poison Paradise',14),
('Chimera Heart','Mythic Maze',15);

INSERT INTO Recipe (Recipe_ID, Validity, Potion_Name) VALUES
(1,'Valid','Leapers Liqueur'),
(2,'Valid','Vaultwisp Draft'),
(3,'Valid','River-Runners Rush'),
(4,'Valid','Windstride Solution'),
(5,'Valid','Vitalis Tincture'),
(6,'Valid','Heartwood Salve'),
(7,'Valid','Aetherdash Draught'),
(8,'Valid','Coursing Vitality Philter'),
(9,'Valid','Resilient Spring Potion'),
(10,'Invalid','Leapers Liqueur'),
(11,'Invalid','Vaultwisp Draft'),
(12,'Invalid','River-Runners Rush');

INSERT INTO Troop (Troop_ID, Risk, Character_Type, King_ID) VALUES
(1,2,'Ice Spirit',1),(2,5,'Rolay Hogs',1),(3,3,'Dark Prince',1),
(4,7,'Mega Knight',1),(5,4,'Ram Rider',1),
(6,1,'Ice Spirit',2),(7,6,'Rolay Hogs',2),(8,2,'Dark Prince',2),
(9,8,'Mega Knight',2),(10,3,'Ram Rider',2),
(11,4,'Ice Spirit',3),(12,9,'Rolay Hogs',3),(13,5,'Dark Prince',3),
(14,6,'Mega Knight',3),(15,7,'Ram Rider',3);

INSERT INTO Corrupted_Code (Changes,AffectingFeature,CodeLength,Item_ID) VALUES
('Increased elixir cost by 2','Balance',150,16),
('Reduced spawn delay by 1s','Spawn Mechanics',200,17),
('Doubled hitpoints','Health System',180,18),
('Removed knockback effect','Physics Engine',220,19),
('Increased attack speed 50%','Combat System',190,20);

INSERT INTO Code_Base (Relative_Path, File_Name, Extension, Functionality) VALUES
('/game/entities/','troop_behavior','lua','Controls troop AI and movement'),
('/game/combat/','damage_calculator','cpp','Handles damage calculations'),
('/game/resources/','elixir_manager','java','Manages elixir generation'),
('/game/ui/','card_selector','cs','Handles card selection interface'),
('/game/physics/','collision_detector','cpp','Detects collisions between entities');

INSERT INTO Shop (Shop_ID,Shop_Location,Contact_Method) VALUES
(1,'Underground Arena - Level B2','Dark Owl Messenger'),
(2,'Royal Crypt - Hidden Chamber','Ghost Pigeon'),
(3,'Goblin Mine Shaft 7B','Tunnel Rat'),
(4,'Dragon Lair - Western Cave','Smoke Signals'),
(5,'Ancient Ruins - Lower Level','Crystal Ball');

INSERT INTO Alchemist (Vendor_ID,Reputation,FName,LName,Shop_ID) VALUES
(1,85,'Merlin','Ambrosius',1),
(2,92,'Morgana','LeFay',2),
(3,78,'Zoltan','Khan',3),
(4,95,'Circe','Aeaea',4),
(5,88,'Nicolas','Flamel',5);

INSERT INTO Recipe_Ingredients (Recipe_ID, Ingredient_Name) VALUES
(1,'Fairy Dust'),(1,'Mandrake Root'),(1,'Griffin Claw'),
(2,'Wisp Light'),(2,'Moonstone'),(2,'Unicorn Horn'),
(3,'Troll Blood'),(3,'Ghost Essence'),(3,'Basilisk Fang'),
(4,'Goblin Tears'),(4,'Dragon Scale'),(4,'Phoenix Feather'),
(5,'Chimera Heart'),(5,'Stardust'),(5,'Hydra Venom'),
(6,'Mandrake Root'),(6,'Phoenix Feather'),(6,'Chimera Heart'),
(7,'Fairy Dust'),(7,'Ghost Essence'),(7,'Moonstone'),
(8,'Troll Blood'),(8,'Chimera Heart'),(8,'Dragon Scale'),
(9,'Griffin Claw'),(9,'Hydra Venom'),(9,'Stardust'),
(10,'Fairy Dust'),(10,'Troll Blood'),
(11,'Wisp Light'),(11,'Basilisk Fang'),
(12,'Goblin Tears'),(12,'Chimera Heart');

INSERT INTO Transactions (Transaction_ID,Troop_ID,Vendor_ID,Time_Stamp) VALUES
(1,1,1,'2024-01-15 10:30:00'),(2,2,2,'2024-01-16 14:45:00'),
(3,3,3,'2024-01-17 16:20:00'),(4,4,4,'2024-01-18 11:15:00'),
(5,5,5,'2024-01-19 09:30:00'),
(6,6,1,'2023-12-10 13:25:00'),(7,7,2,'2023-12-12 15:40:00'),
(8,8,3,'2023-12-15 10:10:00'),(9,9,4,'2023-12-18 14:55:00'),
(10,10,5,'2023-12-20 16:30:00'),
(11,11,1,'2023-11-05 08:45:00'),(12,12,2,'2023-11-08 12:20:00'),
(13,13,3,'2023-11-12 15:15:00'),(14,14,4,'2023-11-16 09:40:00'),
(15,15,5,'2023-11-25 14:10:00');

INSERT INTO Brewing_Attempt (Attempt_Number,Troop_ID,Recipe_ID) VALUES
(1,1,1),(2,1,10),(3,2,2),(4,3,3),(5,4,4),
(6,5,5),(7,1,7),(8,2,8),(9,3,9),
(10,6,1),(11,7,2),(12,8,3),(13,9,4),(14,10,5),
(15,6,11),(16,7,7),(17,8,8),(18,9,9),
(19,11,1),(20,12,2),(21,13,3),(22,14,4),(23,15,5),
(24,11,12),(25,12,7),(26,13,8),(27,14,9);

INSERT INTO Ingredients_Bought (Transaction_ID,Vendor_ID,Ingredient_Bought) VALUES
(1,1,'Fairy Dust'),(1,1,'Mandrake Root'),
(2,2,'Wisp Light'),(2,2,'Moonstone'),
(3,3,'Troll Blood'),(3,3,'Ghost Essence'),
(4,4,'Goblin Tears'),(4,4,'Dragon Scale'),
(5,5,'Chimera Heart'),(5,5,'Stardust'),
(6,1,'Griffin Claw'),(6,1,'Hydra Venom'),
(7,2,'Phoenix Feather'),(7,2,'Unicorn Horn'),
(8,3,'Basilisk Fang'),(8,3,'Mandrake Root'),
(9,4,'Ghost Essence'),(9,4,'Troll Blood'),
(10,5,'Dragon Scale'),(10,5,'Phoenix Feather'),
(11,1,'Stardust'),(11,1,'Chimera Heart'),
(12,2,'Moonstone'),(12,2,'Wisp Light'),
(13,3,'Fairy Dust'),(13,3,'Griffin Claw'),
(14,4,'Hydra Venom'),(14,4,'Basilisk Fang'),
(15,5,'Unicorn Horn'),(15,5,'Goblin Tears');

INSERT INTO Corrupted_Code_Bought (Transaction_ID,Vendor_ID,Corrupted_Code_Bought) VALUES
(1,1,'Increased elixir cost by 2'),
(3,3,'Reduced spawn delay by 1s'),
(5,5,'Doubled hitpoints'),
(7,2,'Removed knockback effect'),
(9,4,'Increased attack speed 50%');

INSERT INTO Has_Stock (Vendor_ID,Ingredient_Name) VALUES
(1,'Fairy Dust'),(1,'Mandrake Root'),(1,'Griffin Claw'),(1,'Stardust'),
(2,'Wisp Light'),(2,'Moonstone'),(2,'Unicorn Horn'),(2,'Phoenix Feather'),
(3,'Troll Blood'),(3,'Ghost Essence'),(3,'Basilisk Fang'),(3,'Fairy Dust'),
(4,'Goblin Tears'),(4,'Dragon Scale'),(4,'Phoenix Feather'),(4,'Ghost Essence'),
(5,'Chimera Heart'),(5,'Stardust'),(5,'Hydra Venom'),(5,'Dragon Scale');

INSERT INTO Uses (Recipe_ID,Ingredient_Name) VALUES
(1,'Fairy Dust'),(1,'Mandrake Root'),(1,'Griffin Claw'),
(2,'Wisp Light'),(2,'Moonstone'),(2,'Unicorn Horn'),
(3,'Troll Blood'),(3,'Ghost Essence'),(3,'Basilisk Fang'),
(4,'Goblin Tears'),(4,'Dragon Scale'),(4,'Phoenix Feather'),
(5,'Chimera Heart'),(5,'Stardust'),(5,'Hydra Venom'),
(6,'Mandrake Root'),(6,'Phoenix Feather'),(6,'Chimera Heart'),
(7,'Fairy Dust'),(7,'Ghost Essence'),(7,'Moonstone'),
(8,'Troll Blood'),(8,'Chimera Heart'),(8,'Dragon Scale'),
(9,'Griffin Claw'),(9,'Hydra Venom'),(9,'Stardust');

INSERT INTO Ingredient_Supply_Chain (Troop_ID,Vendor_ID,Ingredient_Name,Attempt_Number,Transaction_ID) VALUES
(1,1,'Fairy Dust',1,1),(1,1,'Mandrake Root',1,1),
(2,2,'Wisp Light',3,2),(2,2,'Moonstone',3,2),
(3,3,'Troll Blood',4,3),(3,3,'Ghost Essence',4,3),
(4,4,'Goblin Tears',5,4),(4,4,'Dragon Scale',5,4),
(5,5,'Chimera Heart',6,5),(5,5,'Stardust',6,5);
