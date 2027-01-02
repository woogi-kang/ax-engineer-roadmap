(node scripts/practice-check.mjs > /tmp/o/practice.txt 2>&1) &
node scripts/all.cjs w320 & node scripts/all.cjs w390 & wait
node scripts/all.cjs pc & node scripts/all.cjs dark & wait
node scripts/decks.cjs
