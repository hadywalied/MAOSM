'use client';

import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Plus, FolderKanban, Trash2 } from 'lucide-react';
import Link from 'next/link';

export default function PlansPage() {
    const queryClient = useQueryClient();

    const { data: plans, isLoading } = useQuery({
        queryKey: ['plans'],
        queryFn: () => api.getPlans(),
    });

    const deletePlanMutation = useMutation({
        mutationFn: (planId: string) => api.deletePlan(planId),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['plans'] });
        },
    });

    const handleDelete = (e: React.MouseEvent, planId: string) => {
        e.stopPropagation(); // Prevent navigation
        e.preventDefault(); // Prevent default link behavior
        if (confirm('Are you sure you want to delete this plan?')) {
            deletePlanMutation.mutate(planId);
        }
    };

    return (
        <div className="space-y-6">
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-3xl font-bold">Plans</h1>
                    <p className="text-gray-400 mt-1">Manage your project plans</p>
                </div>
                <Link
                    href="/plans/new"
                    className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 transition-colors"
                >
                    <Plus className="h-4 w-4" />
                    Create Plan
                </Link>
            </div>

            {isLoading ? (
                <div className="text-center py-12 text-gray-400">Loading plans...</div>
            ) : plans && plans.length > 0 ? (
                <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
                    {plans.map((plan) => (
                        <Link key={plan.id} href={`/plans/${plan.id}`}>
                            <Card className="hover:border-blue-500 transition-colors cursor-pointer h-full">
                                <CardHeader>
                                    <div className="flex items-start justify-between">
                                        <FolderKanban className="h-8 w-8 text-blue-500" />
                                        <span className="text-xs text-gray-500">
                                            {new Date(plan.created_at).toLocaleDateString()}
                                        </span>
                                    </div>
                                    <CardTitle className="mt-4">{plan.name}</CardTitle>
                                    <CardDescription>{plan.description}</CardDescription>
                                </CardHeader>
                                <CardContent>
                                    {plan.tasks && (
                                        <div className="flex justify-between items-center">
                                            <div className="flex gap-2 text-sm">
                                                <span className="text-gray-400">
                                                    {plan.tasks.length} tasks
                                                </span>
                                                <span className="text-gray-600">•</span>
                                                <span className="text-green-400">
                                                    {plan.tasks.filter(t => t.status === 'completed').length} completed
                                                </span>
                                            </div>
                                            <button
                                                onClick={(e) => handleDelete(e, plan.id)}
                                                disabled={deletePlanMutation.isPending}
                                                className="p-2 rounded-lg hover:bg-red-500/20 transition-colors"
                                            >
                                                <Trash2 className="h-5 w-5 text-red-500" />
                                            </button>
                                        </div>
                                    )}
                                </CardContent>
                            </Card>
                        </Link>
                    ))}
                </div>
            ) : (
                <Card>
                    <CardContent className="flex flex-col items-center justify-center py-12">
                        <FolderKanban className="h-12 w-12 text-gray-600 mb-4" />
                        <h3 className="text-lg font-semibold mb-2">No plans yet</h3>
                        <p className="text-gray-400 text-sm mb-4">Create your first plan to get started</p>
                        <Link
                            href="/plans/new"
                            className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 transition-colors"
                        >
                            <Plus className="h-4 w-4" />
                            Create Plan
                        </Link>
                    </CardContent>
                </Card>
            )}
        </div>
    );
}
