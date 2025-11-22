'use client';

import { useQuery } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { use } from 'react';
import Link from 'next/link';
import { ArrowLeft, CheckCircle2, XCircle, Clock, Activity, AlertTriangle, RefreshCw } from 'lucide-react';

const statusConfig = {
    pending: { label: 'Pending', color: 'bg-gray-500/10 text-gray-400 border-gray-500/20', icon: Clock },
    in_progress: { label: 'In Progress', color: 'bg-blue-500/10 text-blue-400 border-blue-500/20', icon: Activity },
    completed: { label: 'Completed', color: 'bg-green-500/10 text-green-400 border-green-500/20', icon: CheckCircle2 },
    failed: { label: 'Failed', color: 'bg-red-500/10 text-red-400 border-red-500/20', icon: XCircle },
    dlq: { label: 'DLQ', color: 'bg-yellow-500/10 text-yellow-400 border-yellow-500/20', icon: AlertTriangle },
};

export default function TaskDetailPage({ params }: { params: Promise<{ id: string }> }) {
    const resolvedParams = use(params);
    const taskId = resolvedParams.id;

    const { data: task, isLoading } = useQuery({
        queryKey: ['task', taskId],
        queryFn: () => api.getTask(taskId),
        refetchInterval: 5000,
    });

    if (isLoading) {
        return (
            <div className="flex items-center justify-center min-h-[400px]">
                <div className="text-center">
                    <div className="inline-block h-8 w-8 animate-spin rounded-full border-4 border-solid border-blue-500 border-r-transparent"></div>
                    <p className="text-gray-400 mt-4">Loading task...</p>
                </div>
            </div>
        );
    }

    if (!task) {
        return (
            <div className="text-center py-12">
                <p className="text-gray-400">Task not found</p>
                <Link href="/tasks" className="text-blue-400 hover:text-blue-300 mt-4 inline-block">
                    ← Back to Tasks
                </Link>
            </div>
        );
    }

    const StatusIcon = statusConfig[task.status as keyof typeof statusConfig]?.icon || Clock;
    const statusStyle = statusConfig[task.status as keyof typeof statusConfig]?.color || statusConfig.pending.color;

    return (
        <div className="space-y-6">
            {/* Header */}
            <div>
                <Link
                    href="/tasks"
                    className="inline-flex items-center gap-2 text-gray-400 hover:text-white mb-4 transition-colors"
                >
                    <ArrowLeft className="h-4 w-4" />
                    Back to Tasks
                </Link>
                <div className="flex items-start justify-between">
                    <div>
                        <h1 className="text-3xl font-bold">{task.title}</h1>
                        <p className="text-gray-400 mt-1">Task ID: {task.id}</p>
                    </div>
                    <span className={`inline-flex items-center gap-2 rounded-full border px-4 py-2 text-sm font-medium ${statusStyle}`}>
                        <StatusIcon className="h-4 w-4" />
                        {statusConfig[task.status as keyof typeof statusConfig]?.label || task.status}
                    </span>
                </div>
            </div>

            <div className="grid gap-6 lg:grid-cols-3">
                {/* Main Content */}
                <div className="lg:col-span-2 space-y-6">
                    {/* Description */}
                    <Card>
                        <CardHeader>
                            <CardTitle>Description</CardTitle>
                        </CardHeader>
                        <CardContent>
                            <p className="text-gray-300">{task.description || 'No description provided'}</p>
                        </CardContent>
                    </Card>

                    {/* Inputs/Outputs */}
                    {(task.inputs || task.outputs) && (
                        <Card>
                            <CardHeader>
                                <CardTitle>Inputs & Outputs</CardTitle>
                            </CardHeader>
                            <CardContent className="space-y-4">
                                {task.inputs && (
                                    <div>
                                        <h4 className="text-sm font-medium text-gray-400 mb-2">Inputs</h4>
                                        <pre className="bg-gray-900 p-3 rounded-lg text-sm text-gray-300 overflow-x-auto">
                                            {task.inputs}
                                        </pre>
                                    </div>
                                )}
                                {task.outputs && (
                                    <div>
                                        <h4 className="text-sm font-medium text-gray-400 mb-2">Outputs</h4>
                                        <pre className="bg-gray-900 p-3 rounded-lg text-sm text-gray-300 overflow-x-auto">
                                            {task.outputs}
                                        </pre>
                                    </div>
                                )}
                            </CardContent>
                        </Card>
                    )}

                    {/* Validation Query */}
                    {task.validation_query && (
                        <Card>
                            <CardHeader>
                                <CardTitle>Validation Query</CardTitle>
                                <CardDescription>Criteria used to validate task completion</CardDescription>
                            </CardHeader>
                            <CardContent>
                                <p className="text-gray-300">{task.validation_query}</p>
                            </CardContent>
                        </Card>
                    )}

                    {/* Execution Logs */}
                    <Card>
                        <CardHeader>
                            <CardTitle>Execution Logs</CardTitle>
                            <CardDescription>Task execution history and outputs</CardDescription>
                        </CardHeader>
                        <CardContent>
                            <p className="text-gray-400 text-sm">
                                Execution logs will be available here once integrated with episodic memory search
                            </p>
                        </CardContent>
                    </Card>
                </div>

                {/* Sidebar */}
                <div className="space-y-6">
                    {/* Metadata */}
                    <Card>
                        <CardHeader>
                            <CardTitle>Metadata</CardTitle>
                        </CardHeader>
                        <CardContent className="space-y-3 text-sm">
                            <div>
                                <div className="text-gray-400">Plan</div>
                                <Link
                                    href={`/plans/${task.plan_id}`}
                                    className="text-blue-400 hover:text-blue-300 font-mono text-xs break-all"
                                >
                                    {task.plan_id}
                                </Link>
                            </div>
                            <div>
                                <div className="text-gray-400">Created</div>
                                <div className="text-white">
                                    {task.created_at ? new Date(task.created_at).toLocaleString() : 'N/A'}
                                </div>
                            </div>
                            <div>
                                <div className="text-gray-400">Updated</div>
                                <div className="text-white">
                                    {task.updated_at ? new Date(task.updated_at).toLocaleString() : 'N/A'}
                                </div>
                            </div>
                            {task.est_hours && (
                                <div>
                                    <div className="text-gray-400">Estimated Hours</div>
                                    <div className="text-white">{task.est_hours}h</div>
                                </div>
                            )}
                            {task.risk && (
                                <div>
                                    <div className="text-gray-400">Risk Level</div>
                                    <div className="text-white capitalize">{task.risk}</div>
                                </div>
                            )}
                        </CardContent>
                    </Card>

                    {/* DLQ Info */}
                    {(task.status === 'dlq' || (task as any).retry_count > 0) && (
                        <Card>
                            <CardHeader>
                                <CardTitle>Error Information</CardTitle>
                            </CardHeader>
                            <CardContent className="space-y-3 text-sm">
                                {(task as any).retry_count !== undefined && (
                                    <div>
                                        <div className="text-gray-400">Retry Count</div>
                                        <div className="text-white">{(task as any).retry_count}</div>
                                    </div>
                                )}
                                {(task as any).last_error && (
                                    <div>
                                        <div className="text-gray-400">Last Error</div>
                                        <pre className="text-red-400 text-xs mt-1 bg-red-500/10 p-2 rounded border border-red-500/20 overflow-x-auto">
                                            {(task as any).last_error}
                                        </pre>
                                    </div>
                                )}
                                {task.status === 'dlq' && (
                                    <button
                                        className="w-full flex items-center justify-center gap-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors"
                                        onClick={() => {
                                            // TODO: Implement retry
                                            alert('Retry functionality coming soon!');
                                        }}
                                    >
                                        <RefreshCw className="h-4 w-4" />
                                        Retry Task
                                    </button>
                                )}
                            </CardContent>
                        </Card>
                    )}

                    {/* Dependencies */}
                    {(task as any).dependencies && JSON.parse((task as any).dependencies || '[]').length > 0 && (
                        <Card>
                            <CardHeader>
                                <CardTitle>Dependencies</CardTitle>
                            </CardHeader>
                            <CardContent>
                                <div className="space-y-2 text-sm">
                                    {JSON.parse((task as any).dependencies).map((depId: string) => (
                                        <Link
                                            key={depId}
                                            href={`/tasks/${depId}`}
                                            className="block text-blue-400 hover:text-blue-300 font-mono text-xs break-all"
                                        >
                                            {depId}
                                        </Link>
                                    ))}
                                </div>
                            </CardContent>
                        </Card>
                    )}
                </div>
            </div>
        </div>
    );
}
