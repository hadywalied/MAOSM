import { Plan, Task, SystemStatus } from './types';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export const api = {
    // Health check
    async getHealth(): Promise<{ status: string }> {
        const res = await fetch(`${API_BASE_URL}/health`);
        if (!res.ok) throw new Error('Failed to fetch health status');
        return res.json();
    },

    // Plans
    async getPlans(): Promise<Plan[]> {
        const res = await fetch(`${API_BASE_URL}/plans`);
        if (!res.ok) throw new Error('Failed to fetch plans');
        return res.json();
    },

    async getPlan(id: string): Promise<Plan> {
        const res = await fetch(`${API_BASE_URL}/plans/${id}`);
        if (!res.ok) throw new Error('Failed to fetch plan');
        return res.json();
    },

    async createPlan(goal: string, constraints: string[] = [], working_directory?: string): Promise<Plan> {
        const res = await fetch(`${API_BASE_URL}/plans/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ goal, constraints, working_directory }),
        });
        if (!res.ok) throw new Error('Failed to create plan');
        return res.json();
    },

    async deletePlan(id: string): Promise<void> {
        const res = await fetch(`${API_BASE_URL}/plans/${id}`, {
            method: 'DELETE',
        });
        if (!res.ok) throw new Error('Failed to delete plan');
    },

    async startPlan(id: string): Promise<{ status: string }> {
        const res = await fetch(`${API_BASE_URL}/plans/${id}/start`, {
            method: 'POST',
        });
        if (!res.ok) throw new Error('Failed to start plan');
        return res.json();
    },

    async pausePlan(id: string): Promise<{ status: string }> {
        const res = await fetch(`${API_BASE_URL}/plans/${id}/pause`, {
            method: 'POST',
        });
        if (!res.ok) throw new Error('Failed to pause plan');
        return res.json();
    },

    // Tasks
    async getTasks(): Promise<Task[]> {
        const res = await fetch(`${API_BASE_URL}/tasks`);
        if (!res.ok) throw new Error('Failed to fetch tasks');
        return res.json();
    },

    async getTask(id: string): Promise<Task> {
        const res = await fetch(`${API_BASE_URL}/tasks/${id}`);
        if (!res.ok) throw new Error('Failed to fetch task');
        return res.json();
    },

    async createTask(task: Partial<Task> & { plan_id: string; title: string }): Promise<Task> {
        const res = await fetch(`${API_BASE_URL}/tasks/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(task),
        });
        if (!res.ok) throw new Error('Failed to create task');
        return res.json();
    },

    async updateTask(id: string, updates: Partial<Task>): Promise<Task> {
        const res = await fetch(`${API_BASE_URL}/tasks/${id}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(updates),
        });
        if (!res.ok) throw new Error('Failed to update task');
        return res.json();
    },

    async deleteTask(id: string): Promise<void> {
        const res = await fetch(`${API_BASE_URL}/tasks/${id}`, {
            method: 'DELETE',
        });
        if (!res.ok) throw new Error('Failed to delete task');
    },

    async updateTaskOrder(id: string, newOrder: number): Promise<{ message: string; task_id: string; new_order: number }> {
        const res = await fetch(`${API_BASE_URL}/tasks/${id}/order?new_order=${newOrder}`, {
            method: 'PUT',
        });
        if (!res.ok) throw new Error('Failed to update task order');
        return res.json();
    },

    // System status (derived from other endpoints)
    async getSystemStatus(): Promise<SystemStatus> {
        const [health, tasks] = await Promise.all([
            this.getHealth(),
            this.getTasks().catch(() => []),
        ]);

        return {
            status: health.status,
            active_tasks: tasks.filter(t => t.status === 'in_progress').length,
            completed_tasks: tasks.filter(t => t.status === 'completed').length,
            total_plans: 0, // Will be updated when we have plans endpoint
        };
    },

    // DLQ (Dead Letter Queue)
    async getDLQTasks(): Promise<Task[]> {
        const res = await fetch(`${API_BASE_URL}/tasks/dlq`);
        if (!res.ok) throw new Error('Failed to fetch DLQ tasks');
        return res.json();
    },

    async retryDLQTask(taskId: string): Promise<{ message: string; task_id: string }> {
        const res = await fetch(`${API_BASE_URL}/tasks/dlq/${taskId}/retry`, {
            method: 'POST',
        });
        if (!res.ok) throw new Error('Failed to retry DLQ task');
        return res.json();
    },

    // Memory Search
    async searchMemory(query: string, collection?: string, limit: number = 10): Promise<{
        results: Array<{
            collection: string;
            content: string;
            score: number;
            metadata: Record<string, any>;
        }>;
        total: number;
    }> {
        const res = await fetch(`${API_BASE_URL}/memory/search`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query, collection, limit }),
        });
        if (!res.ok) throw new Error('Failed to search memory');
        return res.json();
    },

    // Generic HTTP methods for flexible API access
    async get(endpoint: string): Promise<any> {
        const res = await fetch(`${API_BASE_URL}${endpoint}`);
        if (!res.ok) throw new Error(`GET ${endpoint} failed`);
        return res.json();
    },

    async post(endpoint: string, data?: any, options?: { params?: Record<string, string> }): Promise<any> {
        let url = `${API_BASE_URL}${endpoint}`;
        if (options?.params) {
            const params = new URLSearchParams(options.params);
            url += `?${params.toString()}`;
        }
        const res = await fetch(url, {
            method: 'POST',
            headers: data ? { 'Content-Type': 'application/json' } : undefined,
            body: data ? JSON.stringify(data) : undefined,
        });
        if (!res.ok) throw new Error(`POST ${endpoint} failed`);
        return res.json();
    },

    async put(endpoint: string, data: any): Promise<any> {
        const res = await fetch(`${API_BASE_URL}${endpoint}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data),
        });
        if (!res.ok) throw new Error(`PUT ${endpoint} failed`);
        return res.json();
    },
};
