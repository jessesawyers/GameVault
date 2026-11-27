# AI Usage

I used ChatGPT and Codex as development assistants while building GameVault for my IS 4010 final project. I chose the project direction and features, set up the local environment and GitHub repository, and direct the work in sections. I manage commits and pushes and decide when to move to the next step.

ChatGPT helped with brainstorming, feature planning, architecture, and setup guidance. Codex helped write the game models, validation, JSON storage, library operations, argparse commands, Rich output, statistics, game recommendations, and interactive menu. It also helped write automated tests and maintain the documentation. I requested simple code, a concise user guide, and development in reviewable sections. After testing the menu, I requested less status clutter and easier filters; Codex added numbered choices and broad genre categories with a keyword-search option, preserving my original genre descriptions. I later chose to remove completion tracking entirely; Codex updated recommendations and kept older library files compatible.

Testing covers invalid inputs, duplicates, safe edits, persistent IDs, corrupted files, failed saves, command and menu workflows, statistics with missing values, and recommendation filtering. During storage review, encoding failures and temporary-file cleanup were identified as cases needing clearer error handling and were addressed. The current suite passes 179 test cases. Final CI setup and submission checks remain.

I considered launcher playtime imports with AI, then chose to keep games and playtime manually entered. Working in small sections lets me ask questions and check behavior as the project grows.

I supplied my game list and requested decimal ratings and a separate “Not recorded” playtime value. Codex adapted validation and display, tested the changes, and imported the supplied data into the local library without adding it to Git.
