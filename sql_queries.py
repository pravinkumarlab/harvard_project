QUERIES = {

# ───── artifact_metadata ─────
"1. List all artifacts from the 11th century belonging to Byzantine culture":
"SELECT * FROM artifact_metadata WHERE century LIKE '%11th%' AND culture LIKE '%Byzantine%'",

"2. What are the unique cultures represented in the artifacts?":
"SELECT DISTINCT culture FROM artifact_metadata",

"3. List all artifacts from the Archaic Period":
"SELECT * FROM artifact_metadata WHERE period LIKE '%Archaic%'",

"4. List artifact titles ordered by accession year in descending order":
"SELECT title, accessionyear FROM artifact_metadata ORDER BY accessionyear DESC",

"5. How many artifacts are there per department?":
"SELECT department, COUNT(*) AS total FROM artifact_metadata GROUP BY department",

# ───── artifact_media ─────
"6. Which artifacts have more than 1 image?":
"SELECT * FROM artifact_media WHERE imagecount > 1",

"7. What is the average rank of all artifacts?":
"SELECT AVG(rank) AS avg_rank FROM artifact_media",

"8. Which artifacts have a higher colorcount than mediacount?":
"""
SELECT 
    m.title,
    a.mediacount,
    a.colorcount
FROM artifact_media a
JOIN artifact_metadata m
ON a.objectid = m.id
WHERE a.colorcount IS NOT NULL
AND a.mediacount IS NOT NULL
AND a.colorcount > a.mediacount
""",

"9. List all artifacts created between 1500 and 1600":
"SELECT * FROM artifact_media WHERE datebegin >= 1500 AND dateend <= 1600",

"10. How many artifacts have no media files?":
"""
SELECT COUNT(*) AS no_media_artifacts
FROM artifact_media
WHERE mediacount = 0
OR mediacount IS NULL
""",

# ───── artifact_colors ─────
"11. What are all the distinct hues used in the dataset?":
"SELECT DISTINCT hue FROM artifact_colors",

"12. What are the top 5 most used colors by frequency?":
"SELECT color, COUNT(*) AS frequency FROM artifact_colors GROUP BY color ORDER BY frequency DESC LIMIT 5",

"13. What is the average coverage percentage for each hue?":
"SELECT hue, AVG(percent) AS avg_coverage FROM artifact_colors GROUP BY hue",

"14. List all colors used for a given artifact ID.":
"""
SELECT 
    color,
    hue,
    percent
FROM artifact_colors
WHERE objectid = {}
ORDER BY percent DESC
""",

"15. What is the total number of color entries in the dataset?":
"SELECT COUNT(*) AS total_rows FROM artifact_colors",

# ───── Join Queries ─────
"16. List artifact titles and hues for all artifacts belonging to the Byzantine culture":
"""SELECT m.title, c.hue
   FROM artifact_metadata m
   JOIN artifact_colors c ON m.id = c.objectid
   WHERE LOWER(m.culture) LIKE '%byzantine%'""",

"17. List each artifact title with its associated hues.":
"""SELECT m.title, c.hue
   FROM artifact_metadata m
   JOIN artifact_colors c ON m.id = c.objectid""",

"18. Get artifact titles, cultures, and media ranks where the period is not null":
"""SELECT m.title, m.culture, a.rank
   FROM artifact_metadata m
   JOIN artifact_media a ON m.id = a.objectid
   WHERE m.period IS NOT NULL""",

"19. Find artifact titles ranked in the top 10 that include the color hue 'Grey'":
"""SELECT DISTINCT m.title
   FROM artifact_metadata m
   JOIN artifact_colors c ON m.id = c.objectid
   WHERE c.hue = 'Grey'
   LIMIT 10""",

"20. How many artifacts exist per classification, and what is the average media count for each?":
"""SELECT m.classification,
          COUNT(*) AS total_artifacts,
          AVG(a.mediacount) AS avg_media
   FROM artifact_metadata m
   JOIN artifact_media a ON m.id = a.objectid
   GROUP BY m.classification""",

# ───── Additional Learner Queries ─────
"21. Artifacts per Century":
"SELECT century, COUNT(*) AS total_artifacts FROM artifact_metadata GROUP BY century ORDER BY total_artifacts DESC",

"22. Top 10 Departments":
"SELECT department, COUNT(*) AS total FROM artifact_metadata GROUP BY department ORDER BY total DESC LIMIT 10",

"23. Most Used Mediums":
"SELECT medium, COUNT(*) AS total FROM artifact_metadata GROUP BY medium ORDER BY total DESC LIMIT 10",

"24. Missing Culture Count":
"SELECT COUNT(*) AS missing_culture_count FROM artifact_metadata WHERE culture IS NULL",

"25. Total Artifacts Collected":
"SELECT COUNT(*) AS total_artifacts FROM artifact_metadata"
}