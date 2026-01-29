import { useState, useEffect } from 'react';
import axios from 'axios';
import { auth } from '../firebase';
import { signOut } from 'firebase/auth';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog';
import { CheckSquare, Plus, LogOut, Trash2, Check } from 'lucide-react';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const Dashboard = ({ user }) => {
  const [boards, setBoards] = useState([]);
  const [selectedBoard, setSelectedBoard] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [newBoardName, setNewBoardName] = useState('');
  const [newTaskTitle, setNewTaskTitle] = useState('');
  const [loading, setLoading] = useState(true);
  const [openBoardDialog, setOpenBoardDialog] = useState(false);
  const [openTaskDialog, setOpenTaskDialog] = useState(false);

  const getAuthHeader = async () => {
    const token = await user.getIdToken();
    return { Authorization: `Bearer ${token}` };
  };

  const fetchBoards = async () => {
    try {
      const headers = await getAuthHeader();
      const response = await axios.get(`${API}/boards`, { headers });
      setBoards(response.data);
      if (response.data.length > 0 && !selectedBoard) {
        setSelectedBoard(response.data[0]);
      }
    } catch (error) {
      toast.error('Failed to fetch boards');
    } finally {
      setLoading(false);
    }
  };

  const fetchTasks = async (boardId) => {
    try {
      const headers = await getAuthHeader();
      const response = await axios.get(`${API}/boards/${boardId}/tasks`, { headers });
      setTasks(response.data);
    } catch (error) {
      toast.error('Failed to fetch tasks');
    }
  };

  useEffect(() => {
    fetchBoards();
  }, []);

  useEffect(() => {
    if (selectedBoard) {
      fetchTasks(selectedBoard.id);
    }
  }, [selectedBoard]);

  const createBoard = async () => {
    if (!newBoardName.trim()) return;
    try {
      const headers = await getAuthHeader();
      const response = await axios.post(`${API}/boards`, { name: newBoardName }, { headers });
      setBoards([...boards, response.data]);
      setNewBoardName('');
      setOpenBoardDialog(false);
      toast.success('Board created!');
    } catch (error) {
      toast.error('Failed to create board');
    }
  };

  const deleteBoard = async (boardId) => {
    try {
      const headers = await getAuthHeader();
      await axios.delete(`${API}/boards/${boardId}`, { headers });
      const newBoards = boards.filter(b => b.id !== boardId);
      setBoards(newBoards);
      if (selectedBoard?.id === boardId) {
        setSelectedBoard(newBoards[0] || null);
        setTasks([]);
      }
      toast.success('Board deleted!');
    } catch (error) {
      toast.error('Failed to delete board');
    }
  };

  const createTask = async () => {
    if (!newTaskTitle.trim() || !selectedBoard) return;
    try {
      const headers = await getAuthHeader();
      const response = await axios.post(`${API}/boards/${selectedBoard.id}/tasks`, { title: newTaskTitle }, { headers });
      setTasks([...tasks, response.data]);
      setNewTaskTitle('');
      setOpenTaskDialog(false);
      toast.success('Task created!');
    } catch (error) {
      toast.error('Failed to create task');
    }
  };

  const toggleTaskComplete = async (task) => {
    try {
      const headers = await getAuthHeader();
      const response = await axios.put(`${API}/tasks/${task.id}`, { completed: !task.completed }, { headers });
      setTasks(tasks.map(t => t.id === task.id ? response.data : t));
    } catch (error) {
      toast.error('Failed to update task');
    }
  };

  const deleteTask = async (taskId) => {
    try {
      const headers = await getAuthHeader();
      await axios.delete(`${API}/tasks/${taskId}`, { headers });
      setTasks(tasks.filter(t => t.id !== taskId));
      toast.success('Task deleted!');
    } catch (error) {
      toast.error('Failed to delete task');
    }
  };

  const handleLogout = async () => {
    try {
      await signOut(auth);
      toast.success('Logged out successfully');
    } catch (error) {
      toast.error('Failed to logout');
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-zinc-950">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-emerald-500"></div>
      </div>
    );
  }

  return (
    <div className="flex h-screen bg-zinc-950 text-white" data-testid="dashboard">
      {/* Sidebar */}
      <div className="w-64 bg-zinc-900 border-r border-zinc-800 flex flex-col">
        <div className="p-6 border-b border-zinc-800">
          <div className="flex items-center gap-3 mb-6">
            <div className="bg-emerald-500/10 p-2 rounded-lg">
              <CheckSquare className="h-6 w-6 text-emerald-500" />
            </div>
            <h1 className="text-xl font-bold">Taskly</h1>
          </div>
          <Button
            onClick={handleLogout}
            data-testid="logout-btn"
            variant="outline"
            className="w-full border-zinc-700 hover:bg-zinc-800 text-zinc-300"
          >
            <LogOut className="h-4 w-4 mr-2" />
            Logout
          </Button>
        </div>

        <div className="flex-1 overflow-y-auto p-4">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-sm font-semibold text-zinc-400 uppercase">Boards</h2>
            <Dialog open={openBoardDialog} onOpenChange={setOpenBoardDialog}>
              <DialogTrigger asChild>
                <Button
                  size="sm"
                  data-testid="create-board-btn"
                  className="h-7 w-7 p-0 bg-emerald-500/10 hover:bg-emerald-500/20 text-emerald-500"
                >
                  <Plus className="h-4 w-4" />
                </Button>
              </DialogTrigger>
              <DialogContent className="bg-zinc-900 border-zinc-800 text-white">
                <DialogHeader>
                  <DialogTitle>Create New Board</DialogTitle>
                </DialogHeader>
                <div className="space-y-4 mt-4" id="board-dialog-desc">
                  <Input
                    placeholder="Board name"
                    value={newBoardName}
                    onChange={(e) => setNewBoardName(e.target.value)}
                    onKeyPress={(e) => e.key === 'Enter' && createBoard()}
                    data-testid="board-name-input"
                    className="bg-zinc-800 border-zinc-700 text-white"
                    aria-describedby="board-dialog-desc"
                  />
                  <Button
                    onClick={createBoard}
                    data-testid="board-submit-btn"
                    className="w-full bg-emerald-500 hover:bg-emerald-600"
                  >
                    Create Board
                  </Button>
                </div>
              </DialogContent>
            </Dialog>
          </div>

          <div className="space-y-2" data-testid="boards-list">
            {boards.map((board) => (
              <div
                key={board.id}
                data-testid={`board-item-${board.id}`}
                className={`flex items-center justify-between p-3 rounded-lg cursor-pointer transition-colors ${
                  selectedBoard?.id === board.id
                    ? 'bg-emerald-500/20 border border-emerald-500/30'
                    : 'hover:bg-zinc-800 border border-transparent'
                }`}
                onClick={() => setSelectedBoard(board)}
              >
                <span className="text-sm font-medium truncate">{board.name}</span>
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    deleteBoard(board.id);
                  }}
                  data-testid={`delete-board-btn-${board.id}`}
                  className="text-zinc-500 hover:text-red-500 transition-colors"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="flex-1 flex flex-col">
        <div className="border-b border-zinc-800 p-6">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-2xl font-bold" data-testid="board-title">
                {selectedBoard ? selectedBoard.name : 'Select a board'}
              </h2>
              <p className="text-zinc-400 text-sm mt-1">
                {tasks.length} {tasks.length === 1 ? 'task' : 'tasks'}
              </p>
            </div>
            {selectedBoard && (
              <Dialog open={openTaskDialog} onOpenChange={setOpenTaskDialog}>
                <DialogTrigger asChild>
                  <Button
                    data-testid="create-task-btn"
                    className="bg-emerald-500 hover:bg-emerald-600"
                  >
                    <Plus className="h-4 w-4 mr-2" />
                    Add Task
                  </Button>
                </DialogTrigger>
                <DialogContent className="bg-zinc-900 border-zinc-800 text-white">
                  <DialogHeader>
                    <DialogTitle>Create New Task</DialogTitle>
                  </DialogHeader>
                  <div className="space-y-4 mt-4" id="task-dialog-desc">
                    <Input
                      placeholder="Task title"
                      value={newTaskTitle}
                      onChange={(e) => setNewTaskTitle(e.target.value)}
                      onKeyPress={(e) => e.key === 'Enter' && createTask()}
                      data-testid="task-title-input"
                      className="bg-zinc-800 border-zinc-700 text-white"
                      aria-describedby="task-dialog-desc"
                    />
                    <Button
                      onClick={createTask}
                      data-testid="task-submit-btn"
                      className="w-full bg-emerald-500 hover:bg-emerald-600"
                    >
                      Create Task
                    </Button>
                  </div>
                </DialogContent>
              </Dialog>
            )}
          </div>
        </div>

        <div className="flex-1 overflow-y-auto p-6">
          {!selectedBoard ? (
            <div className="flex flex-col items-center justify-center h-full text-zinc-500">
              <CheckSquare className="h-16 w-16 mb-4 opacity-20" />
              <p>Select a board to view tasks</p>
            </div>
          ) : tasks.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-full text-zinc-500">
              <CheckSquare className="h-16 w-16 mb-4 opacity-20" />
              <p>No tasks yet. Create your first task!</p>
            </div>
          ) : (
            <div className="grid gap-3 max-w-2xl" data-testid="tasks-list">
              {tasks.map((task) => (
                <div
                  key={task.id}
                  data-testid={`task-item-${task.id}`}
                  className="flex items-center gap-4 p-4 bg-zinc-900 border border-zinc-800 rounded-lg hover:border-zinc-700 transition-colors"
                >
                  <button
                    onClick={() => toggleTaskComplete(task)}
                    data-testid={`task-complete-btn-${task.id}`}
                    className={`flex-shrink-0 w-6 h-6 rounded border-2 flex items-center justify-center transition-colors ${
                      task.completed
                        ? 'bg-emerald-500 border-emerald-500'
                        : 'border-zinc-600 hover:border-emerald-500'
                    }`}
                  >
                    {task.completed && <Check className="h-4 w-4 text-white" />}
                  </button>
                  <span
                    className={`flex-1 ${
                      task.completed ? 'line-through text-zinc-500' : 'text-white'
                    }`}
                    data-testid={`task-title-${task.id}`}
                  >
                    {task.title}
                  </span>
                  <button
                    onClick={() => deleteTask(task.id)}
                    data-testid={`delete-task-btn-${task.id}`}
                    className="text-zinc-500 hover:text-red-500 transition-colors"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Dashboard;