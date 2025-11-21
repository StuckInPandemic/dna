DROP DATABASE IF EXISTS Phase_4;
CREATE DATABASE Phase_4;
USE Phase_4;

CREATE TABLE Potion
(
    Potion_Name VARCHAR(25) NOT NULL,
    Duration TIME,
    Lusture DECIMAL(3,2),
    CHECK (Lusture >= 0.00 AND Lusture <= 1.00),
    PRIMARY KEY (Potion_Name)
);

CREATE TABLE PotionColor
(
    Potion_Name VARCHAR(25) NOT NULL,
    Color VARCHAR(15) NOT NULL,
    PRIMARY KEY (Potion_Name, Color),
    FOREIGN KEY (Potion_Name) REFERENCES Potion (Potion_Name)
);

CREATE TABLE Charac
(
    Character_Name VARCHAR(25) NOT NULL,
    Jump_Distance INT,
    Speed FLOAT,
    Health INT,
    PRIMARY KEY (Character_Name),
    CHECK (Character_Name IN ('Ice Spirit','Rolay Hogs','Dark Prince','Mega Knight','Ram Rider'))
);

CREATE TABLE Shop_Item
(
    Item_ID INT NOT NULL,
    Rarity VARCHAR(15) NOT NULL,
    PRIMARY KEY (Item_ID)
);

CREATE TABLE Recipe
(
    Recipe_ID INT NOT NULL,
    Validity VARCHAR(10),
    Potion_Name VARCHAR(25),
    PRIMARY KEY (Recipe_ID),
    CHECK (Validity IN ('Valid','Invalid')),
    FOREIGN KEY (Potion_Name) REFERENCES Potion (Potion_Name)
);

CREATE TABLE Ingredients
(
    Ingredient_Name VARCHAR(25) NOT NULL,
    Source_Arena VARCHAR(30),
    ITEM_ID INT NOT NULL,
    PRIMARY KEY (ITEM_ID),
    UNIQUE (Ingredient_Name),
    FOREIGN KEY (ITEM_ID) REFERENCES Shop_Item (Item_ID)
);

CREATE TABLE Troop
(
    Troop_ID INT NOT NULL,
    Risk INT DEFAULT 0,
    Character_Type VARCHAR(25) NOT NULL,
    King_ID INT NOT NULL,
    PRIMARY KEY (Troop_ID),
    FOREIGN KEY (Character_Type) REFERENCES Charac (Character_Name)
);

CREATE TABLE Recipe_Ingredients
(
    Recipe_ID INT NOT NULL,
    Ingredient_Name VARCHAR(25) NOT NULL,
    PRIMARY KEY (Recipe_ID, Ingredient_Name),
    FOREIGN KEY (Recipe_ID) REFERENCES Recipe (Recipe_ID),
    FOREIGN KEY (Ingredient_Name) REFERENCES Ingredients (Ingredient_Name)
);

CREATE TABLE Corrupted_Code
(
    Changes VARCHAR(500) NOT NULL,
    AffectingFeature VARCHAR(255),
    CodeLength INT,
    Item_ID INT NOT NULL,
    PRIMARY KEY (Item_ID),
    UNIQUE (Changes),
    FOREIGN KEY (Item_ID) REFERENCES Shop_Item (Item_ID)
);

CREATE TABLE Code_Base
(
    Relative_Path VARCHAR(255) NOT NULL,
    File_Name VARCHAR(100) NOT NULL,
    Extension VARCHAR(20) NOT NULL,
    Functionality VARCHAR(255),
    PRIMARY KEY (Relative_Path)
);

CREATE TABLE Shop
(
    Shop_ID INT NOT NULL,
    Shop_Location VARCHAR(255) NOT NULL,
    Contact_Method VARCHAR(100),
    PRIMARY KEY (Shop_ID)
);

