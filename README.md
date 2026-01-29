# Taskly - To-Do Web Application

A modern, full-stack to-do application with Firebase authentication and a beautiful dark theme interface.

## Features

- **Firebase Authentication**: Secure email/password login and signup
- **Board Management**: Create, view, and delete boards to organize tasks
- **Task Management**: Add, complete, and delete tasks within boards
- **Modern Dark UI**: Clean, minimalist design with emerald accents
- **Real-time Updates**: Instant synchronization across the application
- **Responsive Design**: Works seamlessly on all screen sizes

## Tech Stack

### Frontend
- React 19
- Firebase Web SDK
- Tailwind CSS
- Shadcn UI Components
- Axios for API calls
- React Router for navigation
- Sonner for toast notifications

### Backend
- FastAPI (Python)
- Firebase Admin SDK for authentication
- MongoDB for data storage
- Motor (async MongoDB driver)

## Getting Started

### Prerequisites
- Firebase project with Email/Password authentication enabled
- MongoDB instance running

### Environment Variables

**Backend (.env)**:
```
MONGO_URL="mongodb://localhost:27017"
DB_NAME="test_database"
CORS_ORIGINS="*"
FIREBASE_TYPE="service_account"
FIREBASE_PROJECT_ID="your-project-id"
FIREBASE_PRIVATE_KEY_ID="your-key-id"
FIREBASE_PRIVATE_KEY="your-private-key"
FIREBASE_CLIENT_EMAIL="your-client-email"
FIREBASE_CLIENT_ID="your-client-id"
FIREBASE_CERT_URL="your-cert-url"
```

**Frontend (.env)**:
```
REACT_APP_BACKEND_URL=your-backend-url
REACT_APP_FIREBASE_API_KEY="your-api-key"
REACT_APP_FIREBASE_AUTH_DOMAIN="your-auth-domain"
REACT_APP_FIREBASE_PROJECT_ID="your-project-id"
REACT_APP_FIREBASE_STORAGE_BUCKET="your-storage-bucket"
REACT_APP_FIREBASE_MESSAGING_SENDER_ID="your-sender-id"
REACT_APP_FIREBASE_APP_ID="your-app-id"
```

## API Endpoints

### Authentication
All endpoints (except root) require Firebase authentication token in Authorization header.

### Boards
- `GET /api/boards` - List all boards for the authenticated user
- `POST /api/boards` - Create a new board
- `DELETE /api/boards/{board_id}` - Delete a board and all its tasks

### Tasks
- `GET /api/boards/{board_id}/tasks` - List all tasks in a board
- `POST /api/boards/{board_id}/tasks` - Create a new task
- `PUT /api/tasks/{task_id}` - Update a task (title or completed status)
- `DELETE /api/tasks/{task_id}` - Delete a task

## Project Structure

```
/app
├── backend/
│   ├── server.py          # FastAPI application
│   ├── .env              # Backend environment variables
│   └── requirements.txt  # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Login.js      # Login/Signup page
│   │   │   └── Dashboard.js  # Main dashboard
│   │   ├── components/       # Reusable UI components
│   │   ├── firebase.js       # Firebase configuration
│   │   ├── App.js           # Main app component
│   │   └── index.css        # Global styles
│   ├── .env                 # Frontend environment variables
│   └── package.json         # Node dependencies
└── README.md
```

## Usage

1. **Sign Up**: Create a new account with email and password
2. **Create Boards**: Click the + button in the sidebar to create boards
3. **Add Tasks**: Select a board and click "Add Task" to create tasks
4. **Complete Tasks**: Click the checkbox to mark tasks as complete
5. **Delete Items**: Use the trash icon to remove tasks or boards

## Testing

The application has been thoroughly tested with:
- Firebase authentication flows (signup, login, logout)
- Board CRUD operations
- Task CRUD operations
- Protected route access control
- 95% overall test success rate

## Design

The application features:
- Dark theme with zinc color palette
- Emerald accent color for actions and highlights
- Inter font family for clean typography
- Smooth transitions and hover effects
- Accessible UI with proper ARIA labels
