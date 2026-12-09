INSERT INTO Player (pLAYER_ID, HP_Max, AP_Max) VALUES
(00001, 10, 10);


INSERT INTO Cases(Case_ID, Case_Details, Clue_Max, Deductions_Max, Is_Completed) VALUES
(01001, "Fool's Gold, A precious ancient golden artifact was stolen from the local museum during a tour. 
The area was put on immediate lockdown by the museum manager and everyone in the tour will be kept within 
the building until the missing artifact is revealed or until the official police intervene", 14, 9, 0);  


INSERT INTO Locations (Location_Code, Location_Name, Enemy_Max, Clue_Max) VALUES
(02001, "Pre-Colonial Exhibit", 3, 5),
(02002, "Security Office", 2, 6),
(02003, "Bathroom", 0, 2),
(02004, "Front Desk", 1, 1);



INSERT INTO Interactables(Entity_ID, Location_Code) VALUES
(03001, 02002), 
(03002, 02002),
(03003, 02001),
(03004, 02001),
(03005, 02001),
(03006, 02004),
(03007, 02002), 
(03008, 02002),
(03009, 02003);


INSERT INTO Enemies (Entity_ID, Enemy_Name, Is_Defeated) VALUES
(03001, "Lead Guard - Hyde Presser", 0),
(03002, "New Guard - Rob Burns", 0),
(03003, "Tour Guide - Terra Cotta", 0),
(03004, "Nervous Tourist - Lester Shifty", 0), 
(03005, "Other Tourist - Gee Lance", 0),
(03006, "Museum Manager - Richard Manard", 0);


INSERT INTO Clues (Clue_ID, Clue_Name, Clue_Description, Clue_Type, Location_Code, Case_ID) VALUES

(06001, "Hyde Presser", "The lead guard who was in the security office handling paperwork until the 
switch alarm sounded for the stolen artifact was found. Saw the new guard in their locker room and 
called them to help investigate.", "Testimony", 02002, 01001),

(06002, "Rob Burns", "A new shifty museum guard who claims to have gone to search for the 
former man and returned with the lead guard.", "Testimony", 02002, 01001),

(06003, "Terra Cotta", "The tour guide who is very worried and appreciative of all the 
historical artifacts who is very passionate and is very supportive of the Protagonist. 
Was the one who noticed during the tour and pressed a switch alarm to alert the security 
office when they returned to the area of its source.", "Testimony", 02001, 01001),

(06004, "Lester Shifty", "A nervous man who signed up for the tour, but disappeared at 
some point into the tour and was only found after the artifact was noticed to be missing, 
he was in the bathroom because he felt a stomach ache suddenly during the tour.", "Testimony", 02001, 01001),


(06005, "Gee Lance", "Another tourist who was on the tour who mostly followed 
it and may have noticed something about the other tourist.", "Testimony", 02001, 01001),

(06006, "Richard Manard", "Very uptight and grumpy, was at the front desk.", "Testimony", 02004, 01001),

(06007, "Broken Glass", "Broken glass which once housed the golden artifact in the Pre-Colonial Exhibit.", "Evidence", 02001, 01001),

(06008, "The Golden Artifact", "A great treasure of the native Americans, depicts an ancient deity they once worshipped.", "Evidence", 02002, 01001),

(06009, "Laxative Container", "A medicine container for laxatives. Recently emptied.", "Evidence", 02003, 01001),

(06010, "Snack tray", "A silver metal snack tray commonly seen in cafeterias. Has a small upward dent in on its left side, 
indicating a sudden drop may have caused it.", "Evidence", 02001, 01001),

(06011, "Locker 1", "A metal locker within the Security Office. Contains the hidden Golden Artifact.", "Evidence", 02002, 01001),

(06012, "Baton", "A standard-issue police baton with what seems to be bits of glass shards embedded within it", "Evidence", 02002, 01001),

(06013, "Locker 2", "A metal locker within the Security Office. Contains a Police Batton.", "Evidence", 02002, 01001),

(06014, "Trash Can", "A metal trash can. Standard for most bathrooms. Contains a Laxative Container.", "Evidence", 02003, 01001);



INSERT INTO Containers (Entity_ID, Container_Name, Contained_Clues, Is_Broken) VALUES
(03007, "Locker 1", 06008, 0),
(03008, "Locker 2", 06012, 0),
(03009, "Trash Can", 06009, 0);


INSERT INTO Deductions(Deduction_ID, Full_Sentence, Missing_Clues) VALUES
(07001, "The broken glass used to encase the (Artifact).",  06008),
(07002, "(Lester) was missing when the artifact was stolen.", 06004),
(07003, "Gee saw (Rob) run from his post.", 06002),
(07004, "(Snack Tray) was tampered with,",  06010),
(07005, "and the (Laxatives) was used on it.",  06009),
(07006, "(Lester) ate from the snack tray.",  06004),
(07007, "The broken glass was broken with the (Baton).", 06012),
(07008, "The artifact is in the (Lockers).",  06011),
(07009, "The true culprit is (Rob).",  06002);


INSERT INTO Deduction_Clues(Required_Clue_ID, Clue_ID, Deduction_ID) VALUES
(08001, 06008, 07001),
(08002, 06004, 07002),
(08003, 06002, 07003),
(08004, 06010, 07004),
(08005, 06009, 07005),
(08006, 06004, 07006),
(08007, 06012, 07007),
(08008, 06011, 07008),
(08009, 06002, 07009);


INSERT INTO Case_Data(Required_Clue_ID, Case_ID) VALUES
(08001, 01001),
(08002, 01001),
(08003, 01001),
(08004, 01001),
(08005, 01001),
(08006, 01001),
(08007, 01001),
(08008, 01001),
(08009, 01001);



INSERT INTO Solves (Player_ID, Case_ID) VALUES
(00001, 01001);

INSERT INTO Travels (Player_ID, Location_Code) VALUES
(00001, 02001),
(00001, 02002),
(00001, 02003),
(00001, 02004);


INSERT INTO Collects (Clue_ID, Player_ID) VALUES
(06001, 00001),
(06002, 00001),
(06003, 00001),
(06004, 00001),
(06005, 00001),
(06006, 00001),
(06007, 00001),
(06008, 00001),
(06009, 00001),
(06010, 00001),
(06011, 00001),
(06012, 00001);


INSERT INTO Completes (Player_ID, Deduction_ID) VALUES
(00001, 07001),
(00001, 07002),
(00001, 07003),
(00001, 07004),
(00001, 07005),
(00001, 07006),
(00001, 07007),
(00001, 07008),
(00001, 07009);


INSERT INTO Involves (Location_Code, Case_ID) VALUES
(02001, 01001),
(02002, 01001),
(02003, 01001),
(02004, 01001);
