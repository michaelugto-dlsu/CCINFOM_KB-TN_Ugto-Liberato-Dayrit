INSERT INTO Player (Player_ID, HP_Max, AP_Max) VALUES (1, 10, 10);

INSERT INTO Cases (Case_ID, Case_Details, Clue_Max, Deductions_Max, Is_Completed) VALUES
(1001, 'Fool''s Gold, A precious ancient golden artifact was stolen from the local museum during a tour. The area was put on immediate lockdown by the museum manager and everyone in the tour will be kept within the building until the missing artifact is revealed or until the official police intervene.', 12, 9, 0);

INSERT INTO Locations (Location_Code, Location_Name, Enemy_Max, Clue_Max) VALUES
(2001, 'Pre-Colonial Exhibit', 3, 5),
(2002, 'Security Office', 2, 1),
(2003, 'Bathroom', 0, 1),
(2004, 'Front Desk', 1, 1);

INSERT INTO Interactables (Entity_ID, Location_Code) VALUES
(3001, 2002), (3002, 2002), (3003, 2001), (3004, 2001), (3005, 2001), (3006, 2004),
(3007, 2002), (3008, 2002);

INSERT INTO Enemies (Entity_ID, Enemy_Name, Is_Defeated) VALUES
(3001, 'Lead Guard - Hyde Presser', 0),
(3002, 'New Guard - Rob Burns', 0),
(3003, 'Tour Guide - Terra Cotta', 0),
(3004, 'Nervous Tourist - Lester Shifty', 0),
(3005, 'Other Tourist - Gee Lance', 0),
(3006, 'Museum Manager - Richard Manard', 0);

INSERT INTO Containers (Entity_ID, Container_Name, Contained_Clues, Is_Broken) VALUES
(3007, 'Locker 1', 6008, 0),
(3008, 'Locker 2', 6012, 0);

INSERT INTO Clues (Clue_ID, Clue_Name, Clue_Description, Clue_Type, Location_Code, Case_ID) VALUES
(6001, 'Hyde Presser', 'The lead guard who was in the security office handling paperwork until the switch alarm sounded for the stolen artifact was found. Saw the new guard in their locker room and called them to help investigate.', 'Testimony', 2002, 1001),
(6002, 'Rob Burns', 'A new shifty museum guard who claims to have gone to search for the former man and returned with the lead guard.', 'Testimony', 2002, 1001),
(6003, 'Terra Cotta', 'The tour guide who is very worried and appreciative of all the historical artifacts. Was the one who noticed during the tour and pressed a switch alarm to alert the security office when they returned to the area of its source.', 'Testimony', 2001, 1001),
(6004, 'Lester Shifty', 'A nervous man who signed up for the tour, but disappeared at some point into the tour and was only found after the artifact was noticed to be missing. He was in the bathroom because he felt a stomach ache suddenly during the tour.', 'Testimony', 2001, 1001),
(6005, 'Gee Lance', 'Another tourist who was on the tour who mostly followed it and may have noticed something about the other tourist.', 'Testimony', 2001, 1001),
(6006, 'Richard Manard', 'Very uptight and grumpy, was at the front desk.', 'Testimony', 2004, 1001),
(6007, 'Broken Glass', 'Broken glass which once housed the golden artifact in the Pre-Colonial Exhibit.', 'Evidence', 2001, 1001),
(6008, 'Golden Artifact', 'A great treasure of the native Americans, depicts an ancient deity they once worshipped.', 'Evidence', 2002, 1001),
(6009, 'Laxatives', 'A medicine container for laxatives. Recently emptied.', 'Evidence', 2002, 1001),
(6010, 'Snack Tray', 'A silver metal snack tray commonly seen in cafeterias. Has a small upward dent on its left side, indicating a sudden drop may have caused it.', 'Evidence', 2001, 1001),
(6011, 'Lockers', 'Two metal lockers within the Security Office.', 'Evidence', 2002, 1001),
(6012, 'Baton', 'A standard-issue police baton with what seems to be bits of glass shards embedded within it.', 'Evidence', 2002, 1001);

INSERT INTO Deductions (Deduction_ID, Full_Sentence, Missing_Clues) VALUES
(7001, 'The broken glass used to encase the (Artifact).', 6008),
(7002, '(Lester) was missing when the artifact was stolen.', 6004),
(7003, 'Gee saw (Rob) run from his post.', 6002),
(7004, '(Snack Tray) was tampered with,', 6010),
(7005, 'and the (Laxatives) was used on it.', 6009),
(7006, '(Lester) ate from the snack tray.', 6004),
(7007, 'The broken glass was broken with the (Baton).', 6012),
(7008, 'The artifact is in the (Lockers).', 6011),
(7009, 'The true culprit is (Rob).', 6002);

INSERT INTO Deduction_Clues (Required_Clue_ID, Clue_ID, Deduction_ID) VALUES
(8001, 6008, 7001), (8002, 6004, 7002), (8003, 6002, 7003),
(8004, 6010, 7004), (8005, 6009, 7005), (8006, 6004, 7006),
(8007, 6012, 7007), (8008, 6011, 7008), (8009, 6002, 7009);

INSERT INTO Case_Data (Case_Data_ID, Required_Clue_ID, Case_ID) VALUES
(9001, 8001, 1001), (9002, 8002, 1001), (9003, 8003, 1001),
(9004, 8004, 1001), (9005, 8005, 1001), (9006, 8006, 1001),
(9007, 8007, 1001), (9008, 8008, 1001), (9009, 8009, 1001);

INSERT INTO Involves (Location_Code, Case_ID) VALUES
(2001, 1001), (2002, 1001), (2003, 1001), (2004, 1001);
