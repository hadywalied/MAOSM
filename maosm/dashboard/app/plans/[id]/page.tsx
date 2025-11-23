'use client';

import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { use, useState } from 'react';
import Link from 'next/link';
import {
    ArrowLeft,
    CheckCircle2,
    XCircle,
    Clock,
    Activity,
    AlertTriangle,
    FolderKanban,
    Play,
    Pause,
    Plus,
    Trash2,
    Edit2,
    Save,
    X,
    GripVertical,
    StopCircle,
    FolderOpen,
    ChevronDown,
    ChevronUp
} from 'lucide-react';
import { DragDropContext, Droppable, Draggable } from '@hello-pangea/dnd';

const statusConfig = {
    created: { label: 'Created', color: 'bg-gray-500/10 text-gray-400 border-gray-500/20', icon: Clock },
    pending: { label: 'Pending', color: 'bg-gray-500/10 text-gray-400 border-gray-500/20', icon: Clock },
    running: { label: 'Running', color: 'bg-blue-500/10 text-blue-400 border-blue-500/20', icon: Activity },
    paused: { label: 'Paused', color: 'bg-yellow-500/10 text-yellow-400 border-yellow-500/20', icon: Pause },
    in_progress: { label: 'In Progress', color: 'bg-blue-500/10 text-blue-400 border-blue-500/20', icon: Activity },
    completed: { label: 'Completed', color: 'bg-green-500/10 text-green-400 border-green-500/20', icon: CheckCircle2 },
    failed: { label: 'Failed', color: 'bg-red-500/10 text-red-400 border-red-500/20', icon: XCircle },
    dlq: { label: 'DLQ', color: 'bg-yellow-500/10 text-yellow-400 border-yellow-500/20', icon: AlertTriangle },
};

