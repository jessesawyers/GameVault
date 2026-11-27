# AI Usage

I used ChatGPT and Codex as development assistants while building GameVault for my IS 4010 final project. I chose the project direction and features, set up the local environment and GitHub repository, and direct the work in sections. I manage commits and pushes and decide when to move to the next step.

ChatGPT helped with brainstorming, feature planning, architecture, and setup guidance. Codex helped write the game models, validation, JSON storage, library operations, argparse commands, and Rich table output. It also helped write automated tests and maintain the documentation. I requested simple, readable code, a concise user guide, and development in reviewable sections.

Testing covers invalid inputs, duplicate games, safe edits, persistent IDs, corrupted files, failed saves, and command workflows. During storage review, encoding failures and temporary-file cleanup were identified as cases needing clearer error handling and were addressed. The current suite passes 128 test cases. Statistics, recommendations, and an interactive menu are still to be developed.

I also proposed importing launcher playtime and chose to add a local Steam import to the plan after discussing feasibility with AI. Epic and Xbox will keep manual entry, with imports left as future ideas. Working in small sections lets me ask questions and check behavior as the project grows.

I supplied my game list and requested decimal ratings and a separate “Not recorded” playtime value. Codex adapted validation and display, tested the changes, and imported the supplied data into the local library without adding it to Git.
