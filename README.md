# Full-Stack Data Product: CRM API & Predictive Lead Status

This project is a simple but effective Mini-CRM (Customer Relationship Management) application designed for managing leads. It features a React/TypeScript frontend and a Python/FastAPI backend, allowing users to create, view, and search for leads. It also serves as a robust foundation for a scalable Data Product by demonstrating the integration of predictive Machine Learning models (TensorFlow/PyTorch examples).

![Lead Mini-CRM Demo](demo.gif) 

## Project Structure

The project is organized into two main directories: `backend` and `frontend`.

### `backend/`
Contains the FastAPI application, structured to separate concerns:
- `app/main.py`: The main application file defining API endpoints.
- `app/crud.py`: Contains functions for database Create and Read operations.
- `app/models.py`: Defines the SQLAlchemy database models (the tables).
- `app/schemas.py`: Defines the Pydantic data validation schemas used for API requests and responses.
- `app/database.py`: Handles the database connection and session management.

- `ml/predictStatus_tf.py`: Trains a simple feed-forward neural network using TensorFlow/Keras.
- `ml/predictStatus_torch.py`: Trains a more advanced LSTM with an Attention Layer using PyTorch.

### `frontend/`
Contains the React (Vite) application, keeping the structure minimal:
- `src/App.tsx`: The main React component containing the entire UI and application logic.
- `src/types.ts`: Defines TypeScript types and Zod validation schemas for the frontend.
- `src/main.tsx`: The entry point for the React application.

## Features

- **Create and Read** leads and their primary contacts.
- **Search** for leads by name or domain in real-time.
- **Email Validation** on both frontend (Zod) and backend (Pydantic).
- **RESTful API** with interactive documentation via Swagger UI.
- **ML model scripts** included for offline experiments

## Tech‑Stack

- **Data Platform / API:** Python, FastAPI (for High Performance), SQLAlchemy, Pydantic
- **ML Frameworks:** TensorFlow (Keras), PyTorch, scikit-learn
- **Frontend:** TypeScript, React, Vite, TanStack Query, Zod
- **MLOps / Deployment:** Docker, Docker Compose (for Reproducibility)
- **Database:** SQLite

## Quickstart with Docker Compose

