'use client';

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { AlertTriangle, RefreshCw, XCircle, Trash2 } from 'lucide-react';
import Link from 'next/link';
import { useState } from 'react';

export default function DLQPage() {
    const queryClient = useQueryClient();
    const [retryingId, setRetryingId] = useState<string | null>(null);

    const { data: dlqTasks, isLoading } = useQuery({
        queryKey: ['dlq-tasks'],
        queryFn: () => api.getDLQTasks(),
        refetchInterval: 10000, // Poll every 10 seconds
    });

    const retryMutation = useMutation({
        mutationFn: (taskId: string) => api.retryDLQTask(taskId),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['dlq-tasks'] });
            queryClient.invalidateQueries({ queryKey: ['tasks'] });
            setRetryingId(null);
        },
    });

    const handleRetry = async (taskId: string) => {
        setRetryingId(taskId);
        try {
            await retryMutation.mutateAsync(taskId);
        } catch (error) {
            console.error('Failed to retry task:', error);
            setRetryingId(null);
        }
    };

    return (
        <div className="space-y-6">
            {/* Header */}
            <div>
                <div className="flex items-center gap-3 mb-2">
                    <div className="p-2 bg-yellow-500/10 rounded-lg border border-yellow-500/20">
                        <AlertTriangle className="h-6 w-6 text-yellow-400" />
                    </div>
                    <h1 className="text-3xl font-bold">Dead Letter Queue</h1>
                </div>
                <p className="text-gray-400">Tasks that have failed multiple times and require manual intervention</p>
            </div>

            {/* Stats */}
            <div className="grid gap-4 md:grid-cols-3">
                <Card>
                    <CardHeader className="pb-2">
                        <CardTitle className="text-sm font-medium text-gray-400">Total in DLQ</CardTitle>
                    </CardHeader>
                    <CardContent>
                        <div className="text-3xl font-bold text-yellow-400">{dlqTasks?.length || 0}</div>
                        <p className="text-xs text-gray-500 mt-1">Tasks requiring attention</p>
                    </CardContent>
                </Card>

                <Card>
                    <CardHeader className="pb-2">
                        <CardTitle className="text-sm font-medium text-gray-400">Max Retries</CardTitle>
                    </CardHeader>
                    <CardContent>
                        <div className="text-3xl font-bold">3</div>
                        <p className="text-xs text-gray-500 mt-1">Before moving to DLQ</p>
                    </CardContent>
                </Card>

                <Card>
                    <CardHeader className="pb-2">
                        <CardTitle className="text-sm font-medium text-gray-400">Success Rate</CardTitle>
                    </CardHeader>
                    <CardContent>
                        <div className="text-3xl font-bold text-green-400">
                            {dlqTasks?.length === 0 ? '100%' : 'N/A'}
                        </div>
                        <p className="text-xs text-gray-500 mt-1">Tasks completed successfully</p>
                    </CardContent>
                </Card>
            </div>

            {/* DLQ Tasks */}
            <Card>
                <CardHeader>
                    <div className="flex items-center justify-between">
                        <div>
                            <CardTitle>Failed Tasks</CardTitle>
                            <CardDescription>
                                {dlqTasks?.length || 0} task{dlqTasks?.length !== 1 ? 's' : ''} in the queue
                            </CardDescription>
                        </div>
                        {dlqTasks && dlqTasks.length > 0 && (
                            <button
                                onClick={() => {
                                    if (confirm('Retry all DLQ tasks? This will reset their retry count and status.')) {
                                        dlqTasks.forEach(task => handleRetry(task.id));
                                    }
                                }}
                                className="flex items-center gap-2 px-4 py-2 bg-yellow-600 hover:bg-yellow-700 text-white rounded-lg transition-colors text-sm font-medium"
                            >
                                <RefreshCw className="h-4 w-4" />
                                Retry All
                            </button>
                        )}
                    </div>
                </CardHeader>
                <CardContent>
                    {isLoading ? (
                        <div className="text-center py-12">
                            <div className="inline-block h-8 w-8 animate-spin rounded-full border-4 border-solid border-yellow-500 border-r-transparent"></div>
                            <p className="text-gray-400 mt-4">Loading DLQ tasks...</p>
                        </div>
                    ) : dlqTasks?.length === 0 ? (
                        <div className="text-center py-12">
                            <div className="inline-flex items-center justify-center w-16 h-16 bg-green-500/10 rounded-full mb-4">
                                <XCircle className="h-8 w-8 text-green-400" />
                            </div>
                            <p className="text-gray-400 font-medium">No tasks in DLQ</p>
                            <p className="text-gray-500 text-sm mt-1">All tasks are executing successfully!</p>
                        </div>
                    ) : (
                        <div className="space-y-3">
                            {dlqTasks?.map((task) => (
                                <div
                                    key={task.id}
                                    className="p-4 rounded-lg border border-yellow-500/20 bg-yellow-500/5"
                                >
                                    <div className="flex items-start justify-between gap-4">
                                        <div className="flex-1 min-w-0">
                                            <div className="flex items-center gap-3 mb-2">
                                                <Link
                                                    href={`/tasks/${task.id}`}
                                                    className="font-medium text-white hover:text-yellow-400 transition-colors"
                                                >
                                                    {task.title}
                                                </Link>
                                                <span className="inline-flex items-center gap-1.5 rounded-full border border-yellow-500/20 bg-yellow-500/10 px-2.5 py-0.5 text-xs font-medium text-yellow-400">
                                                    <AlertTriangle className="h-3 w-3" />
                                                    {(task as any).retry_count || 3} attempts
                                                </span>
                                            </div>

                                            {task.description && (
                                                <p className="text-sm text-gray-400 mb-3">{task.description}</p>
                                            )}

                                            {/* Error Info */}
                                            {(task as any).last_error && (
                                                <div className="mb-3">
                                                    <div className="text-xs text-gray-500 mb-1">Last Error:</div>
                                                    <pre className="text-xs text-red-400 bg-red-500/5 border border-red-500/20 p-2 rounded overflow-x-auto">
                                                        {(task as any).last_error}
                                                    </pre>
                                                </div>
                                            )}

                                            <div className="flex items-center gap-4 text-xs text-gray-500">
                                                <span>Plan: {task.plan_id?.slice(0, 8)}...</span>
                                                {task.created_at && (
                                                    <span>Created: {new Date(task.created_at).toLocaleString()}</span>
                                                )}
                                            </div>
                                        </div>

                                        <div className="flex flex-col gap-2">
                                            <button
                                                onClick={() => handleRetry(task.id)}
                                                disabled={retryingId === task.id}
                                                className="flex items-center gap-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-700 disabled:cursor-not-allowed text-white rounded-lg transition-colors text-sm font-medium whitespace-nowrap"
                                            >
                                                <RefreshCw className={`h-4 w-4 ${retryingId === task.id ? 'animate-spin' : ''}`} />
                                                {retryingId === task.id ? 'Retrying...' : 'Retry'}
                                            </button>
                                            <Link
                                                href={`/tasks/${task.id}`}
                                                className="flex items-center justify-center gap-2 px-4 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded-lg transition-colors text-sm font-medium"
                                            >
                                                View Details
                                            </Link>
                                        </div>
                                    </div>
                                </div>
                            ))}
                        </div>
                    )}
                </CardContent>
            </Card>

            {/* Help Card */}
            <Card className="border-blue-500/20 bg-blue-500/5">
                <CardHeader>
                    <CardTitle className="text-blue-400">About the Dead Letter Queue</CardTitle>
                </CardHeader>
                <CardContent className="space-y-2 text-sm text-gray-300">
                    <p>
                        Tasks are moved to the DLQ after <strong>3 failed attempts</strong>. This prevents
                        the scheduler from endlessly retrying tasks that are fundamentally broken.
                    </p>
                    <p>
                        <strong>What to do:</strong>
                    </p>
                    <ul className="list-disc list-inside space-y-1 text-gray-400">
                        <li>Review the error message to understand what went wrong</li>
                        <li>Fix the underlying issue (update the task, fix dependencies, etc.)</li>
                        <li>Click "Retry" to move the task back to pending status</li>
                        <li>The task will be picked up by the scheduler again</li>
                    </ul>
                </CardContent>
            </Card>
        </div>
    );
}
