-- Schema extension for advanced features (run after schema.sql)
USE Phase_4;

ALTER TABLE Alchemist ADD COLUMN IF NOT EXISTS Is_Quarantined TINYINT(1) DEFAULT 0;
ALTER TABLE Has_Stock ADD COLUMN IF NOT EXISTS Quantity INT DEFAULT 0;
ALTER TABLE Brewing_Attempt ADD COLUMN IF NOT EXISTS Effect VARCHAR(30);
ALTER TABLE Ingredients_Bought ADD COLUMN IF NOT EXISTS Price DECIMAL(10,2) DEFAULT 0.00;
ALTER TABLE Corrupted_Code_Bought ADD COLUMN IF NOT EXISTS Code_Price DECIMAL(10,2) DEFAULT 0.00;

CREATE TABLE IF NOT EXISTS Archived_Corrupted_Code (
  Item_ID INT NOT NULL PRIMARY KEY,
  Changes VARCHAR(500) NOT NULL,
  AffectingFeature VARCHAR(255),
  CodeLength INT,
  Archived_At DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS Archived_Corrupted_Code_Bought (
  Transaction_ID INT NOT NULL,
  Vendor_ID INT NOT NULL,
  Corrupted_Code_Changes VARCHAR(500) NOT NULL,
  Code_Price DECIMAL(10,2) DEFAULT 0.00,
  Archived_At DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (Transaction_ID, Vendor_ID, Corrupted_Code_Changes)
);

CREATE TABLE IF NOT EXISTS Quarantined_Stock (
  Vendor_ID INT NOT NULL,
  Ingredient_Name VARCHAR(25) NOT NULL,
  Quantity INT NOT NULL,
  Quarantined_At DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (Vendor_ID, Ingredient_Name)
);
