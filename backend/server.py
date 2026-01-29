from fastapi import FastAPI, APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime, timezone
import firebase_admin
from firebase_admin import credentials, auth

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Initialize Firebase Admin
try:
    firebase_admin.get_app()
except ValueError:
    # Initialize only if not already initialized
    cred = credentials.Certificate({
        "type": os.environ.get('FIREBASE_TYPE', 'service_account'),
        "project_id": os.environ.get('FIREBASE_PROJECT_ID', ''),
        "private_key_id": os.environ.get('FIREBASE_PRIVATE_KEY_ID', ''),
        "private_key": os.environ.get('FIREBASE_PRIVATE_KEY', '').replace('\\n', '\n'),
        "client_email": os.environ.get('FIREBASE_CLIENT_EMAIL', ''),
        "client_id": os.environ.get('FIREBASE_CLIENT_ID', ''),
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token",
        "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
        "client_x509_cert_url": os.environ.get('FIREBASE_CERT_URL', '')
    })
    firebase_admin.initialize_app(cred)

# Create the main app
app = FastAPI()
api_router = APIRouter(prefix="/api")
security = HTTPBearer()

# Models
class Board(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_uid: str
    name: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class BoardCreate(BaseModel):
    name: str

class Task(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    board_id: str
    user_uid: str
    title: str
    completed: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class TaskCreate(BaseModel):
    title: str

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    completed: Optional[bool] = None

# Authentication dependency
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        decoded_token = auth.verify_id_token(credentials.credentials)
        return decoded_token
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Invalid authentication: {str(e)}")

# Routes
@api_router.get("/")
async def root():
    return {"message": "Taskly API"}

# Board endpoints
@api_router.get("/boards", response_model=List[Board])
async def get_boards(user: dict = Depends(get_current_user)):
    boards = await db.boards.find({"user_uid": user['uid']}, {"_id": 0}).to_list(1000)
    for board in boards:
        if isinstance(board.get('created_at'), str):
            board['created_at'] = datetime.fromisoformat(board['created_at'])
    return boards

@api_router.post("/boards", response_model=Board)
async def create_board(board_data: BoardCreate, user: dict = Depends(get_current_user)):
    board = Board(user_uid=user['uid'], name=board_data.name)
    doc = board.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await db.boards.insert_one(doc)
    return board

@api_router.delete("/boards/{board_id}")
async def delete_board(board_id: str, user: dict = Depends(get_current_user)):
    result = await db.boards.delete_one({"id": board_id, "user_uid": user['uid']})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Board not found")
    # Also delete all tasks in this board
    await db.tasks.delete_many({"board_id": board_id, "user_uid": user['uid']})
    return {"message": "Board deleted"}

# Task endpoints
@api_router.get("/boards/{board_id}/tasks", response_model=List[Task])
async def get_tasks(board_id: str, user: dict = Depends(get_current_user)):
    # Verify board belongs to user
    board = await db.boards.find_one({"id": board_id, "user_uid": user['uid']}, {"_id": 0})
    if not board:
        raise HTTPException(status_code=404, detail="Board not found")
    
    tasks = await db.tasks.find({"board_id": board_id, "user_uid": user['uid']}, {"_id": 0}).to_list(1000)
    for task in tasks:
        if isinstance(task.get('created_at'), str):
            task['created_at'] = datetime.fromisoformat(task['created_at'])
    return tasks

@api_router.post("/boards/{board_id}/tasks", response_model=Task)
async def create_task(board_id: str, task_data: TaskCreate, user: dict = Depends(get_current_user)):
    # Verify board belongs to user
    board = await db.boards.find_one({"id": board_id, "user_uid": user['uid']}, {"_id": 0})
    if not board:
        raise HTTPException(status_code=404, detail="Board not found")
    
    task = Task(board_id=board_id, user_uid=user['uid'], title=task_data.title)
    doc = task.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await db.tasks.insert_one(doc)
    return task

@api_router.put("/tasks/{task_id}", response_model=Task)
async def update_task(task_id: str, task_update: TaskUpdate, user: dict = Depends(get_current_user)):
    task = await db.tasks.find_one({"id": task_id, "user_uid": user['uid']}, {"_id": 0})
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    update_data = {k: v for k, v in task_update.model_dump().items() if v is not None}
    if update_data:
        await db.tasks.update_one({"id": task_id}, {"$set": update_data})
    
    updated_task = await db.tasks.find_one({"id": task_id}, {"_id": 0})
    if isinstance(updated_task.get('created_at'), str):
        updated_task['created_at'] = datetime.fromisoformat(updated_task['created_at'])
    return Task(**updated_task)

@api_router.delete("/tasks/{task_id}")
async def delete_task(task_id: str, user: dict = Depends(get_current_user)):
    result = await db.tasks.delete_one({"id": task_id, "user_uid": user['uid']})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"message": "Task deleted"}

# Include router
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()