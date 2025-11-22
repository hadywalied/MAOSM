'use client';

import { useState } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { useRouter } from 'next/navigation';
import { Loader2 } from 'lucide-react';

export default function NewPlanPage() {
    const router = useRouter();
    const queryClient = useQueryClient();
    const [goal, setGoal] = useState('');
    const [constraints, setConstraints] = useState('');
    const [workingDirectory, setWorkingDirectory] = useState('');

    const createPlanMutation = useMutation({
        mutationFn: (data: { goal: string; constraints: string[]; working_directory?: string }) =>
            api.createPlan(data.goal, data.constraints, data.working_directory),
        onSuccess: (plan) => {
            queryClient.invalidateQueries({ queryKey: ['plans'] });
            router.push(`/plans/${plan.id}`);
        },
    });

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        const constraintsList = constraints
            .split('\n')
            .map(c => c.trim())
            .filter(Boolean);

        createPlanMutation.mutate({ goal, constraints: constraintsList, working_directory: workingDirectory || undefined });
    };

    return (
        <div className="max-w-2xl mx-auto space-y-6">
            <div>
                <h1 className="text-3xl font-bold">Create New Plan</h1>
                <p className="text-gray-400 mt-1">Define your project goal and constraints</p>
            </div>

            <Card>
                <CardHeader>
                    <CardTitle>Plan Details</CardTitle>
                    <CardDescription>
                        Describe what you want to accomplish. The AI will generate a detailed plan.
                    </CardDescription>
                </CardHeader>
                <CardContent>
                    <form onSubmit={handleSubmit} className="space-y-4">
                        <div>
                            <label htmlFor="goal" className="block text-sm font-medium mb-2">
                                Goal
                            </label>
                            <input
                                id="goal"
                                type="text"
                                value={goal}
                                onChange={(e) => setGoal(e.target.value)}
                                placeholder="e.g., Build a REST API for user management"
                                className="w-full rounded-lg border border-gray-700 bg-gray-900 px-4 py-2 text-white placeholder:text-gray-500 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
                                required
                            />
                        </div>

                        <div>
                            <label htmlFor="constraints" className="block text-sm font-medium mb-2">
                                Constraints (optional)
                            </label>
                            <textarea
                                id="constraints"
                                value={constraints}
                                onChange={(e) => setConstraints(e.target.value)}
                                placeholder="One constraint per line, e.g.:&#10;Use Python&#10;Deploy to AWS&#10;Complete within 2 weeks"
                                rows={5}
                                className="w-full rounded-lg border border-gray-700 bg-gray-900 px-4 py-2 text-white placeholder:text-gray-500 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
                            />
                        </div>

                        <div>
                            <label htmlFor="workingDirectory" className="block text-sm font-medium mb-2">
                                Working Directory (optional)
                            </label>
                            <input
                                id="workingDirectory"
                                type="text"
                                value={workingDirectory}
                                onChange={(e) => setWorkingDirectory(e.target.value)}
                                placeholder="e.g., ./projects/my-app"
                                className="w-full rounded-lg border border-gray-700 bg-gray-900 px-4 py-2 text-white placeholder:text-gray-500 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
                            />
                            <p className="text-xs text-gray-500 mt-1">
                                The directory where agents will execute file operations. Defaults to current directory.
                            </p>
                        </div>

                        <div className="flex gap-3">
                            <button
                                type="submit"
                                disabled={createPlanMutation.isPending || !goal}
                                className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                            >
                                {createPlanMutation.isPending && (
                                    <Loader2 className="h-4 w-4 animate-spin" />
                                )}
                                {createPlanMutation.isPending ? 'Creating...' : 'Create Plan'}
                            </button>
                            <button
                                type="button"
                                onClick={() => router.back()}
                                className="inline-flex items-center gap-2 rounded-lg border border-gray-700 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800 transition-colors"
                            >
                                Cancel
                            </button>
                        </div>

                        {createPlanMutation.isError && (
                            <div className="rounded-lg bg-red-500/10 border border-red-500/20 px-4 py-3 text-sm text-red-400">
                                Failed to create plan. Please try again.
                            </div>
                        )}
                    </form>
                </CardContent>
            </Card>
        </div>
    );
}
