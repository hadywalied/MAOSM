# MAOSM Dashboard

This is the Next.js-based user interface for the MAOSM (Multi-Agent Orchestrator with Semantic Memory) project.

## Purpose

The dashboard provides a user-friendly way to interact with the MAOSM orchestrator. It allows you to:

-   Create new plans with goals, constraints, and working directories.
-   View all existing plans and their current status (`pending`, `running`, `completed`, `failed`).
-   Manually control the execution of a plan with **Start** and **Pause** buttons.
-   Inspect the tasks within a plan.
-   Add, edit, and delete tasks to refine the plan before or during execution.
-   View the detailed logs and outputs of each task.

## Getting Started

The dashboard is designed to be run in conjunction with the main MAOSM backend server.

1.  **Run the Backend**:
    From the project root, start the FastAPI server:
    ```bash
    make server
    ```

2.  **Run the Dashboard**:
    From the project root, run the dashboard development server:
    ```bash
    make dashboard
    ```

    The dashboard will be available at [http://localhost:3000](http://localhost:3000).

## Tech Stack

-   [Next.js](https://nextjs.org/) (App Router)
-   [React](https://react.dev/)
-   [TypeScript](https://www.typescriptlang.org/)
-   [Tailwind CSS](https://tailwindcss.com/)
-   [shadcn/ui](https://ui.shadcn.com/) for components

## API Communication

The dashboard communicates with the FastAPI backend (running on `http://localhost:8000` by default). All API calls are routed through the Next.js server to avoid CORS issues and to keep the API endpoint configuration in one place.