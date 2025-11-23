export interface Plan {
    id: string;
    name: string;
    description: string;
    assumptions: string;
    risks: string;
    working_directory?: string;
    status: 'created' | 'running' | 'paused' | 'completed' | 'failed';
    created_at: string;
    tasks?: Task[];
}

export interface Task {
    id: string;
    plan_id: string;
    title: string;
    description: string;
    inputs: string;
    outputs: string;
    est_hours: number;
    risk: string;
    validation_query: string;
    dependencies: string;
    status: 'pending' | 'in_progress' | 'completed' | 'failed' | 'dlq';
    order?: number;
    display_order?: number;
    created_at: string;
    updated_at: string;
}

export interface TaskLog {
    id: string;
    task_id: string;
    summary: string;
    outcome: string;
    artifacts: string;
    created_at: string;
}

export interface SystemStatus {
    status: string;
    active_tasks: number;
    completed_tasks: number;
    total_plans: number;
}
