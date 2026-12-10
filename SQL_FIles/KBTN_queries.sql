-- 1. Case progress
-- counts the clues and deductions the player actually finished and checks if the case is solved
SELECT p.Player_ID, c.Case_ID,
       COUNT(DISTINCT collected.Clue_ID) AS Clues_Found,
       c.Clue_Max AS Total_Clues,
       COUNT(DISTINCT done.Deduction_ID) AS Deductions_Done,
       c.Deductions_Max AS Total_Deductions,
       ROUND(100.0 * COUNT(DISTINCT done.Deduction_ID) / NULLIF(c.Deductions_Max, 0), 1) AS Deduction_Percent,
       CASE WHEN s.Player_ID IS NULL THEN 'Unsolved' ELSE 'Solved' END AS Case_Status
FROM Player p CROSS JOIN Cases c
LEFT JOIN Clues cl ON cl.Case_ID = c.Case_ID
LEFT JOIN Collects collected ON collected.Clue_ID = cl.Clue_ID AND collected.Player_ID = p.Player_ID
LEFT JOIN Case_Data cd ON cd.Case_ID = c.Case_ID
LEFT JOIN Deduction_Clues dc ON dc.Required_Clue_ID = cd.Required_Clue_ID
LEFT JOIN Completes done ON done.Deduction_ID = dc.Deduction_ID AND done.Player_ID = p.Player_ID
LEFT JOIN Solves s ON s.Player_ID = p.Player_ID AND s.Case_ID = c.Case_ID
GROUP BY p.Player_ID, c.Case_ID, c.Clue_Max, c.Deductions_Max, s.Player_ID
ORDER BY p.Player_ID, c.Case_ID;

-- 2. Room progress
-- this lets us see which rooms the player went to and how many clues are left in each
SELECT p.Player_ID, l.Location_Name,
       CASE WHEN t.Player_ID IS NULL THEN 'No' ELSE 'Yes' END AS Visited,
       COUNT(cl.Clue_ID) AS Total_Clues,
       COUNT(co.Clue_ID) AS Clues_Found,
       COUNT(cl.Clue_ID) - COUNT(co.Clue_ID) AS Clues_Left
FROM Player p CROSS JOIN Locations l
LEFT JOIN Travels t ON t.Player_ID = p.Player_ID AND t.Location_Code = l.Location_Code
LEFT JOIN Clues cl ON cl.Location_Code = l.Location_Code
LEFT JOIN Collects co ON co.Clue_ID = cl.Clue_ID AND co.Player_ID = p.Player_ID
GROUP BY p.Player_ID, l.Location_Code, l.Location_Name, t.Player_ID
ORDER BY p.Player_ID, l.Location_Code;

-- 3. Clue types
-- separates the evidence from the testimonies so we can see how many of each we got
SELECT p.Player_ID, cl.Clue_Type, COUNT(cl.Clue_ID) AS Available,
       COUNT(co.Clue_ID) AS Collected
FROM Player p CROSS JOIN Clues cl
LEFT JOIN Collects co ON co.Clue_ID = cl.Clue_ID AND co.Player_ID = p.Player_ID
GROUP BY p.Player_ID, cl.Clue_Type
ORDER BY p.Player_ID, cl.Clue_Type;

-- 4. Deduction status
-- just shows which deductions are done without showing the actual answers
SELECT p.Player_ID, d.Deduction_ID,
       CASE WHEN co.Player_ID IS NULL THEN 'Pending' ELSE 'Completed' END AS Status
FROM Player p CROSS JOIN Deductions d
LEFT JOIN Completes co ON co.Player_ID = p.Player_ID AND co.Deduction_ID = d.Deduction_ID
ORDER BY p.Player_ID, d.Deduction_ID;