Alternatively to the local setup, you can start the entire project using Docker Compose. Make sure you have [Docker](https://www.docker.com/) and [Docker Compose](https://docs.docker.com/compose/) installed.

1. In the project root directory, run:
    ```powershell
    docker-compose up --build
    ```
2. The backend API will be available at http://localhost:8000, and the frontend at http://localhost:5173.

The configuration can be found in the `docker-compose.yml` file. The containers build the backend (FastAPI) and frontend (Vite/React) and mount the source code as a volume, so changes are applied immediately.

---

## Backend Setup

1.  **Navigate to the root directory.**
2.  **Create a virtual environment:**
    ```bash
    python -m venv .venv
    ```
3.  **Activate the virtual environment:**
    -   Windows (PowerShell):
        ```powershell
        # If you get an error, first run: Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
        .venv\Scripts\Activate.ps1
        ```
    -   macOS/Linux:
        ```bash
        source .venv/bin/activate
        ```
4.  **Install dependencies:**
    ```bash
    pip install -r backend/requirements.txt
    ```

## Frontend Setup

1.  **Navigate to the `frontend` directory:**
    ```bash
    cd frontend
    ```
2.  **Install dependencies:**
    ```bash
    npm install
    ```

## Running the Application

1.  **Start the Backend Server:**
    -   Make sure your virtual environment is activated.
    -   Navigate to the `backend` directory:
        ```bash
        cd backend
        ```
    -   Run the server:
        ```bash
        uvicorn app.main:app --reload
        ```
    -   The API will be available at `http://127.0.0.1:8000`.
    -   You can access the interactive API documentation (Swagger UI) at `http://127.0.0.1:8000/docs`.

2.  **Start the Frontend Development Server:**
    -   Open a new terminal so that the backend and frontend can run in parallel.
    -   Navigate to the `frontend` directory.
    -   Run:
        ```bash
        npm run dev
        ```
    -   The application will then be available at `http://localhost:5173`.

## API Overview

The following are the main endpoints provided by the backend API. For detailed information, please refer to the interactive Swagger UI documentation, which is available at `http://127.0.0.1:8000/docs` when the backend server is running.

| Method | Endpoint                         | Description                                                  |
|--------|----------------------------------|--------------------------------------------------------------|
| `POST` | `/leads/`                        | Creates a new lead.                                          |
| `GET`  | `/leads/`                        | Retrieves a list of leads with optional search and status filters. |
| `POST` | `/leads/{lead_id}/status`        | Updates the status of a specific lead.                       |

## Decisions & Trade-offs

-   **SQLite:** Used for simplicity and speed of setup, as recommended. The constraint for a single primary email per contact is handled via an SQLAlchemy event listener, as partial unique constraints are not supported. **Note:** This application-level approach is pragmatic for SQLite but is not immune to race conditions under high concurrent loads; a database-level constraint (like in PostgreSQL) would be preferable in a production environment.
-   **Configuration:** The backend database URL is hardcoded in `database.py`. The frontend API URL is configured via a `VITE_API_URL` environment variable (falling back to a local default), which is a step up from hardcoding but would ideally be managed alongside other configurations. For a production environment, these should be managed via `.env` files.
-   **No API Security:** The API is completely open and does not implement any authentication or authorization. This was explicitly out of scope but is a critical requirement for any production-ready application.
-   **No Automated Tests:** To keep the scope focused on the core requirements, no unit or integration tests were implemented. For a production application, a robust test suite using `pytest` for the backend and `Vitest`/`React Testing Library` for the frontend would be essential to ensure reliability and prevent regressions.
-   **Missing Frontend Pagination UI:** The backend API supports `offset`/`limit` pagination, but the frontend does not have any UI controls (e.g., "Next Page" buttons) to navigate through pages. It currently only displays the first page of results.
-   **Ignoring Database Files:** The `test.db` file (as well as other environment-specific files like `.venv/`) is excluded from version control via `.gitignore`. This follows best practices for real projects to prevent committing test data and local configuration.
-   **Minimal Error Handling:** Zod validation errors and API errors are displayed as raw text/JSON. For a better user experience, these should be presented as user-friendly toast notifications or inline messages. This was omitted to avoid adding another UI library and keep the solution minimal.
-   **Single Frontend Component:** The entire UI is in `App.tsx` to keep the solution minimal and focused, as requested.
-   **No State Management Library (besides TanStack Query):** For a simple form like this, local component state (`useState`) is sufficient and avoids unnecessary complexity. TanStack Query was preferred over SWR due to its more feature-rich ecosystem, including the dedicated mutation handling which was a good fit for this project's requirements.
-   **Minimal Styling:** Used CSS Modules for simplicity, avoiding the need for a larger design system or CSS-in-JS library.
-   **Debounced Search:** To optimize performance and reduce unnecessary API calls, the search input is debounced. Requests are only sent after the user has stopped typing for 500ms.
-   **Model Inclusion:** The predictive model scripts (`ml/`) are included as *examples* but are **not yet integrated** into the active `app.main:app` API endpoints.

### Potential Future Improvements
- **Full CRUD Functionality:** Add the ability to edit and delete leads from the frontend.
- **Full Pagination UI:** Implement "Next"/"Previous" buttons on the frontend to navigate through all contacts.
- **Environment Variables:** Move hardcoded values like the API URL and database connection string to `.env` files for better configuration management.
- **User Authentication:** Secure the API with a token-based authentication system (e.g., JWT).
- **User-Friendly Notifications:** Replace raw error messages with a toast notification library for a better user experience.