CREATE TABLE Alchemist
(
    Vendor_ID INT NOT NULL,
    Reputation INT DEFAULT 0 NOT NULL,
    FName VARCHAR(100) NOT NULL,
    LName VARCHAR(100),
    Shop_ID INT NOT NULL,
    PRIMARY KEY (Vendor_ID),
    FOREIGN KEY (Shop_ID) REFERENCES Shop (Shop_ID)
);

CREATE TABLE Transactions
(
    Transaction_ID INT NOT NULL,
    Troop_ID INT NOT NULL,
    Vendor_ID INT NOT NULL,
    Time_Stamp DATETIME NOT NULL,
    UNIQUE (Transaction_ID, Vendor_ID),
    FOREIGN KEY (Troop_ID) REFERENCES Troop (Troop_ID),
    FOREIGN KEY (Vendor_ID) REFERENCES Alchemist (Vendor_ID)
);

CREATE TABLE Ingredients_Bought
(
    Transaction_ID INT NOT NULL,
    Vendor_ID INT NOT NULL,
    Ingredient_Bought VARCHAR(25) NOT NULL,
    UNIQUE (Transaction_ID, Vendor_ID, Ingredient_Bought),
    FOREIGN KEY (Transaction_ID, Vendor_ID) REFERENCES Transactions (Transaction_ID, Vendor_ID),
    FOREIGN KEY (Ingredient_Bought) REFERENCES Ingredients (Ingredient_Name)
);

CREATE TABLE Corrupted_Code_Bought
(
    Transaction_ID INT NOT NULL,
    Vendor_ID INT NOT NULL,
    Corrupted_Code_Bought VARCHAR(500) NOT NULL,
    UNIQUE (Transaction_ID, Vendor_ID, Corrupted_Code_Bought),
    FOREIGN KEY (Transaction_ID, Vendor_ID) REFERENCES Transactions (Transaction_ID, Vendor_ID),
    FOREIGN KEY (Corrupted_Code_Bought) REFERENCES Corrupted_Code (Changes)
);

CREATE TABLE Brewing_Attempt
(
    Attempt_Number INT NOT NULL,
    Troop_ID INT NOT NULL,
    Recipe_ID INT NOT NULL,
    UNIQUE (Attempt_Number, Troop_ID),
    FOREIGN KEY (Troop_ID) REFERENCES Troop (Troop_ID),
    FOREIGN KEY (Recipe_ID) REFERENCES Recipe (Recipe_ID)
);

CREATE TABLE Has_Stock
(
    Vendor_ID INT NOT NULL,
    Ingredient_Name VARCHAR(25) NOT NULL,
    PRIMARY KEY (Vendor_ID, Ingredient_Name),
    FOREIGN KEY (Vendor_ID) REFERENCES Alchemist (Vendor_ID),
    FOREIGN KEY (Ingredient_Name) REFERENCES Ingredients (Ingredient_Name)
);

CREATE TABLE Uses
(
    Recipe_ID INT NOT NULL,
    Ingredient_Name VARCHAR(25) NOT NULL,
    PRIMARY KEY (Recipe_ID, Ingredient_Name),
    FOREIGN KEY (Recipe_ID) REFERENCES Recipe (Recipe_ID),
    FOREIGN KEY (Ingredient_Name) REFERENCES Ingredients (Ingredient_Name)
);

CREATE TABLE Ingredient_Supply_Chain
(
    Troop_ID INT NOT NULL,
    Vendor_ID INT NOT NULL,
    Ingredient_Name VARCHAR(25) NOT NULL,
    Attempt_Number INT NOT NULL,
    Transaction_ID INT NOT NULL,
    UNIQUE (Troop_ID, Vendor_ID, Ingredient_Name, Attempt_Number, Transaction_ID),
    FOREIGN KEY (Ingredient_Name) REFERENCES Ingredients (Ingredient_Name),
    FOREIGN KEY (Attempt_Number, Troop_ID) REFERENCES Brewing_Attempt (Attempt_Number, Troop_ID),
    FOREIGN KEY (Transaction_ID, Vendor_ID) REFERENCES Transactions (Transaction_ID, Vendor_ID)
);
