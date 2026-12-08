# Nolentra

Nolentra is a repository intelligence platform in development for developers who need to understand unfamiliar GitHub repositories. The goal is to let a team ask a question like “Where does this application check workspace membership?” and get an explanation that points to the relevant files and lines at a specific commit.

## Project status

The first implementation supports registration, sign-in, session renewal and logout, workspace creation, and workspace-scoped repository metadata reads. A separate interactive sample demonstrates the intended repository Q&A experience with synthetic data. Live GitHub installation, repository indexing, and model inference are upcoming milestones.

Run the web app, API, and database with the [local development instructions](docs/operations/local.md). See the [architecture](ARCHITECTURE.md), [decision register](DECISIONS.md), and [delivery tasks](TASKS.md).

## Planned workflow

1. **Connect a repository.** A workspace owner installs the Nolentra GitHub App and selects which repositories the workspace can access.
2. **Index a revision.** Nolentra reads files at a specific commit and records their paths, symbols, and relationships. Indexing treats repository content as data and never executes it.
3. **Explore the code.** Team members search the index or ask questions. Answers cite source locations and identify gaps when the available code cannot support a conclusion.

The AI design supports both external model APIs and self-hosted models. Workspace permissions govern which source material a user can retrieve, and data-handling policies govern which providers may process it.

## License

Copyright © 2026 Rahim Baloch. All rights reserved. Nolentra is proprietary. See the [license](LICENSE) for terms covering use, modification, and distribution.