export default function PlanDetailPage({ params }: { params: Promise<{ id: string }> }) {
    const resolvedParams = use(params);
    const planId = resolvedParams.id;
    const queryClient = useQueryClient();
    const [isAddingTask, setIsAddingTask] = useState(false);
    const [newTaskTitle, setNewTaskTitle] = useState('');
    const [editingTaskId, setEditingTaskId] = useState<string | null>(null);
    const [editForm, setEditForm] = useState<{ title: string; description: string }>({ title: '', description: '' });
    const [isChangingDirectory, setIsChangingDirectory] = useState(false);
    const [newDirectory, setNewDirectory] = useState('');
    const [directoryError, setDirectoryError] = useState<string | null>(null);

    const { data: plan, isLoading: planLoading } = useQuery({
        queryKey: ['plan', planId],
        queryFn: () => api.getPlan(planId),
    });

    const { data: allTasks } = useQuery({
        queryKey: ['tasks'],
        queryFn: () => api.getTasks(),
    });

    const startPlanMutation = useMutation({
        mutationFn: () => api.startPlan(planId),
        onSuccess: () => queryClient.invalidateQueries({ queryKey: ['plan', planId] }),
    });

    const pausePlanMutation = useMutation({
        mutationFn: () => api.pausePlan(planId),
        onSuccess: () => queryClient.invalidateQueries({ queryKey: ['plan', planId] }),
    });

    const stopPlanMutation = useMutation({
        mutationFn: async () => {
            const response = await fetch(`http://localhost:8000/plans/${planId}/stop`, {
                method: 'POST',
            });
            if (!response.ok) throw new Error('Failed to stop plan');
            return response.json();
        },
        onSuccess: (data) => {
            queryClient.invalidateQueries({ queryKey: ['plan', planId] });
            queryClient.invalidateQueries({ queryKey: ['tasks'] });
            alert(`Stopped ${data.tasks_stopped} tasks`);
        },
    });

    const changeDirectoryMutation = useMutation({
        mutationFn: async (directory: string) => {
            const response = await fetch(`http://localhost:8000/plans/${planId}/working-directory?new_directory=${encodeURIComponent(directory)}`, {
                method: 'PUT',
            });
            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.detail || 'Failed to change directory');
            }
            return response.json();
        },
        onSuccess: (data) => {
            queryClient.invalidateQueries({ queryKey: ['plan', planId] });
            queryClient.invalidateQueries({ queryKey: ['tasks'] });
            setIsChangingDirectory(false);
            setNewDirectory('');
            setDirectoryError(null);
            alert(data.note);
        },
        onError: (error: any) => {
            setDirectoryError(error.message);
        },
    });

    const createTaskMutation = useMutation({
        mutationFn: (title: string) => api.createTask({ plan_id: planId, title }),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['tasks'] });
            setIsAddingTask(false);
            setNewTaskTitle('');
        },
    });

    const updateTaskMutation = useMutation({
        mutationFn: ({ taskId, updates }: { taskId: string; updates: Partial<any> }) =>
            api.updateTask(taskId, updates),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['tasks'] });
            setEditingTaskId(null);
        },
    });

    const deleteTaskMutation = useMutation({
        mutationFn: (taskId: string) => api.deleteTask(taskId),
        onSuccess: () => queryClient.invalidateQueries({ queryKey: ['tasks'] }),
    });

    // Filter tasks for this plan and sort by display_order
    const planTasks = (allTasks?.filter(task => task.plan_id === planId) || [])
        .sort((a, b) => (a.display_order || 0) - (b.display_order || 0));

    const onDragEnd = (result: any) => {
        if (!result.destination) return;

        const items = Array.from(planTasks);
        const [reorderedItem] = items.splice(result.source.index, 1);
        items.splice(result.destination.index, 0, reorderedItem);

        // Update orders for all affected items
        items.forEach((task, index) => {
            if (task.display_order !== index) {
                // Optimistically update local state if we had it, but here we just call API
                api.updateTaskOrder(task.id, index).then(() => {
                    queryClient.invalidateQueries({ queryKey: ['tasks'] });
                });
            }
        });
    };

    // Calculate progress
    const totalTasks = planTasks.length;
    const completedTasks = planTasks.filter(t => t.status === 'completed').length;
    const progressPercent = totalTasks > 0 ? Math.round((completedTasks / totalTasks) * 100) : 0;

    // Count by status
    const statusCounts = {
        pending: planTasks.filter(t => t.status === 'pending').length,
        in_progress: planTasks.filter(t => t.status === 'in_progress').length,
        completed: planTasks.filter(t => t.status === 'completed').length,
        failed: planTasks.filter(t => t.status === 'failed').length,
        dlq: planTasks.filter(t => t.status === 'dlq').length,
    };

    if (planLoading) {
        return (
            <div className="flex items-center justify-center min-h-[400px]">
                <div className="text-center">
                    <div
                        className="inline-block h-8 w-8 animate-spin rounded-full border-4 border-solid border-purple-500 border-r-transparent"></div>
                    <p className="text-gray-400 mt-4">Loading plan...</p>
                </div>
            </div>
        );
    }

    if (!plan) {
        return (
            <div className="text-center py-12">
                <p className="text-gray-400">Plan not found</p>
                <Link href="/plans" className="text-blue-400 hover:text-blue-300 mt-4 inline-block">
                    ← Back to Plans
                </Link>
            </div>
        );
    }

    return (
        <div className="space-y-6">
            {/* Header */}
            <div>
                <Link
                    href="/plans"
                    className="inline-flex items-center gap-2 text-gray-400 hover:text-white mb-4 transition-colors"
                >
                    <ArrowLeft className="h-4 w-4" />
                    Back to Plans
                </Link>
                <div className="flex items-start justify-between">
                    <div className="flex items-start gap-4">
                        <div className="p-3 bg-purple-500/10 rounded-lg border border-purple-500/20">
                            <FolderKanban className="h-6 w-6 text-purple-400" />
                        </div>
                        <div>
                            <div className="flex items-center gap-3">
                                <h1 className="text-3xl font-bold">{plan.name}</h1>
                                <span
                                    className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-medium ${statusConfig[plan.status as keyof typeof statusConfig]?.color || statusConfig.created.color}`}>
                                    {statusConfig[plan.status as keyof typeof statusConfig]?.label || plan.status}
                                </span>
                            </div>
                            <p className="text-gray-400 mt-1">{plan.description}</p>
                        </div>
                    </div>
                    <div className="flex gap-2">
                        {plan.status === 'running' && (
                            <button
                                onClick={() => {
                                    if (confirm('This will stop all running tasks. Continue?')) {
                                        stopPlanMutation.mutate();
                                    }
                                }}
                                disabled={stopPlanMutation.isPending}
                                className="inline-flex items-center gap-2 rounded-lg bg-red-600/20 border border-red-600/50 px-4 py-2 text-sm font-medium text-red-400 hover:bg-red-600/30 transition-colors"
                            >
                                <StopCircle className="h-4 w-4" />
                                Stop All Tasks
                            </button>
                        )}
                        {plan.status === 'running' ? (
                            <button
                                onClick={() => pausePlanMutation.mutate()}
                                disabled={pausePlanMutation.isPending}
                                className="inline-flex items-center gap-2 rounded-lg bg-yellow-600/20 border border-yellow-600/50 px-4 py-2 text-sm font-medium text-yellow-400 hover:bg-yellow-600/30 transition-colors"
                            >
                                <Pause className="h-4 w-4" />
                                Pause
                            </button>
                        ) : (
                            <button
                                onClick={() => startPlanMutation.mutate()}
                                disabled={startPlanMutation.isPending}
                                className="inline-flex items-center gap-2 rounded-lg bg-green-600 px-4 py-2 text-sm font-medium text-white hover:bg-green-700 transition-colors"
                            >
                                <Play className="h-4 w-4" />
                                Start
                            </button>
                        )}
                    </div>
                </div>
            </div>

            {/* Progress */}
            <Card>
                <CardHeader>
                    <CardTitle>Progress</CardTitle>
                    <CardDescription>{completedTasks} of {totalTasks} tasks completed</CardDescription>
                </CardHeader>
                <CardContent>
                    <div className="space-y-4">
                        <div>
                            <div className="flex items-center justify-between mb-2">
                                <span className="text-sm text-gray-400">Overall Progress</span>
                                <span className="text-sm font-medium">{progressPercent}%</span>
                            </div>
                            <div className="w-full bg-gray-800 rounded-full h-2">
                                <div
                                    className="bg-gradient-to-r from-purple-500 to-blue-500 h-2 rounded-full transition-all duration-500"
                                    style={{ width: `${progressPercent}%` }}
                                />
                            </div>
                        </div>

                        {/* Status breakdown */}
                        <div className="grid grid-cols-5 gap-3 pt-4">
                            <div className="text-center">
                                <div className="text-2xl font-bold text-gray-400">{statusCounts.pending}</div>
                                <div className="text-xs text-gray-500 mt-1">Pending</div>
                            </div>
                            <div className="text-center">
                                <div className="text-2xl font-bold text-blue-400">{statusCounts.in_progress}</div>
                                <div className="text-xs text-gray-500 mt-1">In Progress</div>
                            </div>
                            <div className="text-center">
                                <div className="text-2xl font-bold text-green-400">{statusCounts.completed}</div>
                                <div className="text-xs text-gray-500 mt-1">Completed</div>
                            </div>
                            <div className="text-center">
                                <div className="text-2xl font-bold text-red-400">{statusCounts.failed}</div>
                                <div className="text-xs text-gray-500 mt-1">Failed</div>
                            </div>
                            <div className="text-center">
                                <div className="text-2xl font-bold text-yellow-400">{statusCounts.dlq}</div>
                                <div className="text-xs text-gray-500 mt-1">DLQ</div>
                            </div>
                        </div>
                    </div>
                </CardContent>
            </Card>

            {/* Change Working Directory */}
            <Card>
                <CardHeader className="cursor-pointer" onClick={() => setIsChangingDirectory(!isChangingDirectory)}>
                    <div className="flex items-center justify-between">
                        <div>
                            <CardTitle className="flex items-center gap-2">
                                <FolderOpen className="h-5 w-5" />
                                Working Directory
                            </CardTitle>
                            <CardDescription>
                                {plan.working_directory || 'Not set'}
                            </CardDescription>
                        </div>
                        {isChangingDirectory ? <ChevronUp className="h-5 w-5" /> : <ChevronDown className="h-5 w-5" />}
                    </div>
                </CardHeader>
                {isChangingDirectory && (
                    <CardContent className="space-y-4">
                        <div className="p-4 bg-yellow-500/10 border border-yellow-500/20 rounded-lg">
                            <p className="text-sm text-yellow-400 font-medium mb-2">⚠️ Warning</p>
                            <p className="text-sm text-gray-300">
                                Changing the working directory will reset ALL task progress. The new directory must be empty.
                                This cannot be undone.
                            </p>
                        </div>
                        <div>
                            <label className="block text-sm font-medium mb-2">New Working Directory</label>
                            <input
                                type="text"
                                value={newDirectory}
                                onChange={(e) => setNewDirectory(e.target.value)}
                                placeholder="/path/to/new/directory"
                                className="w-full rounded-md border border-gray-700 bg-gray-900 px-3 py-2 text-sm text-white placeholder:text-gray-500 focus:border-blue-500 focus:outline-none"
                            />
                        </div>
                        {directoryError && (
                            <div className="p-3 bg-red-500/10 border border-red-500/20 rounded-lg">
                                <p className="text-sm text-red-400">{directoryError}</p>
                            </div>
                        )}
                        <div className="flex gap-2">
                            <button
                                onClick={() => {
                                    if (!newDirectory.trim()) {
                                        setDirectoryError('Please enter a directory path');
                                        return;
                                    }
                                    if (confirm('Are you sure? This will reset all task progress.')) {
                                        changeDirectoryMutation.mutate(newDirectory);
                                    }
                                }}
                                disabled={changeDirectoryMutation.isPending}
                                className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50"
                            >
                                {changeDirectoryMutation.isPending ? 'Changing...' : 'Apply Changes'}
                            </button>
                            <button
                                onClick={() => {
                                    setIsChangingDirectory(false);
                                    setNewDirectory('');
                                    setDirectoryError(null);
                                }}
                                className="px-4 py-2 border border-gray-700 text-gray-400 rounded-lg hover:bg-gray-800"
                            >
                                Cancel
                            </button>
                        </div>
                    </CardContent>
                )}
            </Card>

            <div className="grid gap-6 lg:grid-cols-3">
                {/* Main Content */}
                <div className="lg:col-span-2 space-y-6">
                    {/* Tasks */}
                    <Card>
                        <CardHeader className="flex flex-row items-center justify-between">
                            <div>
                                <CardTitle>Tasks</CardTitle>
                                <CardDescription>All tasks in this plan</CardDescription>
                            </div>
                            {!isAddingTask && (
                                <button
                                    onClick={() => setIsAddingTask(true)}
                                    className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-blue-700 transition-colors"
                                >
                                    <Plus className="h-4 w-4" />
                                    Add Task
                                </button>
                            )}
                        </CardHeader>
                        <CardContent>
                            {isAddingTask && (
                                <div className="mb-4 space-y-3 p-4 rounded-lg border border-gray-800 bg-gray-900/50">
                                    <input
                                        type="text"
                                        value={newTaskTitle}
                                        onChange={(e) => setNewTaskTitle(e.target.value)}
                                        placeholder="Enter task title..."
                                        className="w-full rounded-md border border-gray-700 bg-gray-900 px-3 py-2 text-sm text-white placeholder:text-gray-500 focus:border-blue-500 focus:outline-none"
                                        autoFocus
                                        onKeyDown={(e) => {
                                            if (e.key === 'Enter' && newTaskTitle.trim()) {
                                                createTaskMutation.mutate(newTaskTitle);
                                            }
                                        }}
                                    />
                                    <div className="flex gap-2">
                                        <button
                                            onClick={() => {
                                                if (newTaskTitle.trim()) createTaskMutation.mutate(newTaskTitle);
                                            }}
                                            disabled={!newTaskTitle.trim() || createTaskMutation.isPending}
                                            className="inline-flex items-center gap-2 rounded-md bg-blue-600 px-3 py-1.5 text-sm text-white hover:bg-blue-700 disabled:opacity-50"
                                        >
                                            <Save className="h-4 w-4" />
                                            Save
                                        </button>
                                        <button
                                            onClick={() => {
                                                setIsAddingTask(false);
                                                setNewTaskTitle('');
                                            }}
                                            className="inline-flex items-center gap-2 rounded-md border border-gray-700 px-3 py-1.5 text-sm text-gray-400 hover:bg-gray-800 hover:text-white"
                                        >
                                            <X className="h-4 w-4" />
                                            Cancel
                                        </button>
                                    </div>
                                </div>
                            )}

                            {planTasks.length === 0 && !isAddingTask ? (
                                <p className="text-gray-400 text-center py-8">No tasks in this plan yet</p>
                            ) : (
                                <DragDropContext onDragEnd={onDragEnd}>
                                    <Droppable droppableId="tasks">
                                        {(provided) => (
                                            <div
                                                {...provided.droppableProps}
                                                ref={provided.innerRef}
                                                className="space-y-2"
                                            >
                                                {planTasks.map((task, index) => {
                                                    const StatusIcon = statusConfig[task.status as keyof typeof statusConfig]?.icon || Clock;
                                                    const statusStyle = statusConfig[task.status as keyof typeof statusConfig]?.color || statusConfig.pending.color;
                                                    const isEditing = editingTaskId === task.id;

                                                    return (
                                                        <Draggable key={task.id} draggableId={task.id} index={index}>
                                                            {(provided) => (
                                                                <div
                                                                    ref={provided.innerRef}
                                                                    {...provided.draggableProps}
                                                                    className="p-4 rounded-lg border border-gray-800 hover:border-gray-700 transition-colors bg-gray-950"
                                                                >
                                                                    {isEditing ? (
                                                                        <div className="space-y-3">
                                                                            <input
                                                                                type="text"
                                                                                value={editForm.title}
                                                                                onChange={(e) => setEditForm({ ...editForm, title: e.target.value })}
                                                                                className="w-full rounded-md border border-gray-700 bg-gray-900 px-3 py-2 text-sm text-white placeholder:text-gray-500 focus:border-blue-500 focus:outline-none"
                                                                                placeholder="Task title..."
                                                                            />
                                                                            <textarea
                                                                                value={editForm.description}
                                                                                onChange={(e) => setEditForm({ ...editForm, description: e.target.value })}
                                                                                className="w-full rounded-md border border-gray-700 bg-gray-900 px-3 py-2 text-sm text-white placeholder:text-gray-500 focus:border-blue-500 focus:outline-none"
                                                                                placeholder="Task description..."
                                                                                rows={2}
                                                                            />
                                                                            <div className="flex gap-2">
                                                                                <button
                                                                                    onClick={() => {
                                                                                        updateTaskMutation.mutate({
                                                                                            taskId: task.id,
                                                                                            updates: {
                                                                                                title: editForm.title,
                                                                                                description: editForm.description
                                                                                            }
                                                                                        });
                                                                                    }}
                                                                                    disabled={!editForm.title.trim() || updateTaskMutation.isPending}
                                                                                    className="inline-flex items-center gap-2 rounded-md bg-blue-600 px-3 py-1.5 text-sm text-white hover:bg-blue-700 disabled:opacity-50"
                                                                                >
                                                                                    <Save className="h-4 w-4" />
                                                                                    Save
                                                                                </button>
                                                                                <button
                                                                                    onClick={() => setEditingTaskId(null)}
                                                                                    className="inline-flex items-center gap-2 rounded-md border border-gray-700 px-3 py-1.5 text-sm text-gray-400 hover:bg-gray-800 hover:text-white"
                                                                                >
                                                                                    <X className="h-4 w-4" />
                                                                                    Cancel
                                                                                </button>
                                                                            </div>
                                                                        </div>
                                                                    ) : (
                                                                        <div className="group flex items-start justify-between gap-4">
                                                                            <div
                                                                                {...provided.dragHandleProps}
                                                                                className="mt-1 text-gray-600 hover:text-gray-400 cursor-grab active:cursor-grabbing"
                                                                            >
                                                                                <GripVertical className="h-4 w-4" />
                                                                            </div>
                                                                            <Link href={`/tasks/${task.id}`} className="flex-1 min-w-0">
                                                                                <div className="flex items-center gap-3 mb-1">
                                                                                    <h3 className="font-medium text-white group-hover:text-blue-400 transition-colors">{task.title}</h3>
                                                                                    <span
                                                                                        className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-medium ${statusStyle}`}>
                                                                                        <StatusIcon className="h-3 w-3" />
                                                                                        {statusConfig[task.status as keyof typeof statusConfig]?.label || task.status}
                                                                                    </span>
                                                                                </div>
                                                                                {task.description && (
                                                                                    <p className="text-sm text-gray-400 line-clamp-2">{task.description}</p>
                                                                                )}
                                                                            </Link>
                                                                            <div
                                                                                className="flex items-center gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
                                                                                <button
                                                                                    onClick={(e) => {
                                                                                        e.preventDefault();
                                                                                        setEditingTaskId(task.id);
                                                                                        setEditForm({
                                                                                            title: task.title,
                                                                                            description: task.description || ''
                                                                                        });
                                                                                    }}
                                                                                    className="p-2 text-gray-500 hover:text-blue-400 transition-colors"
                                                                                    title="Edit Task"
                                                                                >
                                                                                    <Edit2 className="h-4 w-4" />
                                                                                </button>
                                                                                <button
                                                                                    onClick={(e) => {
                                                                                        e.preventDefault();
                                                                                        if (confirm('Are you sure you want to delete this task?')) {
                                                                                            deleteTaskMutation.mutate(task.id);
                                                                                        }
                                                                                    }}
                                                                                    className="p-2 text-gray-500 hover:text-red-400 transition-colors"
                                                                                    title="Delete Task"
                                                                                >
                                                                                    <Trash2 className="h-4 w-4" />
                                                                                </button>
                                                                            </div>
                                                                        </div>
                                                                    )}
                                                                </div>
                                                            )}
                                                        </Draggable>
                                                    );
                                                })}
                                                {provided.placeholder}
                                            </div>
                                        )}
                                    </Droppable>
                                </DragDropContext>
                            )}
                        </CardContent>
                    </Card>
                </div>

                {/* Sidebar */}
                <div className="space-y-6">
                    <Card>
                        <CardHeader>
                            <CardTitle>Metadata</CardTitle>
                        </CardHeader>
                        <CardContent className="space-y-3 text-sm">
                            <div>
                                <div className="text-gray-400">Plan ID</div>
                                <div className="text-white font-mono text-xs break-all">{plan.id}</div>
                            </div>
                            <div>
                                <div className="text-gray-400">Created</div>
                                <div className="text-white">
                                    {plan.created_at ? new Date(plan.created_at).toLocaleString() : 'N/A'}
                                </div>
                            </div>
                            <div>
                                <div className="text-gray-400">Total Tasks</div>
                                <div className="text-white">{totalTasks}</div>
                            </div>
                        </CardContent>
                    </Card>

                    {/* Assumptions */}
                    {plan.assumptions && (
                        <Card>
                            <CardHeader>
                                <CardTitle>Assumptions</CardTitle>
                            </CardHeader>
                            <CardContent>
                                <p className="text-sm text-gray-300 whitespace-pre-wrap">{plan.assumptions}</p>
                            </CardContent>
                        </Card>
                    )}

                    {/* Risks */}
                    {plan.risks && (
                        <Card>
                            <CardHeader>
                                <CardTitle>Risks</CardTitle>
                            </CardHeader>
                            <CardContent>
                                <p className="text-sm text-gray-300 whitespace-pre-wrap">{plan.risks}</p>
                            </CardContent>
                        </Card>
                    )}
                </div>
            </div>
        </div>
    );
}
