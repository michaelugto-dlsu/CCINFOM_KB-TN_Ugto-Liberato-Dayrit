CREATE TABLE Player(
    Player_ID INT PRIMARY KEY UNIQUE,
    HP_Max INT,
    AP_Max INT
);

CREATE TABLE Locations(
    Location_Code INT PRIMARY KEY UNIQUE,
    Location_Name VARCHAR(100),
    Enemy_Max INT,
    Clue_Max INT
);

CREATE TABLE Cases(
    Case_ID INT PRIMARY KEY UNIQUE,
    Case_Details VARCHAR (500),
    Clue_Max INT,
    Deductions_Max INT,
    Is_Completed TINYINT(1) 
);

CREATE TABLE Clues(
    Clue_ID INT PRIMARY KEY UNIQUE,
    Clue_Name VARCHAR(100),
    Clue_Description VARCHAR(500),
    Clue_Type VARCHAR(100),
    Location_Code INT,
    Case_ID INT,
    FOREIGN KEY (Location_Code) REFERENCES Locations(Location_Code),
    FOREIGN KEY (Case_ID) REFERENCES Cases(Case_ID) 
);

CREATE TABLE Deductions(
    Deduction_ID INT PRIMARY KEY UNIQUE,
    Full_Sentence VARCHAR (300),
    Missing_Clues INT,
    FOREIGN KEY (Missing_Clues) REFERENCES Clues(Clue_ID)
);

CREATE TABLE Interactables(
    Entity_ID INT PRIMARY KEY UNIQUE,
    Location_Code INT,
    FOREIGN KEY (Location_Code) REFERENCES Locations(Location_Code)
);


CREATE TABLE Enemies(
    Entity_ID INT PRIMARY KEY UNIQUE,
    Enemy_Name VARCHAR(100),
    Is_Defeated TINYINT(1),
    FOREIGN KEY (Entity_ID) REFERENCES Interactables(Entity_ID)
);

CREATE TABLE Containers(
    Entity_ID INT PRIMARY KEY UNIQUE,
    Container_Name VARCHAR(100),
    Contained_Clues INT,
    Is_Broken TINYINT(1),
    FOREIGN KEY (Entity_ID) REFERENCES Interactables(Entity_ID),
    FOREIGN KEY (Contained_Clues) REFERENCES Clues(Clue_ID)
);

CREATE TABLE Deduction_Clues(
    Required_Clue_ID INT PRIMARY KEY,
    Clue_ID INT NOT NULL,
    Deduction_ID INT NOT NULL,
    UNIQUE (Clue_ID, Deduction_ID),
    FOREIGN KEY (Clue_ID) REFERENCES Clues(Clue_ID),
    FOREIGN KEY (Deduction_ID) REFERENCES Deductions(Deduction_ID)
);

CREATE TABLE Case_Data(
    Required_Clue_ID INT NOT NULL,
    Case_ID INT NOT NULL,
    PRIMARY KEY (Required_Clue_ID, Case_ID),
    FOREIGN KEY (Required_Clue_ID) REFERENCES Deduction_Clues(Required_Clue_ID),
    FOREIGN KEY (Case_ID) REFERENCES Cases(Case_ID)
);

CREATE TABLE Solves (
    Player_ID INT,
    Case_ID INT,
    PRIMARY KEY (Player_ID, Case_ID),
    FOREIGN KEY (Player_ID) REFERENCES Player(Player_ID),
    FOREIGN KEY (Case_ID) REFERENCES Cases(Case_ID)
);

CREATE TABLE Travels(
    Player_ID INT,
    Location_Code INT,
    PRIMARY KEY (Player_ID, Location_Code),
    FOREIGN KEY (Player_ID) REFERENCES Player(Player_ID),
    FOREIGN KEY (Location_Code) REFERENCES Locations(Location_Code)
);

CREATE TABLE Collects(
    Clue_ID INT,
    Player_ID INT,
    PRIMARY KEY (Clue_ID, Player_ID),
    FOREIGN KEY (Clue_ID) REFERENCES Clues(Clue_ID),
    FOREIGN KEY (Player_ID) REFERENCES Player(Player_ID)
);

CREATE TABLE Completes (
    Player_ID INT,
    Deduction_ID INT,
    PRIMARY KEY (Player_ID, Deduction_ID),
    FOREIGN KEY (Player_ID) REFERENCES Player(Player_ID),
    FOREIGN KEY (Deduction_ID) REFERENCES Deductions(Deduction_ID)
);

CREATE TABLE Involves (
    Location_Code INT,                        
    Case_ID INT,
    PRIMARY KEY (Location_Code, Case_ID),
    FOREIGN KEY (Location_Code) REFERENCES Locations(Location_Code),
    FOREIGN KEY (Case_ID) REFERENCES Cases(Case_ID)
);